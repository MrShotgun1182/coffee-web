# Spec Delta

## Purpose

Give Persian-speaking café customers a responsive entry point to browse the Coffee House catalog and reach their account or cart.

## ADDED Requirements

### Requirement: Homepage typography distinguishes headings from shopping controls

The Persian homepage SHALL use Estedad ExtraBold for the hero heading and category labels, and Vazirmatn for supporting text and controls. The heading font SHALL be available from the same origin.

#### Scenario: Visitor views the homepage
- **WHEN** a visitor opens the homepage on mobile, tablet, or desktop
- **THEN** the hero heading and category labels appear in Estedad at weight 800
- **AND** supporting copy, navigation, and the catalog button remain readable in Vazirmatn without horizontal scrolling

#### Scenario: The heading font cannot load
- **WHEN** the Estedad font file is unavailable
- **THEN** the heading and category labels remain visible in the fallback font stack
