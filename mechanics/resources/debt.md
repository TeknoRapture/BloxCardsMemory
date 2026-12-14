# Debt and the baseplate threshold event

**Continuation note:** The source-defined mechanics below remain historical evidence. [Later revision-pinned documentation](../../research/findings/current-evidence-2026-12-14.md) disagrees on Abbey Tyrant, The Phlogiston Plot and other cards; those claims are kept separately and do not establish live execution.

**Evidence status:** `SOURCE_SNAPSHOT_ONLY`. This page describes the card-definition tables in the unofficial [I0MU/BloxCards snapshot](https://github.com/I0MU/BloxCards/tree/66ae8cd9918e49832b5abc569bf9a9c0d27fe529), inspected on 2026-12-14. It does not establish current official gameplay.

Definitions from `DWFuture.lua` remain **UNRELEASED / PLAYTEST relative to this snapshot**. Their [library settings](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture/Settings.lua) enable `PlayTest`. A set announcement or an expected update does not verify a particular card's release or rules.

## What the Debt token says

The Stud Debt definition uses the token's Neutral cost to represent the amount owed. Its rules description says allied fighters repay that amount instead of generating studs, that the token is removed when the amount reaches zero, and that reaching at least 10 Debt at the player's endstep causes baseplate obliteration. The data checks for zero and for a value greater than nine. These are source-defined rules; repayment scheduling and generation details require an authoritative implementation or live observation. [Stud Debt definition](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DemonWars.lua#L2828-L2911).

“Bankruptcy” is this research project's shorthand for that threshold event. Do not assume that every effect which destroys a baseplate also causes the same event.

## Declared operation order

The threshold handler lists these operations in order:

| Step | Declared operation | Why it matters |
| --- | --- | --- |
| 1 | A zero-card draw operation carrying the Debt explosion presentation tag | This does not declare an extra card drawn. |
| 2 | Dispatch the allied `DebtObliterate` event | Cards listening to this specific event have an opportunity to respond in the declared sequence. |
| 3 | Save a positive `StudDebtObliteration` player flag | Later effects can check whether the event has happened earlier in the game. |
| 4 | Move matching allied baseplate cards to the `Nil` destination | This is the removal operation that follows the event in the table. |

The targeting predicate excludes an internal archetype named `Binglefart`; its practical effect needs verification. The source should not be simplified to an unconditional removal rule without checking targeting semantics. [Threshold operation list and filter](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DemonWars.lua#L2884-L2906).

This is **declared ordering**, not a demonstrated execution trace. Whether an event fully resolves before the next operation, which cards are eligible listeners, and how target lists are refreshed remain open questions.

## Payoffs and conditions in the playtest definitions

| Card | Mechanically relevant source facts | Limitation to preserve |
| --- | --- | --- |
| Abbey Tyrant | Its update ability reads Debt from the baseplate and sets Power to 100 times the amount. Base stats are 0 Power / 800 Health; listed cost is 3 Red. | Current Debt matters. The definition sets Power rather than adding a permanent bonus. Exact update scheduling is unverified. |
| The Gunderworld | At the owner's start, it adds 3 Debt, checks the stored bankruptcy flag, then has a hand-to-field operation for an unranked Red fighter whose Red cost is at most 3. | Requires the terrain, the prior-event flag, an eligible card in hand, and the appropriate turn timing. Target-selection and summon-trigger semantics need verification. |
| Margaret Castor | Listens for the allied Debt obliteration event and moves itself from baseplate or graveyard to field; those zones are explicitly enabled for triggering. | The definition excludes triggering while already on the field. Generic baseplate destruction does not itself prove this particular event will fire. |
| Drakobloxxer Cavalry | A baseplate-removal trigger draws one card and applies a 600-life cost, limited to once per turn; it can also trigger in the baseplate. | The life payment remains explicit. Multiple copies, self-removal, simultaneous departures, and trigger-window eligibility need testing. |
| The Phlogiston Plot | An alternate-cost condition waives its 12 Neutral cost with zero or one allied baseplate card. Its listed 3 Red cost remains. The effect targets both sides' terrains, hands and baseplates, then prevents the caster from casting again that turn. | It declares ten random discards per affected hand, not an unbounded discard primitive. No field-wide removal is listed. Exact clearing behavior depends on operation and hand-limit semantics. |

Sources: [Abbey Tyrant](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L656-L706), [The Gunderworld](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L879-L922), [Margaret Castor](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L923-L957), [Drakobloxxer Cavalry](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L787-L813), [The Phlogiston Plot](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L958-L1013).

The older DemonWars table also contains a Green card, Unnatural Order, that adds 2 Debt and scales a target's Health and Power with the owner's Debt. Debt payoffs therefore appear outside these Red playtest definitions too; this establishes neither faction availability nor a usable current counter. [Unnatural Order](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DemonWars.lua#L2290-L2337).

## Destroy, obliterate and leaving the baseplate

The source distinguishes movement destinations and trigger names. Illicit Prorogator's self-baseplate destruction moves a selected card to the graveyard. Stud Debt's threshold removal moves selected cards to `Nil` and explicitly dispatches a named event beforehand. Cavalry listens for a baseplate departure; Margaret listens for the Debt event. These trigger conditions must remain separate in the graph and future simulator. [Illicit Prorogator](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L731-L765), [Stud Debt](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DemonWars.lua#L2884-L2906).

## Why this remake cannot validate the mechanic

The repository's server handler describes an approximate NPC battle implementation, explicitly skips unsupported effects, and labels some rule constants as assumptions. Its supported-operation table omits both `Debt` and `ActivateTrigger`; its ability gate rejects operations missing from that table. Consequently, these card definitions cannot be validated by simply running this remake and treating the outcome as official Debt behavior. [Runtime qualifications](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ServerScriptService/Handlers/Battlehandlers.lua#L1-L55), [supported operations](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ServerScriptService/Handlers/Battlehandlers.lua#L1037-L1137), [unsupported-operation rejection](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ServerScriptService/Handlers/Battlehandlers.lua#L2164-L2183).

## Navigation

- [Medieval Clash balance investigation](../../strategy/balance-analysis/medieval-clash.md)
- [Open questions and reproducible checks](../../research/unresolved/debt-questions.md)
- [Typed relationship graph](../../relationships/graph/debt-seed.json)
- [Tekno's reported observation](../../battle-journal/observations/2026-12-14-debt.md)
