# Versioning and evidence

## Three separate questions

| Dimension | Meaning | Initial import treatment |
| --- | --- | --- |
| Release | Is this definition known to be released, playtesting, historical, or unknown? | Playtesting provenance stays `UNRELEASED_PLAYTEST`; ordinary source presence does not establish release. |
| Verification | What has actually been checked? | `SOURCE_SNAPSHOT_ONLY` means the pinned source was inspected, not the live game. |
| Scope | Is the entry a token, NPC-only, test-only, player card, or unresolved? | Preserve explicit flags and identify uncertainty. |

The status labels in [the approved prompt](../../PROJECT_PROMPT.md) are retained conceptually, but separated into dimensions so that, for example, an unreleased token can be represented without discarding either fact. `HISTORICAL` describes an older definition's relationship to an established later version; age alone does not prove a particular card has changed.

## Promoting a definition

1. Identify the exact internal card identity, not only matching artwork or a similar display name.
2. Obtain dated evidence of availability and current card text or observed behavior. An official set announcement confirms the set announcement, not every development definition.
3. Compare costs, stats, targets, restrictions, triggers, and timing with the snapshot. Record differences and unresolved conflicts.
4. Add the verified version and supporting evidence while retaining the old definition. Record observer, date, game version if visible, and confidence separately from source retrieval.
5. Reassess affected graph edges, deck suggestions, and matchups. Do not automatically promote associated cards or inferred combos.

## Source snapshot versus runtime

The primary source is [I0MU/BloxCards](https://github.com/I0MU/BloxCards), described by its owner as a remake for playtesting. The imported version is pinned to [commit 66ae8cd](https://github.com/I0MU/BloxCards/commit/66ae8cd9918e49832b5abc569bf9a9c0d27fe529), committed November 11, 2026. Inspection on December 14 does not make those definitions December 14 live rules.

The [DWFuture settings](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture/Settings.lua) identify that library as playtesting. Preserve this provenance even when a card with the same name is observed in a released event.

Every current-game conclusion must identify its evidence. Player observations, card descriptions, source behavior, and runtime experiments may disagree; retain the disagreement for resolution.

## Implemented continuation evidence layer

The [dated ledger](../../database/evidence/README.md) and [generated evidence index](../../wiki/evidence.md) now preserve later documentation and user exports without modifying the initial card records. Community wiki claims have exact revision IDs, edit dates, content hashes and candidate identity links. They are not a current-rules overlay. No source definition is promoted automatically. The original JSONL card pipeline still needs explicit multi-version selection and per-snapshot report support before adding a second imported version.
