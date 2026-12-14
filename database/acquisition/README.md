# Acquisition and quest facts

The [selected quest dataset](i0mu-66ae8cd-quests.json) records 16 definitions from the pinned November 11, 2026 I0MU snapshot: seven beginner-task records, the three-part Duelist Devil chain, and six Demon Wars faction reward records. It is a focused selection, not a complete quest catalogue.

Every record keeps a stable source-derived ID, versioned definition ID, exact source span and hash, raw stat thresholds, prerequisite declarations, factual rewards, and resolved reward-card identities. `ABSENT`, `EXPLICIT_NIL`, and `EXPLICIT_VALUE` prerequisites remain distinct. Names and list order never create an implicit requirement.

All records remain `SOURCE_SNAPSHOT_ONLY`, with current availability and release status `UNKNOWN`. Reward values describe that source version. A quest prerequisite does not itself prove an NPC's live battle-unlock condition. These records do not change either player's inventory or promote any card definition to verified current.

The tool imports literal data without executing Lua. It excludes quest descriptions, artwork, and upstream program code, and rejects unsupported expressions, duplicate fields, source-byte mismatches, and conflicting immutable output. Reward resolution uses the exact source key at the same pinned repository revision; later card versions cannot silently replace it.

## Commands

```bash
python3 tools/acquisition.py import --fetch
python3 tools/acquisition.py search "Travelling Student"
python3 tools/acquisition.py search "Spicy316"
python3 tools/acquisition.py show CompleteStarterQuests
python3 tools/acquisition.py validate
python3 tools/acquisition.py wiki
```

`--fetch` acquires only the two pinned quest modules into the ignored source cache. Omit it when the inputs are already available. Importing the same bytes must reproduce the existing dataset; a different historical definition requires a separate version.

The [generated source index](../../wiki/quests/source-quests.md) is rebuilt from canonical data. Reviewed interpretation lives in the [beginner-task guide](../../wiki/quests/beginner-tasks.md), [Duelist Devil guide](../../wiki/quests/duelist-devil.md), and [faction-reward guide](../../wiki/quests/demon-wars-faction-rewards.md).
