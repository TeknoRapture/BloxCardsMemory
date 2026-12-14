# Initial implementation verification

Checked on **December 14, 2026** against the pinned primary source commit `66ae8cd9918e49832b5abc569bf9a9c0d27fe529`. These checks validate this repository's import and navigation, not the current Roblox game's rules or balance.

## Executed checks

| Check | Result |
| --- | --- |
| Safe parser, metadata import, provenance, and immutable-output tests | 23 passed |
| Identity ambiguity, alias aggregation, partial ownership, malformed quantities, and graph traversal tests | 9 passed |
| Total unit tests | **32 passed** |
| Source file integrity | All 31 library files and 13 settings files matched pinned Git blob hashes and byte sizes |
| Card JSON Schema | All **8,622** records passed |
| Repeat import | The same pinned inputs reproduced the committed shard content; immutable-output checks accepted the unchanged result |
| Wiki generation | **4,378** top-level card pages and **28** nonempty library indexes generated |
| Initial graph | **23** nodes, **26** edges, and **13** card nodes linked to canonical card and definition IDs |
| Current-only lookup | Returned zero matches, consistent with the absence of independent current verification |
| Name collision lookup | Stormchaser's Gambit reported multiple source identities instead of silently selecting one |

The final complete-corpus and relative-link validation **passed with zero errors**, including **26,404 relative Markdown file targets**. Its result is recorded in `sources/manifests/validation-report.json`. The check covers schemas, immutable shard hashes, provenance, playtest status, artwork parent IDs, graph endpoints and canonical references, collection shape, and relative Markdown file targets. It does not validate remote-page availability or every Markdown heading anchor.

## Corrections made during independent review

- Aggregated raw spellings and aliases by resolved identity before computing ownership shortfalls.
- Rejected malformed inventory quantities instead of treating them as zero owned.
- Made unqualified key/display-name collisions ambiguous; source-key interpretation is explicit.
- Kept zero-stat resource tokens such as Stud Debt from being asserted to be action cards.
- Indexed legacy direct `Effect.Power` strings while excluding numeric stats and nested metadata expressions. This corrected **259** record operation inventories without changing source-record or release-status counts.

## Reproduce

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m unittest discover -s tests -v
python3 tools/validate.py
```

To reproduce acquisition and import as well, use the commands in [tools/README.md](../../tools/README.md). Third-party Lua is downloaded only into ignored cache and is never executed.

## Remaining limits

No live matches, current card-level release checks, full player-inventory verification, deck win-rate tests, or battle simulation were performed. The importer extracts metadata and ability references; it is not an interpreter for the complete game rules. See the [roadmap](../../ROADMAP.md) and [Debt verification queue](../unresolved/debt-questions.md).
