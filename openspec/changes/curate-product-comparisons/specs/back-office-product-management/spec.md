## ADDED Requirements

### Requirement: Manage a comparison suggestion

Only active authenticated staff SHALL search comparison candidates and manage zero or one directed recommendation per source in the existing Persian create and edit forms. The lookup SHALL use the same staff access rules as product management. The editor SHALL allow a source to be prepared before publication. Staff MAY choose any distinct eligible product across categories. Multiple sources MAY point to the same target.

#### Scenario: Find and distinguish candidates
- **WHEN** staff search by name or SKU
- **THEN** results exclude the source and ineligible targets, show name, SKU, brand if present, category path and selling unit, and support bounded retrieval with a way to reach further results
- **AND** exact SKU matches take priority, then candidates in the source leaf appear first and a cross-category choice shows a non-blocking warning
- **AND** loading, empty and failed searches preserve the selection and other unsaved form data

#### Scenario: Create, replace and clear
- **WHEN** staff create A without a suggestion, subsequently choose B, replace B with C and explicitly clear the suggestion
- **THEN** successive saved targets for A are none, B, C and none
- **AND** neither B nor C nor any other source is rewritten
- **AND** an independently configured reverse edge is valid

#### Scenario: Inspect and preserve a paused recommendation
- **WHEN** a saved target becomes unavailable or either product becomes hidden
- **THEN** the staff list and editor distinguish unconfigured, visible and paused recommendations and identify the current target
- **AND** the editor explains the reason and permits replacement, explicit clearing or an unrelated edit that preserves the paused relationship
- **AND** omitted recommendation inputs on an existing product preserve the saved choice

#### Scenario: Reject invalid or stale submissions
- **WHEN** a new selection is self, malformed, missing, ambiguous, duplicated, hidden or unorderable at save time, or a stale edit would overwrite a newer choice
- **THEN** staff see a Persian validation or conflict message and no product, attribute, gallery or comparison changes from that submission persist
- **AND** a failure in any other editor section also rolls back the relationship change

#### Scenario: Protect management access
- **WHEN** anonymous, inactive or non-staff callers request lookup data or submit a change
- **THEN** unauthenticated callers are sent to sign-in and ineligible signed-in callers receive 403, with no candidate data or mutation
- **AND** writes require POST and a valid CSRF token

### Requirement: Preserve curated relationships

The catalog SHALL preserve assignments through ordinary edits, category moves, SKU changes, imports and repeated development seeds. A permitted deletion SHALL remove only the affected links and SHALL leave other products and historical order data intact.

#### Scenario: Existing data and maintenance
- **WHEN** the migration runs on a populated catalog
- **THEN** all products start without a suggestion and no pair is inferred
- **AND** after staff configure pairs, legacy showcase cleanup skips both endpoints even when their fingerprints match old samples

#### Scenario: Delete and recreate
- **WHEN** an otherwise permitted deletion removes B referenced by A and D
- **THEN** both sources lose their link without being deleted and recreating B with the same SKU does not reattach it
- **AND** deleting a source alone never deletes its target
