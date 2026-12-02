# offset-matching Specification

## Purpose

Chooses a real, named timezone for a bare UTC offset, for browsers whose timezone name the server cannot use, preferring the countries a site expects its visitors from.

## Requirements

### Requirement: Choose the closest named timezone
Given an offset in JavaScript's `Date.getTimezoneOffset()` convention (minutes, sign reversed) and a moment in time, offset matching SHALL return the named timezone whose UTC offset at that moment is closest to the given one, taking daylight saving time into account. A moment without a timezone SHALL be treated as UTC; without a moment, the current time is used.

#### Scenario: London in winter and summer
- **WHEN** the offset is `0` in mid-December, or `-60` in mid-June
- **THEN** the result is `Europe/London`

#### Scenario: New York in winter and summer
- **WHEN** the offset is `300` in mid-December, or `240` in mid-June
- **THEN** the result is `America/New_York`

#### Scenario: Offset between whole hours
- **WHEN** the offset is `-10` in mid-December
- **THEN** the result is `Europe/London`, the closest match

### Requirement: Prefer the configured countries
Offset matching SHALL search the timezones of the countries in the `TZ_DETECT_COUNTRIES` setting first, in the order given, then the common geographic timezones, and SHALL return the first closest match in that order. Country codes SHALL be accepted in any case. The default order is `CN, US, IN, JP, BR, RU, DE, FR, GB`.

#### Scenario: Default countries
- **WHEN** the offset is `-180` in mid-June and `TZ_DETECT_COUNTRIES` is not set
- **THEN** the result is `Europe/Moscow`, a Russian timezone, ahead of other UTC+3 zones

#### Scenario: Lowercase country code
- **WHEN** `TZ_DETECT_COUNTRIES` contains `"ch"`
- **THEN** Swiss timezones are searched as if it were `"CH"`

### Requirement: Return only geographic timezones
Outside the configured countries, offset matching SHALL consider only timezones named after a place, plus `UTC` and `GMT`. It SHALL NOT return fixed-offset zones such as `Etc/GMT+5`, bare abbreviations such as `EST`, or the `posix/`, `right/` and `SystemV/` copies of the timezone database.

#### Scenario: Offset with no country match
- **WHEN** the offset is `660` (UTC-11) and no configured country uses it
- **THEN** the result is a geographic timezone such as `Pacific/Midway`, not `Etc/GMT+11`

### Requirement: Match deterministically
For the same offset, moment and settings, offset matching SHALL always return the same timezone, regardless of how the system lists its timezone database.

#### Scenario: Repeated matching
- **WHEN** offset matching runs twice with the same offset, moment and settings, in different processes
- **THEN** both runs return the same timezone

### Requirement: Read the timezone database the way the standard library does
Offset matching SHALL take country timezones from the same database the standard library's `zoneinfo` uses: the system timezone directories first, then the `tzdata` package when it is installed.

#### Scenario: System database present
- **WHEN** the system timezone database is available
- **THEN** country timezones come from its `zone.tab`

#### Scenario: Only the tzdata package
- **WHEN** no system timezone database is available and `tzdata` is installed
- **THEN** country timezones come from the `tzdata` package
