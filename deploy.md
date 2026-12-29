# Coffee House server update

For an explicitly authorized update of MrShotgun1182/coffee-web only. A push does not authorize deployment. This document is an operator procedure, not an executable script.

## 1. Pull main first

Use the existing authorized, clean main release checkout of the expected GitHub repository, separate from live traffic. The first update action is:

```sh
git pull --ff-only origin main
```

If the checkout is dirty, on another branch, wired to a different remote, serves live files directly or cannot fast-forward, stop and report the blocker. Never force, reset or discard local changes. If the pull already succeeded in this attempt, continue without repeating it. Re-read the pulled AGENTS.md, .codex/deployment.md and this file. Section 6 applies to every exit.

Record the pulled SHA and independently identify the previous live SHA or immutable image, static bundle and migration state from the service manager. A successful pull does not prove deployment. Confirm HEAD equals origin/main. Run `python .codex/refresh_deploy.py --check` with the repository Python runtime. Confirm only deploy.md changed after the target revision. Use the pulled main SHA for the staged build. Compare the live revision to the target using Git history and review the actual delta. Stop on unknown, divergent or uncovered history. If the live revision predates the baseline, review the intervening handoffs first. Skip already applied work. If only documentation or Codex policy changed, verify health and report No change without restarting services.

## 2. Release scope

Baseline: `b7cbc0b9ad02b17808165c8cdd9a04dc94c1fb54` (exclusive, previous handoff, not proof of server state).

The redesign-product-detail change contains planning documents and an approved visual reference only. It needs no deployment, build, migration, configuration, restart or rollback action. Existing comparison rollout steps still apply.


Roll out curated comparisons in two stages. Keep the clean main checkout intact. For the first stage use a separate immutable build from c4fbd07, including the staff picker, back-office/comparison.js, products.css and the old public chooser. Apply the normal build, safety, testing and activation procedure to each stage. Review the migration plan and backup before applying catalog.0011_productcomparisonsuggestion. It creates an empty table with no inferred pairs. No new dependency, environment variable or seed command is required. Avoid mixed-version product deletions and legacy pruning while old workers lack the new relation.

Have authorized support staff prepare assignments through product management. The staff status indicates projected storefront visibility during stage one. Before activating the full main build, confirm at least one visible assignment, review coverage of priority products with support and record intentional gaps. If coverage is missing keep the first stage serving and report pending coverage. Never generate sample mappings in production.

For the second stage publish the current templates, views and matching static assets including landing/compare.css. Invalidate affected caches and reload workers. Verify a named direct comparison from details, no card chooser, redirect of stale public pairs, hidden pair 404s, unavailable source, paused target, guest and member actions and legacy filtered search. Check RTL staff search and exact SKU fallback at phone and desktop widths. To recover, restore the first stage and matching assets with the table intact. Export links before any separately approved destructive reversal. Suspend deletion and pruning if rolling further back to software unaware of the table.

Release the shared product card views and templates with landing/product-card.css, landing/product-card.js, cart-control.js, catalog.css, categories.css, favorites.css, compare.css and origins/explorer.css and explorer.js. Rebuild and publish static assets, invalidate their caches and restart web workers together. The former home-offers assets and origin_product template are retired. This change adds no migrations, dependencies or settings. Verify guest and member cards on home, listings, favorites, origins after country changes and comparison at mobile, tablet and desktop widths. Check pricing, stock, quick add through removal, offer limits, favorites, reduced motion and the current comparison flow for the active stage. Roll back views, templates and the matching static bundle together if controls regress.


Deploy templates/home.html, landing/hero.css and landing/hero.js together. Publish and invalidate both assets, then reload web workers. The hero adds no dependencies, configuration or database migrations. Verify / on mobile, tablet and desktop with multiple category covers. Confirm continuous last-to-first rotation, no direction buttons, swipe and drag, tap to pause and resume, keyboard arrows and category caption links. Reduced motion must start paused. A single image stays static. Restore the previous home template and both assets together if the gallery regresses.

Deploy templates/storefront/header.html with landing/storefront.css and landing/header.js. Refresh both static caches and reload the web service. No new migration, environment variable or dependency is required for the header. Check guest and member navigation on mobile, tablet and desktop. Confirm the full-width header becomes rounded 2px below the viewport top after scrolling and resets at the top. Test search, cart, sign-in and the brand home link. Restore the prior template and static assets together on regression.

The catalog update removes the discount switch from /products/ and retains the homepage link to /products/?discounted=1. Deploy the matching Django views and templates, refresh landing/offers.css and reload web workers. This change adds no migrations or settings. Verify the switch is absent, the deals link still works and the filtered view links back to all products. With offers enabled and eligible products, check the homepage section below categories. Restore the previous web and static release together if needed.

