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
- [x] Add a separate dated evidence ledger, 21 revision-pinned community card claims, source comparisons, generated pages and candidate backlinks.
- [x] Import a focused 16-record quest/reward dataset, including beginner completion, Duelist Devil and Demon Wars rewards, with safe parsing and exact provenance.
- [ ] Reconcile source identities across repositories and released versions with evidence.
- [ ] Normalize ability targets, conditions, sequencing, and resolution in a structured intermediate representation where permitted and verified.
- [ ] Expand reviewed mechanics, token relations, actual set membership, quests, NPCs, and acquisition methods.
- [ ] Add explicitly dated current definitions without rewriting the initial snapshot.

## Phase 3 — Verification: first investigation complete; live evidence outstanding

- [x] Separate official set-level announcement evidence from individual playtest definitions.
- [x] Identify the remake server's unsupported Debt behavior and prevent false simulation claims.
- [x] Preserve High Treason's Debt discrepancy and Phlogiston Barrel's frequency discrepancy.
- [x] Recover and preserve Tekno's exact supplied rainbow export (40 cards / 15 names), without inferring ownership or official precon composition.
- [x] Obtain dated community text for 12 of its 15 names and identify eight deck slots whose rules remain unresearched.
- [ ] Obtain the full mono-red event export and verify both lists against the event's actual deck restrictions and current composition.
- [ ] Verify current availability, costs, effects, restrictions, targets, and timing for their cards.
- [ ] Resolve [the prioritized Debt questions](research/unresolved/debt-questions.md) with screenshots, official rulings, or reproducible in-game observations.
- [ ] Compare later patches with pinned historical versions; no scheduled monitoring is currently configured.

## Phase 4 — Strategic intelligence: lookup and inspection implemented; recommendations deferred

- [x] Search metadata and show exact definitions with ambiguity warnings.
- [x] Traverse a curated graph while preserving conditions and evidence labels.
- [x] Inspect supplied exports, aggregate aliases by identity, and compare explicit ownership without inventing missing quantities.
- [x] Validate all inventory identities before inferring zero from complete-collection omissions; preserve unresolved names and distinct library-qualified identities.
- [x] Write conditional rainbow matchup hypotheses that cite the new evidence and state their execution gaps.
- [ ] Import complete or explicitly partial inventories for Tekno and Xavier.
- [ ] Implement verified deck-legality, resource-curve, and acquisition-aware recommendation rules.
- [ ] Expand the battle journal with game states, decisions, outcomes, and corrections.
- [ ] Evaluate conditional counters with affordable cards and actual event restrictions.
- [ ] Automate candidate synergy discovery while distinguishing it from proven combos and win rates.

## Phase 5 — Simulation: gated by validated rules

Do not use the approximate reference remake as a complete rules engine. Follow the [simulator acceptance gates](simulator/README.md): establish a supported execution contract, deterministic tests, replayable cases, and verified card semantics before statistical matchup evaluation.

## Next focused work package

1. Obtain the full red faction export and current card text for Aenigma Scholar, Pumpkindread Knight and Urbis, the Holy Isles. The recovered rainbow export does not need to be requested again.
2. Check Abbey Tyrant's cast/attack Power changes, The Phlogiston Plot's prepared effect, High Treason's Debt amount and actual Debt timing against a dated live game. Preserve both community and snapshot versions until resolved.
3. Resolve candidate identities and literal cost discrepancies, then evaluate the [rainbow matchup hypotheses](strategy/matchups/medieval-clash-rainbow-working-notes.md) under the actual event restrictions.
4. Add current definitions only with an explicit multi-version selection/import-report design. The evidence ledger is not a current-rules overlay, and the original card tooling still validates one imported snapshot.

See [continuation verification and handoff](research/findings/continuation-verification.md) for completed work and remaining gates.
