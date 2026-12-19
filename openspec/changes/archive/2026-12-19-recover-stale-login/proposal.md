## Why
A login token rotated in another tab can strand staff on a technical rejection page.

## What Changes
Return a fresh Persian form or an authenticated continuation link after a stale login submission.

## Capabilities
### Modified Capabilities
- account-identity: recover from stale login forms.

## Impact
Login rendering and CSRF failure presentation only.
