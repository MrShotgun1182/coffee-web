## 1. Access and navigation

- [ ] 1.1 Add the back-office route, existing login redirect, and server-side staff authorization. Verify anonymous, customer, inactive, and active staff behavior.
- [ ] 1.2 Build the Persian RTL shell from the selected reference, including staff identity and responsive sidebar with one current and six unavailable entries.

## 2. Dashboard data and presentation

- [ ] 2.1 Calculate today's order count and registered value, all-time orders awaiting payment, and seven daily count and value buckets in Tehran time. Verify midnight boundaries and zero buckets.
- [ ] 2.2 Render the summaries and two charts with equivalent screen-reader-accessible values.
- [ ] 2.3 Render the five newest orders with stable sorting, the approved columns, and the empty state. Verify result limit, ordering, and missing customer names.

## 3. Development provisioning and verification

- [ ] 3.1 Add opt-in staff seeding after migrations in development Compose. Document local configuration with placeholders and verify first startup, repeated startup, existing-account collision, and disabled seeding.
- [ ] 3.2 Run relevant Django checks and tests. Verify the dashboard at desktop, tablet, and mobile widths and confirm keyboard access to the responsive menu.
