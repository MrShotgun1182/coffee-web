## MODIFIED Requirements

### Requirement: Second-generation product detail presentation

The Persian RTL product detail SHALL follow the approved redesign-product-detail preview across product categories. It SHALL retain the storefront header, breadcrumb, one product heading, selling unit, availability, favorite state and applicable offer information. All data MUST come from the current product and visitor context.

#### Scenario: Buyer views product on desktop
- **WHEN** a buyer opens the page at 1440 or 768 CSS pixels
- **THEN** the gallery sits on the right and the purchase information on the left with full-width disclosures below
- **AND** brand and description appear only when supplied

#### Scenario: Buyer views product on phone
- **WHEN** the viewport is 320 or 390 CSS pixels wide
- **THEN** the breadcrumb precedes the gallery, followed by identity, highlights, price, purchase controls when permitted, optional comparison and disclosures
- **AND** the favorite, discount and zoom controls remain distinct without clipping or horizontal page scroll

#### Scenario: Buyer selects another product photo
- **WHEN** a buyer selects a thumbnail, uses previous or next, or swipes horizontally
- **THEN** the main image, accessible description and selected thumbnail change together without navigation or loss of quantity
- **AND** a single image retains zoom without navigation controls and a missing image has a localized fallback without zoom

#### Scenario: Buyer inspects an image
- **WHEN** the buyer activates zoom
- **THEN** the selected photo opens enlarged with keyboard focus contained in the viewer
- **AND** closing with Escape or a labeled close button returns focus to the trigger and preserves the selected image

#### Scenario: Buyer changes quantity
- **WHEN** the buyer increases or decreases the quantity
- **THEN** the existing minimum, step, exact subtotal and cart submission rules continue to apply

#### Scenario: Product information varies
- **WHEN** the product has populated category, inherited or custom attributes
- **THEN** up to three useful facts appear near the heading and all applicable specifications remain available below
- **AND** specifications initially open and the full description initially closed can be toggled independently
- **AND** absent sections, empty values and invented product facts are omitted

#### Scenario: Buyer saves or compares
- **WHEN** a buyer activates the favorite control
- **THEN** the heart reflects confirmed state, preserves the selected photo and quantity on an in-page update, and exposes a retryable failure or the existing guest sign-in path
- **AND** only an eligible staff recommendation produces a named direct comparison link outside the order form

#### Scenario: Keyboard and motion preferences
- **WHEN** a visitor uses keyboard navigation, touch or reduced motion
- **THEN** controls have visible focus, localized names and non-color state cues, and dragging has a button alternative
- **AND** motion feedback on gallery, favorite, stepper, purchase and disclosures respects reduced motion without hiding the outcome

### Requirement: Responsive product ordering

The page SHALL provide one consistent purchase state across inline and sticky controls. The server SHALL remain authoritative for quantity, availability, discounts and cart changes.

#### Scenario: Buyer changes quantity
- **WHEN** a buyer opens an orderable product
- **THEN** quantity starts at its storefront minimum with decrement disabled
- **AND** valid changes update the submitted quantity and localized toman subtotal together without visible minimum or step instructions

#### Scenario: Buyer uses a phone
- **WHEN** a phone user scrolls past the inline purchase area
- **THEN** a bottom bar provides the current quantity, total and add action without obscuring content, focused controls or system safe areas
- **AND** returning to inline ordering removes the bar without resetting state or exposing duplicate tab stops

#### Scenario: Offer quota applies
- **WHEN** the selected quantity exceeds the remaining eligible share
- **THEN** the subtotal applies the discount only to eligible units and regular price to the remainder using existing rounding
- **AND** the unit price, original price, discount, applicable deadline, shared quota and personal limit remain distinguishable

#### Scenario: Order submission
- **WHEN** the visitor submits an order
- **THEN** repeated taps during submission produce at most one request and pending feedback does not imply success
- **AND** sign-in, confirmed cart navigation, validation errors and retry remain available through existing server flows

#### Scenario: Unavailable or hidden
- **WHEN** a public product cannot be ordered
- **THEN** the page shows unavailable status without an active purchase form or sticky bar while preserving favorites and any eligible alternative
- **AND** a product hidden by category or parent returns 404

#### Scenario: JavaScript unavailable
- **WHEN** scripts are disabled or enhancement fails
- **THEN** the primary image, details, native disclosures, eligible links, favorite and order forms remain usable
- **AND** no stale dynamic total or inert enhanced control appears
