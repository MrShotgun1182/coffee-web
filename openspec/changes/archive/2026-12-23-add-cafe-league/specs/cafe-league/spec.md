# Cafe League

## Purpose

Give cafés a fair monthly competition that rewards repeat purchases and verified introductions while protecting commercial data.

## ADDED Requirements

### Requirement: Optional membership and privacy
The system SHALL offer signed-in customers a league link from the dashboard, require explicit enrollment and one approved complete profile per café, and preserve access to shopping without enrollment. It SHALL use a generated alias unless the member consents to displaying their café name or logo.

#### Scenario: Customer declines enrollment
- **WHEN** a customer skips the league or leaves their profile incomplete
- **THEN** they can still order and no league entry is published for them

#### Scenario: Member withdraws display consent
- **WHEN** a member revokes consent
- **THEN** current and historical standings use the alias and omit the logo without changing the score

### Requirement: Published season policy
Authorized staff SHALL configure a monthly Tehran-local Jalali season, thresholds, scoring caps, weekly missions, tie rules, prize schedule and funded budget before publication. The system SHALL reject overlapping seasons, negative amounts and awards exceeding the budget, lock published rules and audit staff actions.

#### Scenario: Recognition only
- **WHEN** staff publish with a zero prize budget
- **THEN** members see badge awards only and no financial prize is issued

#### Scenario: Rules are frozen
- **WHEN** staff attempt to edit a running season's scoring rules
- **THEN** the system rejects the change and allows a different policy for a future season

### Requirement: Capped scoring and weekly missions
The system SHALL calculate nonredeemable league scores from paid, delivered net goods during membership. It SHALL aggregate before rounding, apply independent caps for spend, weeks, streaks, categories, new products, referrals and missions, and reconcile corrections exactly once. It SHALL show each member their own progress and dates.

#### Scenario: Splitting orders does not multiply rewards
- **WHEN** the same items totaling 5,000,000 toman are delivered in one or several orders in the same week under the pilot rules
- **THEN** the spend component is 500 points and the first-order and weekly bonuses each apply at most once

#### Scenario: Small café outranks a larger buyer
- **WHEN** one café spends 30 million in one week and another spends 8 million over four consecutive qualifying weeks with one valid referral, both earn the three-category bonus and neither earns other bonuses under the pilot rules
- **THEN** the second café scores 2,400 and ranks above the first with 1,950

#### Scenario: Corrected order
- **WHEN** a shortage and matching return remove a qualifying item before finalization and reconciliation runs twice
- **THEN** only the net loss is deducted once and affected mission completions and ranks are recomputed

#### Scenario: Weekly challenge
- **WHEN** a member reaches the published weekly category target twice within its window
- **THEN** progress shows completion and only one bonus counts toward the season mission cap

### Requirement: Verified referrals
The system SHALL bind one inviter to a new café at registration using a shareable code, require its first paid and delivered order to meet the published minimum and require staff verification. It SHALL reject self-invites, duplicates and repeat grants.

#### Scenario: Pending invitation
- **WHEN** an invited café registers or uploads a receipt
- **THEN** the inviter sees a pending count and receives no points

#### Scenario: Approved invitation
- **WHEN** the first eligible delivery is verified twice within the season
- **THEN** the inviter earns one referral award subject to the cap and sees no purchase details

### Requirement: Member standings
The system SHALL show private progress until ten distinct enrolled cafés have qualifying purchases. At that threshold it SHALL show members a podium, ranked table, own position, daily movement, gap to overtake and time remaining. Peer data SHALL exclude spend, items, score breakdown and contact information.

#### Scenario: Small cohort
- **WHEN** nine cafés qualify
- **THEN** each sees only personal progress, goals and published rules

#### Scenario: Stable ordering
- **WHEN** qualifying members tie on points
- **THEN** more qualifying weeks up to four wins, followed by earlier first qualifying delivery and then lower enrollment ID

#### Scenario: Gap to next place
- **WHEN** a member has 2,150 points and the next higher score is 2,300
- **THEN** the member sees that 151 points would overtake that score

### Requirement: Season settlement and lasting honors
The system SHALL close scoring by delivery time, require authorized review before finalization and grant permanent podium, top-ten, four-week streak and five-verified-referral badges once per achievement scope. It SHALL preserve past results and reset only league scores at rollover. The published policy SHALL disclose any minimum participation for prizes.

#### Scenario: Boundary and retry
- **WHEN** a delivery occurs exactly at the next season start and staff finalize the preceding period twice
- **THEN** that delivery belongs only to the new season and prior winners receive each badge or funded prize once

#### Scenario: Post-settlement return
- **WHEN** a return changes a finalized score
- **THEN** the system flags the discrepancy for audited review without silently reissuing prizes
