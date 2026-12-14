# Implementation roadmap

The [approved prompt](PROJECT_PROMPT.md) is the long-term brief. This roadmap records implementation status without implying that a historical source import establishes expert current-game knowledge.

## Phase 1 — Foundation and acquisition: implemented for the initial snapshot

- [x] Inspect all four named reference repositories and record pinned source versions, coverage, license uncertainty, and reliability limits.
- [x] Establish agent instructions, source manifests, independent collection files, and an evidence/version policy.
- [x] Define a structured card schema separating source identity, display names, artwork, release, verification, and scope.
- [x] Build a deterministic, non-executing Lua importer with source-integrity checks and immutable output guards.
- [x] Import all 31 primary library modules and 13 settings files; count base definitions, artwork variants, and display names separately.
- [x] Add meaningful tests and validate every imported record.

Completion here means a reproducible foundation with explicit limitations. It does not mean every current card or game rule has been verified.

## Phase 2 — Knowledge construction: initial corpus implemented; semantic expansion remains

- [x] Generate card pages, source-library indexes, and links to exact source records and definitions.
- [x] Seed the Debt interaction graph and generate reverse links.
- [x] Preserve original research, conflicts, and user observations independently from imported metadata.
- [ ] Reconcile source identities across repositories and released versions with evidence.
- [ ] Normalize ability targets, conditions, sequencing, and resolution in a structured intermediate representation where permitted and verified.
- [ ] Expand reviewed mechanics, token relations, actual set membership, quests, NPCs, and acquisition methods.
- [ ] Add explicitly dated current definitions without rewriting the initial snapshot.

## Phase 3 — Verification: first investigation complete; live evidence outstanding

- [x] Separate official set-level announcement evidence from individual playtest definitions.
- [x] Identify the remake server's unsupported Debt behavior and prevent false simulation claims.
- [x] Preserve High Treason's Debt discrepancy and Phlogiston Barrel's frequency discrepancy.
- [ ] Obtain the current full mono-red and green/blue/yellow event deck exports.
- [ ] Verify current availability, costs, effects, restrictions, targets, and timing for their cards.
- [ ] Resolve [the prioritized Debt questions](research/unresolved/debt-questions.md) with screenshots, official rulings, or reproducible in-game observations.
- [ ] Compare later patches with pinned historical versions; no scheduled monitoring is currently configured.

## Phase 4 — Strategic intelligence: lookup and inspection implemented; recommendations deferred

- [x] Search metadata and show exact definitions with ambiguity warnings.
- [x] Traverse a curated graph while preserving conditions and evidence labels.
- [x] Inspect supplied exports, aggregate aliases by identity, and compare explicit ownership without inventing missing quantities.
- [ ] Import complete or explicitly partial inventories for Tekno and Xavier.
- [ ] Implement verified deck-legality, resource-curve, and acquisition-aware recommendation rules.
- [ ] Expand the battle journal with game states, decisions, outcomes, and corrections.
- [ ] Evaluate conditional counters with affordable cards and actual event restrictions.
- [ ] Automate candidate synergy discovery while distinguishing it from proven combos and win rates.

## Phase 5 — Simulation: gated by validated rules

Do not use the approximate reference remake as a complete rules engine. Follow the [simulator acceptance gates](simulator/README.md): establish a supported execution contract, deterministic tests, replayable cases, and verified card semantics before statistical matchup evaluation.

## Next focused work package

Collect and version the actual event lists and card definitions; resolve Debt timing and payoff interactions; then compare the two decks with explicit collection constraints. This is the next useful step toward reliable play advice.
