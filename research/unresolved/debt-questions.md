# Debt verification queue

**Continuation evidence:** [Twenty-one dated community card revisions](../findings/current-evidence-2026-12-14.md) provide competing descriptions, including a 13-Debt High Treason claim. They do not resolve live execution. Tekno's [full rainbow export](../../decks/event/README.md) has been recovered; the red list and three rainbow rules remain missing.

**Scope:** unresolved questions raised by the 2026-12-14 inspection of the unofficial [pinned source snapshot](https://github.com/I0MU/BloxCards/tree/66ae8cd9918e49832b5abc569bf9a9c0d27fe529). Open items must not be promoted into verified live rules.

## Source conflicts

| ID | Source disagreement | Required resolution |
| --- | --- | --- |
| DEBT-001 | High Treason's effect description gives 13 Debt; the adjacent operation list gives 8. [Lines 855–878](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L855-L878). | Capture current card text and a before/after Debt trace from a legal cast. Store description and execution evidence separately; do not choose either snapshot value as current by default. |
| DEBT-002 | Phlogiston Barrel's description uses a per-turn frequency, while its ability sets `TotalTriggerLimit = 1`. [Lines 6–31](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L6-L31). | Test the same surviving instance across two turns, recording noncombat damage and trigger results. A total-instance limit, per-turn limit and reset-on-reentry behavior must remain separate possibilities. |
| DEBT-003 | Plot's description says to clear hands, while its operations request ten random discards per affected hand. It also lists color-by-color baseplate operations. [Lines 958–1013](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L958-L1013). | Verify the current hand cap and whether all intended baseplate categories are removed, including Neutral cards, Debt tokens and inert cards. Avoid assuming the remake's guessed cap is authoritative. |

## Mechanical checks

| ID | Question | Small reproducible check |
| --- | --- | --- |
| DEBT-004 | Which playtest cards are released, and which definitions changed? | For each exact source key, capture current availability and rules with a dated source. Keep the old snapshot intact; update release evidence independently from rule verification. |
| DEBT-005 | Does the Debt event fully resolve before baseplate removal? | Record a threshold crossing with Margaret in the baseplate, repeat with Margaret in the graveyard, and inspect the resulting zones. Control other triggered effects and use the current game version. |
| DEBT-006 | Does the stored prior-bankruptcy flag persist through later resource changes? | After one confirmed event, remove or repay new Debt, then observe Gunderworld on a later own start with one qualifying hand card. |
| DEBT-007 | What qualifies for Gunderworld's summon, and do cast abilities fire? | Test current rank/color/Red-cost boundaries separately; record total cost, additional color requirements, the selected card, and any entry/cast triggers. Do not equate casting and moving to the field. |
| DEBT-008 | When does Abbey Tyrant update its Power? | Record Power before and after adding Debt, partial repayment, full repayment and the threshold event, before any attack. |
| DEBT-009 | Does Cavalry trigger on its own departure, and how do simultaneous departures and multiple copies behave? | Start with one copy, then two; compare a single departure with a whole-baseplate event. Record both draw and life changes and repeat in a later turn. |
| DEBT-010 | Are fighter generation, repayment and threshold checks ordered as the token's description suggests? | Use a known Debt amount near the threshold and a controlled set of generators. Record every resource transition through the endstep. |
| DEBT-011 | Are ordinary destruction and Debt obliteration distinct for all listeners? | Compare a selected baseplate card moving to the graveyard with the threshold event. Record Margaret, Cavalry and any death triggers separately. |
| DEBT-012 | How does the internal exclusion filter affect threshold removal? | Resolve the source's non-`Binglefart` target predicate against the real matcher or current observed targets before treating the removal as unconditional. [Source filter](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DemonWars.lua#L2893-L2906). |

## Matchup and ownership gaps

- The full red event export is still needed. Tekno's complete supplied rainbow export is preserved, while its status as the official unmodified precon and its live legality remain unverified.
- Separate confirmed card ownership, copies owned and acquisition costs for Tekno and Xavier. A deck export is evidence about that deck, not an exhaustive inventory.
- Identify actual zero-cost or alternate-cost routes in played games. Record whether each action was a paid cast, an alternate-cost cast or a summon from another zone.
- Validate candidate counters against the event's real restrictions before recommending a purchase or deck change.
- Keep draw order, turn order, decisions and patch version with each matchup result.

## Runtime limitation

The remake's supported-operation table omits `Debt` and `ActivateTrigger`, and its gate rejects an ability with an unsupported operation. Its header also records approximations. Repairing or extending that remake would create a new model; it would not supply evidence of the official game's behavior. [Runtime header](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ServerScriptService/Handlers/Battlehandlers.lua#L1-L55), [operation list](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ServerScriptService/Handlers/Battlehandlers.lua#L1037-L1137), [rejection gate](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ServerScriptService/Handlers/Battlehandlers.lua#L2164-L2183).

Links: [Debt mechanics](../../mechanics/resources/debt.md) · [Balance investigation](../../strategy/balance-analysis/medieval-clash.md) · [Graph](../../relationships/graph/debt-seed.json).
