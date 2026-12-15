## MODIFIED Requirements

### Requirement: Static directory
The guide SHALL display every local drink exactly once with its photo and Persian and English names, without staff controls or product dependencies.

#### Scenario: Initial render
- **WHEN** the guide loads with an empty query
- **THEN** all entries are readable even with scripting disabled and no card links to an unavailable destination

#### Scenario: Future taste test
- **WHEN** the guide loads with scripting available
- **THEN** an accessible taste quiz entry replaces the coming-soon notice without disrupting search or card navigation

#### Scenario: Scripting unavailable
- **WHEN** the browser cannot execute scripts
- **THEN** all drink links remain usable and a fallback explains how to browse without the quiz
