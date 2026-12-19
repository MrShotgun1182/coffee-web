# coffee-taste-quiz Specification

## Purpose

Recommend a drink and explain two alternatives using preferences supplied during a single visit.

## Requirements

### Requirement: Accessible taste questionnaire
Visitors SHALL be able to start without login, answer eight labeled questions, see progress, go back, change selections and restart using keyboard or touch.

#### Scenario: Revising an answer
- **WHEN** a visitor returns from step three to change milk preference
- **THEN** prior answers are preserved and only the revised choice counts

#### Scenario: Missing selection
- **WHEN** a visitor advances without choosing an option
- **THEN** the current step stays visible with an accessible prompt including a neutral choice

#### Scenario: No preferences
- **WHEN** every answer is neutral
- **THEN** the visitor can revise answers or open the guide without receiving an arbitrary match

### Requirement: Deterministic recommendations
The quiz SHALL score all 16 drinks using the agreed weighted rules, exclude neutral questions and resolve ties consistently regardless of record order.

#### Scenario: Exact tie
- **WHEN** only cold and without milk are selected and Cold Brew and Iced Americano tie for first
- **THEN** Cold Brew wins by stable slug and Iced Americano remains an alternative

### Requirement: Context on the winning page
The quiz SHALL open the winning drink page with truthful explanations, two distinct runners-up and a retake action without persisting answers in application storage.

#### Scenario: Complete quiz
- **WHEN** the top match is Mocha
- **THEN** the visitor sees the full Mocha profile, reasons tied to their choices, any temperature or milk mismatch and two links excluding Mocha

#### Scenario: Invalid or absent context
- **WHEN** answer codes are missing, malformed or inconsistent with the current slug
- **THEN** the ordinary profile remains available without personalized claims

#### Scenario: Retake
- **WHEN** the visitor chooses retake
- **THEN** the questionnaire opens at the first step with no previous choices

### Requirement: Current profile scale
Matching SHALL use the ten-point profile ratings and account for temperature, milk, sweetness, bitterness, body, strength, flavor and caffeine per serving.

#### Scenario: Flavor distinction
- **WHEN** a visitor prefers a sweet chocolate drink with milk over ice
- **THEN** Iced Mocha ranks ahead of Iced Caramel Macchiato

### Requirement: Quiz startup
The quiz SHALL load from JavaScript assets with .js extensions and show recovery links until ready.

#### Scenario: Asset unavailable
- **WHEN** a module fails to load
- **THEN** the visitor can retry or return to the guide
