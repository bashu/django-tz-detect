# timezone-storage Specification

## Purpose

Receives the timezone the browser detected and keeps it in the visitor's session, preferring the timezone name and falling back to the UTC offset.

## Requirements

### Requirement: Accept only POST requests
The storage endpoint SHALL accept only POST requests and SHALL answer any other method with 405 Method Not Allowed.

#### Scenario: GET request
- **WHEN** the storage endpoint receives a GET request
- **THEN** it answers 405 and the session is unchanged

### Requirement: Store a valid timezone name
When the request carries a `timezone` value that names a known IANA timezone, the endpoint SHALL store that name as a string in the session under the key given by the `TZ_SESSION_KEY` setting (default `detected_tz`) and SHALL answer 200.

#### Scenario: Known timezone name
- **WHEN** the endpoint receives `timezone=Europe/Amsterdam`
- **THEN** it answers 200 and the session holds `"Europe/Amsterdam"`

#### Scenario: Custom session key
- **WHEN** `TZ_SESSION_KEY = "my-session-key"` and the endpoint receives a known timezone name
- **THEN** the name is stored under `my-session-key`

### Requirement: Fall back to the UTC offset
When the `timezone` value is missing, unknown or malformed, the endpoint SHALL store the `offset` value as an integer number of minutes, in JavaScript's `Date.getTimezoneOffset()` convention, and SHALL answer 200.

#### Scenario: Offset only
- **WHEN** the endpoint receives `offset=-60` and no `timezone`
- **THEN** it answers 200 and the session holds the integer `-60`

#### Scenario: Unknown timezone name
- **WHEN** the endpoint receives `timezone=Etc/GMT 3` and `offset=-180`
- **THEN** it answers 200 and the session holds the integer `-180`

#### Scenario: Malformed timezone name
- **WHEN** the endpoint receives a `timezone` that is not a valid timezone key, such as `../etc/passwd`, along with an `offset`
- **THEN** the offset is stored and no file outside the timezone database is read

### Requirement: Reject a missing or invalid offset
When no valid timezone name is given, the endpoint SHALL answer 400 Bad Request and leave the session unchanged if the `offset` value is missing, empty or not an integer.

#### Scenario: Nothing to store
- **WHEN** the endpoint receives a POST with neither `timezone` nor `offset`
- **THEN** it answers 400 and the session is unchanged

#### Scenario: Non-integer offset
- **WHEN** the endpoint receives `offset=12foo34` and no valid `timezone`
- **THEN** it answers 400 and the session is unchanged

### Requirement: Stay public under login-required sites
The storage endpoint SHALL be reachable by anonymous visitors when Django's `LoginRequiredMiddleware` is enabled, because the script runs on every page, including the login page.

#### Scenario: Anonymous visitor on a login-required site
- **WHEN** `LoginRequiredMiddleware` is enabled and an anonymous visitor POSTs a timezone
- **THEN** the request reaches the endpoint instead of being redirected to the login page
