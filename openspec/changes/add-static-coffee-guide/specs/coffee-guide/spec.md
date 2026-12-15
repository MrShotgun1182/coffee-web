## ADDED Requirements

### Requirement: Public landing entry
The landing page SHALL offer «قهوه محبوبت رو پیدا کن» and a keyboard-accessible invitation to the public guide.

#### Scenario: Anonymous visit
- **WHEN** a signed-out visitor activates «دیدن همه قهوه‌ها»
- **THEN** the complete guide opens without login or an ordering step

### Requirement: Static directory
The guide SHALL display every local drink exactly once with its photo and Persian and English names, without staff controls or product dependencies.

#### Scenario: Initial render
- **WHEN** the guide loads with an empty query
- **THEN** all entries are readable even with scripting disabled and no card links to an unavailable destination

#### Scenario: Future taste test
- **WHEN** the guide is displayed
- **THEN** the taste test is marked «به‌زودی» without an active control

### Requirement: Local name search
The guide SHALL filter in place by normalized Persian and English names and aliases without network requests.

#### Scenario: Matching variants
- **WHEN** the visitor enters «موكا» or “MOCHA”
- **THEN** the results include «موکا» and «آیس موکا» and exclude «لاته»

#### Scenario: Recovery
- **WHEN** no entries match
- **THEN** the guide announces «قهوه‌ای پیدا نشد» and offers «پاک کردن جستجو»

#### Scenario: Reset
- **WHEN** the visitor clears the query
- **THEN** all cards return in original order and focus remains in search
