from html.parser import HTMLParser
from types import SimpleNamespace

from django.template import Context
from django.template import Template
from django.urls import reverse

import pytest

from tz_detect import defaults
from tz_detect.templatetags.tz_detect import tz_detect


class ScriptParser(HTMLParser):
    """Collect the attributes and body of every <script> element."""

    def __init__(self):
        super().__init__()
        self.scripts = []
        self.in_script = False

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.scripts.append({"attrs": dict(attrs), "body": ""})
            self.in_script = True

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False

    def handle_data(self, data):
        if self.in_script:
            self.scripts[-1]["body"] += data


@pytest.fixture
def render_tag(rf):
    def render_tag(args="", *, request=None):
        request = request or rf.get("/")
        html = Template(f"{{% load tz_detect %}}{{% tz_detect {args} %}}").render(
            Context({"request": request}),
        )
        parser = ScriptParser()
        parser.feed(html)
        return html, parser.scripts

    return render_tag


def test_no_request_in_context():
    result = tz_detect(Context())

    assert result["show"] is True


def test_active_timezone_renders_nothing(render_tag):
    request = SimpleNamespace(method="GET", timezone_active=True)

    html, scripts = render_tag(request=request)

    assert not html.strip()
    assert not scripts


@pytest.mark.parametrize(
    ("csrf_header_name", "expected"),
    [
        pytest.param(None, "x-csrftoken", id="default-header"),
        pytest.param("HTTP_X_XSRF_TOKEN", "x-xsrf-token", id="custom-header"),
    ],
)
def test_script_element(render_tag, settings, csrf_header_name, expected):
    if csrf_header_name:
        settings.CSRF_HEADER_NAME = csrf_header_name

    _html, scripts = render_tag()

    [script] = scripts
    assert script["body"] == ""
    assert "src" in script["attrs"]
    assert "async" in script["attrs"]
    assert script["attrs"]["data-endpoint"] == reverse("tz_detect__set")
    assert script["attrs"]["data-csrf-header"] == expected
    assert "data-csrf-token" in script["attrs"]


@pytest.mark.parametrize(
    ("debug", "expected"),
    [
        pytest.param(True, "tz_detect/js/tzdetect.js", id="debug"),
        pytest.param(False, "tz_detect/js/tzdetect.min.js", id="production"),
    ],
)
def test_script_source(render_tag, settings, debug, expected):
    settings.DEBUG = debug

    _html, [script] = render_tag()

    assert script["attrs"]["src"].endswith(expected)


def test_tag_arguments_become_script_attributes(render_tag):
    _html, [script] = render_tag('nonce="abc"')

    assert script["attrs"]["nonce"] == "abc"


@pytest.mark.parametrize(
    ("enabled", "method", "expected"),
    [
        pytest.param(True, "get", True, id="enabled"),
        pytest.param(True, "post", False, id="enabled-post"),
        pytest.param(False, "get", False, id="disabled"),
    ],
)
def test_reload(rf, monkeypatch, enabled, method, expected):
    monkeypatch.setattr(defaults, "TZ_DETECT_RELOAD", enabled)
    request = getattr(rf, method)("/")

    html = Template("{% load tz_detect %}{% tz_detect %}").render(
        Context({"request": request}),
    )

    assert ("data-reload" in html) is expected
