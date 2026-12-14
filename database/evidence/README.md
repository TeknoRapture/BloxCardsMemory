# Dated evidence ledger

This ledger records later documentation and observations **outside the immutable November card snapshot**. It supplies searchable evidence for cards absent from that snapshot, preserves conflicts, and keeps source dates separate from observation and retrieval dates. The [schema](../schemas/evidence.schema.json) is canonical; generated [evidence pages](../../wiki/evidence.md) provide navigation.

## What a record establishes

Each record identifies its subject, source authority, revision, dates, claims, limitations, and any candidate links to a pinned source definition. Claim confidence concerns the accuracy of recording that evidence; it does not mean confidence that the live game executes it.

| Evidence | What it supports | What remains unverified |
| --- | --- | --- |
| Revision-pinned community wiki text | What that exact wiki revision documents | Official release, unchanged current rules, execution and timing |
| A user-supplied deck export | Names and copy counts in the supplied export | Full collection, ownership, event legality and official precon composition |
| An official set announcement | The set-level announcement | Every card's current definition |
| Pinned source data | Values and relationships declared in that snapshot | Live-game execution |

`card_links` are navigation links with an explicit identity basis. `DISPLAY_NAME_CANDIDATE` and `ALIAS_CANDIDATE` do not merge identities. No source match is required for a new evidence subject; an empty link list is preferable to a fabricated card ID. Raw cost notation, including unexplained `W`, stays raw.

## Append and correct

1. Add a new JSON record under `records/` with a unique evidence ID and source-specific revision. Keep external prose paraphrased; do not copy artwork or long card descriptions.
2. Preserve the exact old record when later evidence changes. A correction may list earlier evidence IDs in `supersedes`; the earlier files remain accessible. Divergent sources can coexist without a supersession claim.
3. If an export or original observation artifact is included, record its repository-relative path and SHA-256. External wiki prose remains in an ignored cache; its content hash and permanent revision URL identify what was read.
4. Run `python3 tools/evidence.py validate`, rebuild the wiki, and run the full validator. References, candidate identities, dates, hashes and supersession cycles are checked.

This read layer deliberately does not implement current-definition promotion. Its schema has no `VERIFIED_CURRENT` status. A future current definition needs a separate reviewed version and selection contract, including resolved identity, availability, rule coverage, conflicts and execution evidence where necessary. Adding another JSONL snapshot currently also requires multi-version lookup and validation work; do not append one and assume the existing single-snapshot tooling selects the right version.

## Query

```bash
python3 tools/evidence.py search "Witch Inquisitor"
python3 tools/evidence.py show "Abbey Tyrant"
python3 tools/evidence.py compare "Abbey Tyrant"
python3 tools/evidence.py show evidence-tekno-rainbow-export-20261213
```

Comparison checks only directly comparable structured metadata. An agreement with old stats does not establish unchanged abilities. Prose, raw costs, unresolved identities, and timing claims remain labelled for review.

See [versioning policy](../../sources/provenance/versioning.md), [current evidence research](../../research/findings/current-evidence-2026-12-14.md), and [the saved rainbow export](../../decks/event/tekno-rainbow-2026-12-13.txt).
