# Spec Delta

## MODIFIED Requirements

### Requirement: Activate the closest timezone for a stored offset
When the session holds an integer offset, including `0`, the middleware SHALL activate the named timezone that offset matching chooses for that offset at the current time, and mark the timezone as active for the request.

#### Scenario: Stored offset
- **WHEN** a request arrives in winter whose session holds `300`
- **THEN** the current timezone for that request has a UTC offset of -05:00 and the timezone is marked active

#### Scenario: Stored offset of zero
- **WHEN** a request arrives in winter whose session holds `0`
- **THEN** the current timezone for that request has a UTC offset of +00:00 and the timezone is marked active, so the page contains no detection script