The staff shopping checklist requires a web release, orders.0008_purchase_mark and the matching static bundle. It introduces no environment variables, workers, scheduled jobs or package changes. Apply the additive migration after orders.0007 and before activating the web release. Existing orders start unchecked. Coordinate the first use with buyers to reconcile purchases already made offline.

The showcase refresh affects development fixtures and commands only. No production build, configuration, migration or restart is required for this change alone. Never run the demo on production. In development, verify with the showcase, cart seed and delivery seed tests. Restore the development database and media backup to undo an import. Retain the steps below for outstanding application changes through 13bbe35.

- Customers can save products privately and manage a paginated favorites gallery.
- Staff can schedule, pause, copy and audit limited discounts and review retained sales. Shared and customer quotas and reward comparisons affect checkout.
- Checkout freezes discounted portions and reserves quota pending bank transfer. Receipt review, approval, rejection, expiry and reversals affect reservations and invoices.
- Compact homepage offer cards link photos and descriptions to product details. Cart controls and favorite hearts act independently. The discount limit appears inline.

<!-- inventory -->
Target revision: `06a54880c2732bd6bab28958c7b1d352eab26602`

### Commits in order

- 79bfc4a Document the English server Codex deployment handoff for the Coffee House release
- 1c942d6 Specify limited product discounts and payment reservation rules
- 203a4c5 Verify catalog and checkout regression suites and archive origins and demo photos
- a660432 Persist private product favorites with unique membership and cascading cleanup
- 8c5b999 Add owner-scoped favorite POST actions with safe login and return destinations
- f5e9f19 Batch favorite membership checks and paginate public saved products newest first
- a5a4c01 Quote limited discounts with shared and personal quotas and whole-toman rounding
- 6038b37 Serialize product offer schedules and validate fractional quotas, resume and stale edits
- 19b1914 Freeze order price portions and track idempotent holds, consumption and reversals
- dbf38b2 Connect storefront favorites to a private responsive account gallery
- e26d3e0 Archive add-product-favorites and publish its OpenSpec requirements
- c83042c Guard offer edits and reservations, audit revisions and copy independent schedules
- 4cd99a5 Compare opt-in rewards with limited offers per cart portion
- 0c50a81 Freeze limited discounts at checkout and settle reservations against bank receipts
- fe35796 Enable limited discounts, staff offer management, retained sales reporting and automatic expiry
- 13bbe35 Add compact interactive homepage offer cards with linked product details
- f3f2424 Configure Codex release maintenance and local server deployment reporting
- 3bf60eb Document the main pull, offer rollout, verification and recovery procedure
- d51a64f Detail session rollout, migration dependencies and payment acceptance checks
- f3b96ae Refresh the development showcase with three products per subcategory and sample customer activity
- 8019051 Record development showcase verification and recovery
- 01aad89 Specify shared staff shopping checklist before implementation
- 3ccda28 Consolidate sourcing demand into a shared staff shopping checklist with A4 printing
- 5271f34 Document shopping checklist rollout, staging checks and rollback for Codex
- 19a2883 Remove catalog discount switch and verify homepage showcase promotions
- 6e6f4ad Record catalog switch removal and homepage verification in rollout guide
- 546939b Float the shared storefront header on scroll and simplify navigation
- 3fd1509 Document storefront header rollout and recovery
- dec1a38 Rotate homepage hero images in a seamless swipeable loop without directional controls
- fd23209 Document hero carousel release, verification and recovery
- 291ba48 Unify storefront product cards and animate cart and favorite controls
- 0f44d3a Document shared card release checks and recovery
- d3c759b Specify staff-curated comparison suggestions and legacy link handling
- 846d297 Record documentation-only comparison proposal in handoff
- 4c1635a Prepare comparison assignments in support before switching public navigation
- c4fbd07 Cover concurrent support edits and handle plain form data
- c791de2 Route product comparisons through eligible staff recommendations
- 6746cd5 Document comparison migration, staged coverage check and recovery
- 06a5488 Specify approved responsive product detail and mobile ordering design

### Changed migration files

- `apps/catalog/migrations/0008_favorite.py`
- `apps/catalog/migrations/0009_productoffer.py`
- `apps/catalog/migrations/0010_offer_revision.py`
- `apps/catalog/migrations/0011_productcomparisonsuggestion.py`
- `apps/orders/migrations/0006_priceallocation_allocationevent_and_more.py`
- `apps/orders/migrations/0007_promotional_payment_window.py`
- `apps/orders/migrations/0008_purchase_mark.py`
<!-- end inventory -->

