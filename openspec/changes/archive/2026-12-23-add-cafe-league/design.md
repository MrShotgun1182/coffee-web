# Design

## Context

The SRS allows customers to order without a café profile. Orders have distinct payment and fulfillment states. Shortages and manual returns can describe the same loss. Use the final delivered merchandise value once, excluding delivery charges and discounts. Keep the existing order dashboard as the default view.

## Goals / Non-Goals

**Goals**

Help small cafés compete through repeat purchases, make results reproducible and place a ceiling on financial exposure.

**Non-Goals**

No cash wallet, public spending reports, multi-division leagues, sponsored prizes, social publishing, SMS, product review system or automatic marketing in this release.

## Decisions

1. Use one optional league per Jalali month in Asia/Tehran. Store UTC start-inclusive and end-exclusive boundaries. Saturday starts a week. Clip weekly windows to the season. Count the first four distinct qualifying weeks for weekly points and examine every four-week streak. Attribute an order to its delivery time once paid. Exclude deliveries before enrollment. Require a completed café profile and staff approval of one account per café for competition. Other customers retain normal checkout.
2. Keep a versioned season policy, enrollment records, attributed order contributions and unique mission completions in a Django loyalty app. Reconcile from authoritative order, fulfillment, shortage and return records after committed changes and via a repeatable catch-up command. Lock affected memberships in stable order. Recompute totals from contributions, avoiding incremental rounding and duplicate refunds. Retain the original order item values for audit.
3. Suggested pilot scoring uses 10 league points per complete 100,000 toman of cumulative eligible spend, capped at 1,500. Add 100 for first purchase, 150 per active week up to four, 400 for four consecutive weeks, 200 for three distinct delivered categories, 30 per first-ever product up to five, 300 per verified referral up to two and up to 300 total for published weekly challenges. Count distinct products across variants by product ID. Snapshot categories at purchase. Define a minimum weekly spend before publication to discourage token orders.
4. Sort by descending total, then descending active weeks capped at four, then earliest qualifying delivery, then stable enrollment ID. Show the difference plus one to overtake a higher score. Compare movement with the previous local day's closing rank. Hide movement when no comparison exists. Provide aliases by default and require separate consent for a café name or logo.
5. Freeze new entries at month end. Reconcile late confirmations and corrections before staff finalize results. Record a unique award per season, member and award type. Later corrections require an audited review before changing published winners. Preserve historical badges across resets. Use an aggregate leaderboard query for the pilot and defer caching until measured demand warrants it.
6. Keep financial points in a separate append-only ledger. An illustrative pilot gives one purchase point per complete 100,000 toman at 500 toman per point. A 5,000,000 toman eligible purchase yields 50 purchase points and 500 spend-based league points before bonuses. Financial rates are proposals only. Reserve both campaign budget and customer balance transactionally. Keep prize and purchase budgets separate. Reject overlapping discounts. Retain the order's discount allocation on invoices and prorate it across delivered items for returns.
7. Launch with financial features disabled. Pilot with staff accounts, then invite cafés. Monitor first-to-second-order conversion within 30 days, active cafés, repeat weeks, valid referrals and outstanding liabilities. Pause new enrollment or future grants independently while honoring balances and published prizes.

## Risks / Trade-offs

- A small cohort can expose purchasing patterns. Use aliases, capped mixed scores and a minimum cohort. Never expose score components to peers.
- Duplicate cafés can inflate invitations. Require staff verification before credit and preserve reasoned rejection records.
- Monthly boundaries can split a week. Display exact local dates and qualifying thresholds before entry.
- Budget caps can disappoint buyers. Show availability before checkout and honor reservations through settlement.

## Open Questions

Confirm minimum qualifying spend, redemption rates, prize amounts and budget with the operator before enabling monetary benefits. No funding is assumed.
