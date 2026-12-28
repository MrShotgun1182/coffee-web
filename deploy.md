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

Last application change for this release: `13bbe359ba82dd7ac2dc0f973f3a7ea2316f937c`. The subsequent handoff policy and report template require no application restart.

- Customers can save products privately and manage a paginated favorites gallery.
- Staff can schedule, pause, copy and audit limited discounts and review retained sales. Shared and customer quotas and reward comparisons affect checkout.
- Checkout freezes discounted portions and reserves quota pending bank transfer. Receipt review, approval, rejection, expiry and reversals affect reservations and invoices.
- Compact homepage offer cards link photos and descriptions to product details. Cart controls and favorite hearts act independently. The discount limit appears inline.

<!-- inventory -->
Target revision: `f3f24247372c776fff8a61920f267c2188984c4b`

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

### Changed migration files

- `apps/catalog/migrations/0008_favorite.py`
- `apps/catalog/migrations/0009_productoffer.py`
- `apps/catalog/migrations/0010_offer_revision.py`
- `apps/orders/migrations/0006_priceallocation_allocationevent_and_more.py`
- `apps/orders/migrations/0007_promotional_payment_window.py`
<!-- end inventory -->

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
2. Publish tracked static assets and static/css/output.css through the production pipeline. Use `python manage.py collectstatic --noinput` only with a configured production static destination. Refresh affected caches, including landing/home-offers.css, landing/home-offers.js and landing/cart-control.js.
3. Preserve existing flag decisions. STOREFRONT_OFFERS defaults to 1. For a first rollout keep new quotes disabled with STOREFRONT_OFFERS=0 until the payment flow and worker are verified. Configure one production scheduler to run `python manage.py expire_offers` every minute with the web service database, settings and release. Verify successful scheduled runs. Keep expiry and receipt processing active even when new quotes are disabled.
4. Activate the staged web release and updated workers using the existing production supervisor. Enable STOREFRONT_OFFERS=1 for the authorized rollout once ready and reload the affected services. Never override an intentional operational pause.

## 5. Verify and recover

- Verify the live revision, service health, database connectivity, HTTPS responses for / and /products/, static asset responses, recent errors, latency and resource usage. Confirm no pending migrations.
- Check product photo and title navigation, separate cart and favorite controls, inline limits, mobile layout, private saved lists and staff access restrictions. Use authorized test accounts and isolated fixtures for writes.
- In staging verify frozen invoice totals, upload protection during review, expiry of unpaid or rejected reservations and quota reconciliation. Never approve a real transfer based on an image alone. Review bank records before settlement. Do not place live test orders.
- On failure stop rollout. Before activation keep the previous version serving. For promotion errors disable new quotes and reload the web service while preserving existing reservations, receipt processing and expiry. Restore the prior image and static bundle only if compatible with the migrated schema and outstanding payments. Otherwise isolate affected traffic and escalate for a forward fix. Never drop records, reverse migrations or restore a database without a separately approved recovery plan. Repeat health checks after recovery.

## 6. Always report the actual server state

At the end of every attempt, including a failed pull, blocked check, no-op or rollback, write an English report using [.codex/deployment-status.template.md](.codex/deployment-status.template.md). Fill every field with observed evidence or explain why unavailable. Mark success only after verifying the running revision and required checks.

Write to a private temporary file in the project root (for example .deployment-status.tmp with mode 0600), then rename it atomically to deployment-status.md. Keep the report outside public web roots and out of Git. Preserve a protected copy outside replaceable release directories. If the checkout is unavailable, use the protected operations directory. Return the report path, outcome, running revision and unresolved risks to the operator. Do not publish raw logs, secrets or customer data.
