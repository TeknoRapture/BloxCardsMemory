# Demon Wars faction reward leads

**Evidence level:** source-snapshot facts from the unofficial November 11, 2026 remake. These are acquisition leads for comparison with the live event, not verified December Medieval Clash rewards or deck contents.

The source has one faction-joining record and five point-counter records. Their exact thresholds, pack quantities and declared prerequisites are in the [generated faction-reward section](source-quests.md#demon-wars-faction-rewards), backed by [AllQuests.lua](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/Quest/AllQuests.lua#L5037-L5143).

## Interpretation limits worth preserving

- Joining a faction is associated with a BloxBux reward in the source. The point milestones name Demon Wars packs, with foil-pack names used for the later records. Those names do not prove today's product pools or that an event starter deck contains any particular card.
- The point records use `DWCurrencyEarned` and carry `IsAddition = true`. The structured data preserves both the raw thresholds and that flag. Do not turn the numbers into a cumulative event-total requirement without verifying the counter and award semantics.
- `EarnDWCurrency5` has **no `Requirement` field** in this version. The preceding four point records have explicit prerequisite keys. The importer preserves the absence; it does not invent a fifth link because the records are adjacent or numbered in sequence. [Last two definitions](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/Quest/AllQuests.lua#L5109-L5143).

The next evidence should be a dated live event rewards panel, the counter behavior around a claim, and the actual faction deck exports. The card and balance questions remain in the [Medieval Clash investigation](../../strategy/balance-analysis/medieval-clash.md).
