## ADDED Requirements

### Requirement: Dedicated coffee origins section
The homepage SHALL display a distinct Persian origins section immediately after the coffee guide banner with a journey heading, short invitation, map illustration and a direct link to the public explorer. It SHALL preserve shopping, guide and quiz access without loading the interactive map bundle.

#### Scenario: Visitor discovers the map
- **WHEN** a guest or signed-in customer follows the section link
- **THEN** the explorer opens without authentication or an intermediate guide page

#### Scenario: Mobile visitor has no product preview
- **WHEN** no orderable products exist and the homepage is opened at 360 CSS pixels
- **THEN** the section remains visible with readable copy and a keyboard-accessible link without horizontal scrolling
