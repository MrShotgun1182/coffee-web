# coffee-guide Specification

## Purpose

Let visitors discover coffees through a searchable Persian directory and an optional taste quiz.

## Requirements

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
- **WHEN** the guide loads with scripting available
- **THEN** an accessible taste quiz entry replaces the coming-soon notice without disrupting search or card navigation

#### Scenario: Scripting unavailable
- **WHEN** the browser cannot execute scripts
- **THEN** all drink links remain usable and a fallback explains how to browse without the quiz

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