### How to apply this session's changes

The implementation is already on main. Deploy the complete candidate once. Do not replay individual commits, edit application code on the server, run OpenSpec tasks or recreate existing campaigns. The favorites specification was archived and the release instructions moved from deploy.yaml to deploy.md. These documentation changes alone require no migration or restart.

After the pull, run these checks in the release checkout. The inventory target includes the Codex policy commit. The live application SHA must come from the running deployment.

```sh
git status --short --branch
git rev-parse HEAD origin/main
python .codex/refresh_deploy.py --check
git diff --name-only f3f2424 HEAD
```

For this session the last command should list only deploy.md or nothing. For a later release use the new inventory target instead of f3f2424. With the verified running Git revision assigned to LIVE_SHA, use `git diff --stat "$LIVE_SHA" HEAD` to identify outstanding work. If the running application already includes 13bbe35 and only handoff files changed, confirm the worker, migration state and current services before taking the No change path. Never skip a missing migration or failed worker because the checkout is current.

### Implementation and acceptance checklist

Use this table during sections 3 through 5. Exercise writes on an isolated staging copy with test accounts. Keep production checks read-only except for authorized deployment operations.

| Component | Apply with the candidate | Evidence to record |
| --- | --- | --- |
| Shopping checklist | Deploy the Django code and templates, migrate orders.0008 and publish back-office/shopping.css and back-office/shopping.js. | Confirm /back-office/shopping/ opens for active staff and denies ordinary customers. Check the migration and both assets. Run the staging checks below. |
| Favorites | Apply catalog.0008 through Django. Publish landing/favorites.css. No manual import is needed. | Save a product twice, refresh /accounts/profile/ and confirm one entry. Verify isolation with a second account, removal and guest login behavior. |
| Offers and audit history | Apply catalog.0009 and catalog.0010. The latter snapshots existing offers into revisions. Allow time for this data migration. Publish back-office/offers.css and landing/offers.css. | On /back-office/offers/ verify staff access, edit, pause, independent copy and report. Check /back-office/offers/<id>/report/ against held, sold and available quantities. Confirm ordinary customers cannot access staff data. |
| Cart and rewards | Apply orders.0006 for price allocations and events. It depends on catalog.0009. Publish landing/product-detail.js and landing/purchase.css. | Compare /products/?discounted=1, product details, /cart/ and checkout. Test shared and customer limits, fractional availability and rewards both enabled and disabled. Reconcile discounted and regular portions with the stored total in toman. |
| Bank transfer | Apply orders.0007 for the promotional payment window. Preserve the existing persistent private_receipts directory across releases and verify application read and write permissions. Never expose it through the static or media server. | Check the payment and expiry scenarios below. |
| Homepage | Publish landing/home-offers.css, landing/home-offers.js and landing/cart-control.js with the matching Django templates. | With an eligible active offer, check / at mobile, tablet and desktop widths. The red badge pulses without resizing digits. Image and description open the same product. Add, decrease, remove and favorite controls stay on the page for signed-in customers. At the limit the inline message appears without increasing card height. Decreasing clears it. Verify persisted quantity after reload. |

### Shopping checklist acceptance on staging

Run `python manage.py test back_office.tests.test_shopping` on an isolated test database. Use three paid orders in ready-for-sourcing or sourcing with quantities 2, 3 and 5 for one SKU and pack size. Expect 10 and three café shares. Verify coordinated dates, remaining-only filtering, distinct packs, latest partial quantities and substitutes. Exclude cancelled, unpaid, dispatched and delivered orders. The development showcase uses delivered orders, so an empty checklist there is expected.

Check an item, reload in another staff session, then undo. Confirm stale writes return HTTP 409 with current quantities. New demand must remain unchecked. A new shortage revision reopens that order for review. Verify unchanged payment and order statuses. Check phone, tablet, desktop and A4 printing with ticks and notes.

All asset paths above are relative to the static root. Check that the served files match the candidate build. A homepage without eligible offers may correctly omit the section. Do not create live offers just to make cards appear.

### Payment and expiry checks before enabling new quotes

