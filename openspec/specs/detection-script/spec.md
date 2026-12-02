# detection-script Specification

## Purpose

Puts a small script into the page that reads the browser's timezone and sends it to the server, so the server can show dates in the visitor's local time.

## Requirements

### Requirement: Render the script only while no timezone is active
The `{% tz_detect %}` template tag SHALL render the detection script when no detected timezone is active for the current request, and SHALL render nothing once one is active. It SHALL render the script when the template context has no request.

#### Scenario: No timezone stored yet
- **WHEN** a page using `{% tz_detect %}` is rendered for a request whose session holds no detected timezone
- **THEN** the page contains the detection script

#### Scenario: Timezone already active
- **WHEN** a page using `{% tz_detect %}` is rendered for a request whose stored timezone was activated
- **THEN** the page contains no detection script

#### Scenario: No request in the template context
- **WHEN** the tag is rendered with a context that has no request
- **THEN** the page contains the detection script

### Requirement: Load the script as an external file configured by data attributes
The tag SHALL render a single external `<script>` element loaded with `async`, without inline JavaScript and without global variables. It SHALL pass the storage endpoint URL, the CSRF header name and the CSRF token in `data-endpoint`, `data-csrf-header` and `data-csrf-token` attributes of that element.

#### Scenario: Rendered script element
- **WHEN** the detection script is rendered
- **THEN** the page contains one `<script src=... async>` element with `data-endpoint`, `data-csrf-header` and `data-csrf-token` attributes, and no inline script

#### Scenario: Strict Content Security Policy
- **WHEN** a page with the detection script is served under a Content Security Policy that forbids inline scripts
- **THEN** the detection script still runs

### Requirement: Serve the readable script in debug mode
The tag SHALL reference the unminified script when Django's `DEBUG` setting is true, and the minified script otherwise.

#### Scenario: Debug mode
- **WHEN** the detection script is rendered with `DEBUG = True`
- **THEN** the script element loads `tz_detect/js/tzdetect.js`

#### Scenario: Production mode
- **WHEN** the detection script is rendered with `DEBUG = False`
- **THEN** the script element loads `tz_detect/js/tzdetect.min.js`

### Requirement: Pass tag arguments through as script attributes
Keyword arguments given to `{% tz_detect %}` SHALL be rendered as attributes of the script element, so that pages can add attributes such as a CSP `nonce`.

#### Scenario: Nonce argument
- **WHEN** a template renders `{% tz_detect nonce="abc" %}`
- **THEN** the script element has the attribute `nonce="abc"`

### Requirement: Send the CSRF token in the configured header
The script SHALL send the CSRF token in the HTTP header named by Django's `CSRF_HEADER_NAME` setting, converted from its request.META form to a header name: lowercase, `_` replaced by `-`, without the `HTTP_` prefix.

#### Scenario: Default header
- **WHEN** `CSRF_HEADER_NAME` is not set
- **THEN** the token is sent in the `x-csrftoken` header

#### Scenario: Custom header
- **WHEN** `CSRF_HEADER_NAME = "HTTP_X_XSRF_TOKEN"`
- **THEN** the token is sent in the `x-xsrf-token` header

### Requirement: Skip detection when cookies are disabled
The script SHALL send nothing when the browser reports that cookies are disabled, since the session could not keep the timezone and every page would send it again.

#### Scenario: Cookies disabled
- **WHEN** the script runs in a browser with cookies disabled
- **THEN** no request is sent to the storage endpoint

### Requirement: Send the browser's timezone name and offset
The script SHALL POST to the storage endpoint the browser's IANA timezone name as `timezone` and its current UTC offset, in minutes as JavaScript's `Date.getTimezoneOffset()` reports it, as `offset`, form-encoded.

#### Scenario: Browser in Tokyo
- **WHEN** the script runs in a browser set to `Asia/Tokyo`
- **THEN** it POSTs `timezone=Asia/Tokyo` and `offset=-540`

#### Scenario: Timezone name with a plus sign
- **WHEN** the script runs in a browser set to `Etc/GMT+3`
- **THEN** the server receives the name `Etc/GMT+3` unchanged

### Requirement: Announce the stored timezone with a cancelable event
After the storage endpoint answers with a success status, the script SHALL dispatch a cancelable `tzdetect:set` event on `document`, whose `detail` holds the `timezone` and `offset` that were sent. It SHALL dispatch no event when the endpoint answers with an error.

#### Scenario: Timezone stored
- **WHEN** the storage endpoint answers 200
- **THEN** a cancelable `tzdetect:set` event with `detail.timezone` and `detail.offset` is dispatched on `document`

#### Scenario: Storage rejected
- **WHEN** the storage endpoint answers with an error status
- **THEN** no `tzdetect:set` event is dispatched
