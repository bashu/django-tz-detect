# page-reload Specification

## Purpose

Lets a site reload the first page once the visitor's timezone is stored, so even the first page view shows local time, without ever trapping the visitor in a reload loop.

## Requirements

### Requirement: Reload is opt-in
The page SHALL reload only when the `TZ_DETECT_RELOAD` setting is true. It defaults to false.

#### Scenario: Setting not enabled
- **WHEN** `TZ_DETECT_RELOAD` is not set and the timezone is stored
- **THEN** the page does not reload

### Requirement: Reload only pages rendered for GET requests
Reload SHALL be enabled only on pages rendered for a GET request, so that the browser never offers to resubmit a form.

#### Scenario: Page rendered for a POST
- **WHEN** `TZ_DETECT_RELOAD = True` and a page with the detection script is rendered in response to a POST
- **THEN** that page does not reload after the timezone is stored

### Requirement: Reload once after the timezone is stored
When reload is enabled, the page SHALL reload once, after the storage endpoint has answered with a success status and the `tzdetect:set` event has been dispatched, and never before.

#### Scenario: Timezone stored
- **WHEN** reload is enabled and the storage endpoint answers 200
- **THEN** the page reloads

#### Scenario: Storage rejected
- **WHEN** reload is enabled and the storage endpoint answers with an error status
- **THEN** the page does not reload

#### Scenario: Slow network
- **WHEN** reload is enabled and the storage request takes several seconds
- **THEN** the page reloads only after the response arrives

### Requirement: Let the page cancel the reload
When a `tzdetect:set` listener cancels the event, the page SHALL NOT reload.

#### Scenario: Listener cancels the event
- **WHEN** reload is enabled and a listener calls `event.preventDefault()` on `tzdetect:set`
- **THEN** the page does not reload

### Requirement: Stop when the timezone cannot be kept
When the timezone has to be detected again on a page load that the script's own reload started within the last 5 seconds, the script SHALL conclude that the session cookie is not kept and SHALL NOT reload again for the rest of that browser tab's session.

#### Scenario: Session cookie rejected
- **WHEN** reload is enabled, the page reloads, and the reloaded page detects the timezone again
- **THEN** the reloaded page does not reload, and later pages in the same tab do not reload either

#### Scenario: Manual reload much later
- **WHEN** the timezone is detected again on a page the visitor reloaded by hand long after the script's last reload
- **THEN** the page reloads as usual

### Requirement: Never reload without tab storage
When the browser's per-tab session storage is unavailable, the script SHALL NOT reload, since it could not detect a reload loop.

#### Scenario: Session storage blocked
- **WHEN** reload is enabled and the browser denies access to session storage
- **THEN** the timezone is still stored and the page does not reload