1. In staging use the candidate with STOREFRONT_OFFERS=1. Place a promotional test order. Confirm that the displayed transfer amount matches the frozen order total. The payment deadline is the earlier of 30 minutes from order placement and 20:00 Tehran time on the day before delivery.
2. Upload a test receipt before the deadline. Confirm unrelated users cannot view it. Leave it under review past the deadline and verify the reservation is protected. On a separate approved test case check that the invoice matches the frozen total and quota is consumed once.
3. For overdue pending and rejected test orders run `python manage.py expire_offers` twice. Confirm the first run releases due holds and the second does not release them again. The command prints a count and changes database state. Never run it as a production dry run.
4. After production migrations, use the existing scheduler. For cron, the equivalent schedule is `* * * * * cd /absolute/release/current && /absolute/venv/bin/python manage.py expire_offers`. Substitute verified paths and use the service identity and protected environment loader. For containers use the same command inside the production application runtime. Reuse an existing job if present. Verify two consecutive successful one-minute runs in scheduler logs. A zero count is valid.
5. Record the effective flag, worker evidence and staging results in deployment-status.md. If readiness cannot be verified, keep new quotes paused on first rollout and report the incomplete activation. Keep processing existing payments.

## 3. Prepare the candidate

Use the existing production service manager, runtime, settings, proxy, storage and release lock. Record a rollback point. Verify a recent restorable PostgreSQL backup and recovery coverage for media and private receipts. Keep receipts outside public roots. Preserve secrets, permissions and volumes. Do not copy .env.example over live settings, seed data, enable debug or use the development Compose stack or runserver.

Build the repository Dockerfile with the existing production entrypoint override, or use an isolated candidate environment:

```sh
python -m pip install -r requirements.txt
(cd frontend && npm ci && npm run build)
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py check --deploy
```

For container builds run the Django checks inside the candidate. Resolve errors and review security warnings before proceeding. Verify CI for this release or run the following in isolation with a disposable test database, never on production data:

```sh
python manage.py test accounts catalog cart orders back_office loyalty
node --test frontend/tests/coffee-quiz.test.mjs
```

## 4. Migrate and activate

1. Confirm the production database and enter the established maintenance or compatible rolling procedure. Run `python manage.py migrate --plan`. Compare with the inventory and Django dependencies. Investigate unexpected or destructive operations before proceeding. Run `python manage.py migrate --noinput` once, then `python manage.py migrate --check` and `python manage.py showmigrations catalog orders`. Do not fake migrations or generate new ones.
2. Publish tracked static assets and static/css/output.css through the production pipeline. Use `python manage.py collectstatic --noinput` only with a configured production static destination. Refresh affected caches, including back-office/shopping.css, back-office/shopping.js, landing/home-offers.css, landing/home-offers.js and landing/cart-control.js.
3. Preserve existing flag decisions. STOREFRONT_OFFERS defaults to 1. For a first rollout keep new quotes disabled with STOREFRONT_OFFERS=0 until the payment flow and worker are verified. Configure one production scheduler to run `python manage.py expire_offers` every minute with the web service database, settings and release. Verify successful scheduled runs. Keep expiry and receipt processing active even when new quotes are disabled.
4. Activate the staged web release and updated workers using the existing production supervisor. Enable STOREFRONT_OFFERS=1 for the authorized rollout once ready and reload the affected services. Never override an intentional operational pause.

## 5. Verify and recover

- Verify the live revision, service health, database connectivity, HTTPS responses for / and /products/, static asset responses, recent errors, latency and resource usage. Confirm no pending migrations.
- Check product photo and title navigation, separate cart and favorite controls, inline limits, mobile layout, private saved lists and staff access restrictions. Use authorized test accounts and isolated fixtures for writes.
- In staging verify frozen invoice totals, upload protection during review, expiry of unpaid or rejected reservations and quota reconciliation. Never approve a real transfer based on an image alone. Review bank records before settlement. Do not place live test orders.
- For a checklist regression, revert the compatible web release and static bundle together. Keep the purchase mark table and all rows. Reconcile outstanding purchases with staff before resuming manual buying.
- On failure stop rollout. Before activation keep the previous version serving. For promotion errors disable new quotes and reload the web service while preserving existing reservations, receipt processing and expiry. Restore the prior image and static bundle only if compatible with the migrated schema and outstanding payments. Otherwise isolate affected traffic and escalate for a forward fix. Never drop records, reverse migrations or restore a database without a separately approved recovery plan. Repeat health checks after recovery.

## 6. Always report the actual server state

At the end of every attempt, including a failed pull, blocked check, no-op or rollback, write an English report using [.codex/deployment-status.template.md](.codex/deployment-status.template.md). Fill every field with observed evidence or explain why unavailable. Mark success only after verifying the running revision and required checks.

Write to a private temporary file in the project root (for example .deployment-status.tmp with mode 0600), then rename it atomically to deployment-status.md. Keep the report outside public web roots and out of Git. Preserve a protected copy outside replaceable release directories. If the checkout is unavailable, use the protected operations directory. Return the report path, outcome, running revision and unresolved risks to the operator. Do not publish raw logs, secrets or customer data.
