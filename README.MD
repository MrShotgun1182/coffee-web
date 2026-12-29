# Coffee House

## Local development

Install Docker with Docker Compose v2. From the repository root, copy
`.env.example` to `.env` if you do not already have one. On Windows CMD,
use `copy .env.example .env`. Run Compose from the same directory as `.env`.

On Linux or macOS:

```sh
cp .env.example .env
docker compose up --build -d
```

Open [Coffee House](http://127.0.0.1:8000/) locally. Set `WEB_PORT` in
`.env` if you need a different host port. Use the example credentials only
for local development. Compose starts Django after PostgreSQL accepts a
connection with the configured database credentials. Before starting Django,
the web container applies migrations and seeds the initial delivery settings.
PostgreSQL data is stored in the Compose volume. The `POSTGRES_DB`,
`POSTGRES_USER`, and
`POSTGRES_PASSWORD` values initialize an empty volume. To change them for
an existing database, update the database itself before changing `.env`.

The Docker image builds Tailwind from the locked npm dependencies and
includes `static/css/output.css`. After changing template classes or
frontend sources, regenerate the stylesheet with `docker compose up --build -d`.

Compose serves the checked-in assets in `static/branding/`, `static/guide/`, `static/landing/`,
and `static/back-office/` directly from the checkout. After pulling this
Compose configuration into an existing local setup, run
`docker compose up -d --no-deps web` to apply the mounts.

When running
Django directly, use `DJANGO_DEBUG=1` for local static-file serving and run
`npm ci` followed by `npm run build` from `frontend/` to build the catalog,
account, cart, and checkout styles.

```sh
docker compose exec web python manage.py check
docker compose exec web python manage.py test accounts catalog cart orders back_office loyalty
docker compose down
```

See the [requirements](documents/srs.md) and
[architecture guide](documents/django-architecture-guide-v3.md) for the application design.

## Accounts

Open `/accounts/register/` to create a customer account. Use an Iranian
mobile number in local or international form and a password. For the
initial administrator, run the trusted Django management command and use
the resulting credentials at `/admin/`:

```sh
docker compose exec web python manage.py createsuperuser
```

The previous scaffold used Django's default user model. For a database that
already applied its auth migrations, preserve the original volume and
launch this version with a new Compose project name and unused host port
if the old stack is running. Compose applies migrations on the new database:

```sh
WEB_PORT=8001 docker compose -p coffee-web-accounts up --build -d
WEB_PORT=8001 docker compose -p coffee-web-accounts exec web python manage.py test accounts catalog cart orders back_office loyalty
```

Use the same project name for subsequent commands. This starts an empty
database. If existing data needs to move, prepare and rehearse a migration
against a backup before switching. To roll back, stop the new stack with
`docker compose -p coffee-web-accounts down`, then use the prior app version
with its original Compose project and database volume.

## Catalog categories

After applying the catalog migration, open `/admin/catalog/categorymodel/`
with an administrator account. Create root categories and one level of
children. Use **Sort order** to order siblings and **Is active** to control
visibility. Deactivating a root also hides its children from customer-facing
catalog reads while preserving their own active settings.

## Products

Apply the latest migrations, then visit `/admin/catalog/productmodel/` as
an administrator to manage products, pricing, availability, and images.
Prices are entered and stored in toman per selling unit. A product can
have no images. If you add images, select exactly one as primary.

The public catalog is at `/products/`. The development stack stores uploads
in the `product_media` Compose volume. The development server serves them
at `/media/` with debug enabled. Configure persistent media serving
separately when deploying. Adding to the cart is planned for a later change
and will require login.

## Shopping cart

Open a visible, orderable product from `/products/`, sign in if prompted,
then submit the quantity on the product page. Review or edit saved lines
at `/cart/`. Cart amounts are estimates with per-line rounding to whole
toman.

Set the optional minimum order amount at `/admin/cart/cartsettingsmodel/`.
The default is zero toman until a setting is saved. The cart reports
readiness after checking availability, quantity rules, and explicitly
confirmed prices. Readiness does not submit an order.

## Development seed data

For the full site demo use [seed_showcase](fake_data/README.md).
The separate cart regression examples include unavailable products:

```sh
docker compose exec web python manage.py seed_demo
```

Apply all pending migrations before running the command. To refresh
an existing demo catalog without creating accounts or carts, run
`docker compose exec web python manage.py seed_demo --catalog-only`.
This fills missing demo specifications, including shared parent fields,
subcategory fields and individual key/value pairs. For example, compare
DEMO-SYRUP and DEMO-CARAMEL to see shared volume, different flavors and
distinct product details. Values are illustrative. Reruns retain edited values
and renamed seeded fields, but missing sample entries can be added back.
Products moved to another category are skipped during attribute updates.

This seeds 15 sample products across ten storefront groups and a hidden test category, with and without
images, two customer accounts, and example carts. The available cart
belongs to `09000000001`. Use `09000000002` to see price confirmation,
unavailable products, an invalid quantity, a hidden category, and a minimum-order shortfall.
A new database gets an illustrative minimum of 500,000 toman. Existing
settings, products, credentials, and carts are preserved.

The command prints generated passwords only when the corresponding
customers are created. To seed without customers, carts, or settings,
use `seed_demo --catalog-only`. Provision a development administrator
separately using `createsuperuser`.

## Order checkout

`docker compose up --build` applies migrations and runs `seed_delivery`
before serving requests. When both the delivery policy and slot list are
empty, this creates a sample Saturday–Thursday service schedule, two
morning windows (08:00–10:00 and 10:00–12:00 Tehran time), and a Persian
notice about coverage in Tehran. An existing policy or any existing slot
causes the seed to skip initialization. Existing closure dates are preserved.

In Django admin under **Orders**, update the sample policy and slots for
the actual service area and schedule, and add closure dates for exceptions.
Checkout offers only the next calendar date. Customers must place a new
order and upload their receipt before 20:00 Tehran time.

### Bank transfer and receipt review

In **Orders → Bank transfer settings** in Django Admin, configure the bank
name, account holder, card number or Iranian IBAN, and support phone before
opening checkout. Customers see the saved destination and payable amount on
their private order page and can upload a JPEG, PNG or WebP up to 5 MB.
Checkout keeps the cart when payment configuration is missing or the total is zero.

In the staff back office, open **Payments and Receipts** to review transfers.
Compare the image to the saved amount and destination, then approve it or
provide a customer-visible reason for rejection. Timely receipts stay in the
queue after the upload deadline. Approval issues the customer's invoice.
When approval arrives at or after the original window start, use the
delivery-coordination filter under **Orders** to record the agreed future
window and release the order to sourcing.

Compose stores financial images in the separate `private_receipts` volume.
For a direct Django install, use a persistent directory at `RECEIPT_ROOT`
(default `private_receipts/` at the project root). Keep it outside public web
roots and back it up with the database. Receipt image requests go through
Django so the owner's session or active staff access can be checked.

Run the full application suite after rebuilding:

```sh
docker compose exec web python manage.py test accounts catalog cart orders back_office loyalty
```

### Local back-office access

To provision a staff account when running `docker compose up --build`, set
`DEV_STAFF_ENABLED=1`, an unused Iranian mobile number in `DEV_STAFF_MOBILE`,
a display name in `DEV_STAFF_NAME`, and a local password in
`DEV_STAFF_PASSWORD` in your untracked `.env`. Compose provisions the account
after migrations. Existing accounts keep their credentials and permissions.

Open `/back-office/` and sign in with the configured mobile number and password.

## Coffee origins

Apply catalog migrations through 0006. The public explorer at
`/coffee-origins/?country=ET` starts with Ethiopia, Kenya, Brazil and Colombia.
The profiles describe typical flavors and elevation ranges, which vary by lot.
No existing product is assigned automatically.

In Django admin, open `/admin/catalog/originmodel/` with coffee origin change
permission. Edit the profile, select the matching products and save. Select
a blend on each applicable profile. Only active, orderable products in visible
categories appear. Without matches, the educational profile remains visible.
Clear the publication checkbox to remove a country from navigation.

An uploaded photo overrides the bundled country image. Use images with
appropriate rights. See `static/origins/credits.txt` for the bundled map and
photo sources. Keep the credits available when deploying static files.

## Full presentation catalog

For a complete development storefront with 81 orderable products, run
`docker compose exec web python manage.py seed_showcase` after startup
migrations. See [fake_data](fake_data/README.md) for setup, coverage and
rerun behavior. This optional command works independently of `seed_demo`.

## Café league pilot

Rebuild the web image after changing Python dependencies. Run migrations before opening
`/admin/loyalty/season/`. Staff need season view, add and change permissions to prepare
drafts. Grant `loyalty.publish_season` separately to approvers. Enter a Jalali year and
month, positive weekly and referral thresholds in toman, and a prize list in rank order.
Keep the budget at zero and the list empty for badge-only seasons. A mission uses
`{"week": 1, "categories": 3, "points": 50}` in the missions list.
Publication freezes the entire policy.

Staff with enrollment view and `loyalty.review_enrollment` can review one request at
a time at `/admin/loyalty/enrollment/`. Check the café details and reuse the same
verified identifier for the same business, or enter a rejection reason.
Approved members can view standings and award history at `/accounts/profile/?tab=league`. Customers can request enrollment, manage display consent and copy invitation links in this tab. The purchase ledger is available independently of enrollment. Ordering remains independent of enrollment.

Paid deliveries and subsequent corrections refresh the league after commit.
After a missed callback or data import, run
`docker compose exec web python manage.py replay_league` to reconcile all orders.
The command can be repeated. It uses recorded delivery transitions and approved
membership dates. Older lines without a category snapshot and free-text substitutes
do not establish category achievements. Substitute value counts toward spend.

Use the registration URL returned by `loyalty.referrals.invitation_path(entry)`.
The existing form preserves its query string. Only a new registration binds a code.
Staff need `loyalty.verify_referral` to call `loyalty.referrals.verify(actor, referral_id)`
after approving the new café. Corrections can invalidate the credited order.

Schedule `docker compose exec -T web python manage.py close_league_day` at 00:00
Asia/Tehran. It captures the previous day's ranks within five minutes of midnight,
excluding new-day deliveries and verifications. No movement is shown if yesterday's
snapshot is missing or fewer than ten cafés qualified. Scheduling is external.

### League settlement

After the Tehran month closes, staff with `loyalty.settle_season` call
`review_results(actor, season_id)` in `loyalty.settlement`. Inspect the returned
results, then pass the same review timestamp to
`finalize(actor, season_id, reviewed_at=review.reviewed_at)`. Repeat review if
the underlying results changed. Prize records represent entitlements only.
No transfer is made. Read a member's awards through `award_history(customer)`.

Inspect `Correction.objects.filter(reviewed_at=None)` after a late order correction.
To preserve the original outcome, call
`retain_results(actor, correction_id, reason=reason, proposed=reviewed_proposal)`.
Corrections never automatically change winners or issue replacement prizes.

### Purchase reward funding

Purchase rewards are optional and separate from competition standings. No campaign
is seeded. Each season supports one disabled-by-default RewardCampaign. Before
activation, configure a funded budget, eligible product UUID strings, spend per point,
point value, minimum order, maximum discount percentage and a shared expiry time.
Amounts are in toman. Use `loyalty.rewards.set_grants(actor, campaign_id, enabled=True)`
with the `loyalty.fund_rewards` permission. Terms freeze on activation. Pausing stops
new grants while preserving redemption until expiry. Deliveries during a pause
do not qualify on replay.

The campaign lock serializes grants and reservations. Grants are per order and
require full funding. Reservations last at most 15 minutes or until campaign expiry,
whichever comes first. The append-only ledger retains expired history. A reversal
after redemption offsets subsequent earnings in the same campaign without a cash
charge. Checkout uses a signed quote with explicit opt-in. The earliest-expiring eligible balance is offered first. The order and invoice retain the net amount and the discount. Partial shortages restore whole points cumulatively, and cancellation restores the remainder. Schedule `docker compose exec -T web python manage.py replay_league` after the 20:00 Tehran receipt cutoff to restore points on expired unpaid orders. Receipts under review keep their discount.

### Isolated rollover rehearsal

Run `docker compose exec web python manage.py test loyalty.test_pilot` against
the Django test database. Three synthetic cafés enroll in Esfand 1403 and
Farvardin 1404. The test replays deliveries on either side of Tehran midnight,
including a late payment, retries settlement, checks that historical scores and
badges remain stable, and verifies that no paid awards, campaigns, holds or
purchase ledger entries exist. No live accounts or funding are required.

## Limited discounts and bank transfers

Apply migrations before starting the updated web service. Run
`python manage.py expire_offers` every minute with the same database and
settings as the web service. Docker Compose starts the worker by default
and waits for migrations. Check it with `docker compose logs offer-expiry`.
Each run prints the number of expired orders. Repeating it is safe.
Monitor the job for failures and overdue pending or rejected orders.
Promotional quotes are enabled by default. Test checkout and receipt uploads before release.

Compare the transferred amount with the stored order total in toman.
Verify the transfer against bank records before approving a receipt.
An uploaded image alone is not proof of settlement. Approval issues
the invoice using the stored total. A valid upload protects the hold
during review. Pending or rejected promotional orders have 30 minutes,
limited by 20:00 Tehran time on the day before delivery.

To stop new promotional quotes, set `STOREFRONT_OFFERS=0` and restart
the web service. Keep the expiry job and receipt processing running.
Preserve existing reservations, order portions and invoices. Reconcile
the sum of frozen net amounts against each original order and invoice,
and compare outstanding holds plus net consumption to the offer quota.
