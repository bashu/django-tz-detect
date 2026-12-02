# timezone-activation Specification

## Purpose

Activates the visitor's stored timezone in Django for each request, so dates and form input use local time, and recovers from stored values that can no longer be used.

## Requirements

### Requirement: Activate a stored timezone name
When the session holds a known IANA timezone name, the middleware SHALL activate that timezone for the request and mark the timezone as active for the request, so the detection script is not rendered.

#### Scenario: Stored name
- **WHEN** a request arrives whose session holds `"Europe/Amsterdam"`
- **THEN** the current timezone for that request is `Europe/Amsterdam` and the timezone is marked active

### Requirement: Activate the closest timezone for a stored offset
When the session holds an integer offset, including `0`, the middleware SHALL activate the named timezone that offset matching chooses for that offset at the current time, and mark the timezone as active for the request.

#### Scenario: Stored offset
- **WHEN** a request arrives in winter whose session holds `300`
- **THEN** the current timezone for that request has a UTC offset of -05:00 and the timezone is marked active

#### Scenario: Stored offset of zero
- **WHEN** a request arrives in winter whose session holds `0`
- **THEN** the current timezone for that request has a UTC offset of +00:00 and the timezone is marked active, so the page contains no detection script

### Requirement: Drop an unusable stored value
When the session holds a timezone name that is not a known timezone, the middleware SHALL reset the request to Django's default timezone, remove the value from the session and leave the timezone unmarked, so the browser detects it again.

#### Scenario: Unknown stored name
- **WHEN** a request arrives whose session holds `"Etc/GMT 3"`
- **THEN** the default timezone is current, the session no longer holds the value, and the timezone is not marked active

### Requirement: Never inherit another request's timezone
When the session holds no usable timezone, the middleware SHALL reset the current timezone to Django's default, so a timezone activated for an earlier request on the same thread does not leak into this one.

#### Scenario: Timezone left active by an earlier request
- **WHEN** another timezone is still active on the thread and a request arrives whose session holds an unusable value
- **THEN** Django's default timezone is current for that request

#### Scenario: Nothing stored
- **WHEN** another timezone is still active on the thread and a request arrives whose session holds no timezone
- **THEN** Django's default timezone is current for that request

### Requirement: Give form datetimes the real local offset
Datetimes entered through Django forms while a detected timezone is active SHALL get that timezone's real UTC offset for the entered date, not a historical local mean time offset.

#### Scenario: Los Angeles in winter
- **WHEN** `America/Los_Angeles` is active and a form `DateTimeField` cleans `2025-01-15 15:27`
- **THEN** the resulting datetime has a UTC offset of -08:00
