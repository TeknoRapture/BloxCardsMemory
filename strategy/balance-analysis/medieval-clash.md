# Medieval Clash: initial Debt investigation

**Continuation note:** This page analyzes the November source snapshot. [Later community evidence](../../research/findings/current-evidence-2026-12-14.md) differs materially for several cards. See the [preserved rainbow export and conditional matchup notes](../matchups/medieval-clash-rainbow-working-notes.md) before applying this historical model to current play.

**Status:** an evidence-backed research case, with no verified current matchup result. The playtest card definitions discussed here are `UNRELEASED_PLAYTEST` relative to source snapshot `66ae8cd9918e49832b5abc569bf9a9c0d27fe529`, and their verification status is `SOURCE_SNAPSHOT_ONLY`. This page was first assembled on 2026-12-14.

## Finding

Tekno's report has a concrete counterpart in the reference card data: several Red definitions reward accumulating Debt or losing the baseplate. A strategy that treats bankruptcy solely as an economic punishment can help that engine reach a payoff. The source supports taking that interaction seriously. It does not establish that the live event deck is unbeatable, that all copies use these rules, or what its win rate is. See the [card-by-card mechanics and pinned sources](../../mechanics/resources/debt.md).

## How the package could generate an advantage

The following is **strategic inference from source-defined interactions**, not a demonstrated combination or a reconstructed match.

1. **Debt buys immediate effects.** Lowly Squire pairs a deck search with 10 Debt; Royal Torturer applies 3 Debt to each side; Illicit Prorogator and Sacrilege combine self-baseplate removal with further Debt. These are candidate enablers, and their actual effectiveness depends on costs, legal targets and the live rule definitions. [Squire](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L620-L655), [Prorogator and Torturer](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L731-L786), [Sacrilege](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L814-L854).
2. **Debt can become combat strength before it is cleared.** Abbey Tyrant's Power tracks the Debt amount. Giving that player more Debt can therefore increase a threat rather than suppress it. Whether the additional Power is usable before the threshold event depends on timing. [Tyrant](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L656-L706).
3. **The threshold event can unlock continuing value.** The Gunderworld checks a stored “has happened” flag rather than merely the present Debt amount. Margaret listens for the specific event and can move to the field from the graveyard or baseplate. These conditions explain why baseplate loss might be planned. [Gunderworld and Margaret](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L879-L957).
4. **An emptied baseplate can satisfy another discount condition.** The Phlogiston Plot waives its Neutral component with zero or one allied baseplate card. Its effect pressures both players' resources, and its owner may already have planned for low baseplate dependence. The source still lists a Red component and a same-turn casting restriction. [Plot](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/DWFuture.lua#L958-L1013).

These routes require distinct prerequisites. Combining their benefits in one explanation does not prove that a single deck draws, affords and sequences all of them consistently.

## Counterplay questions worth testing

These are **conditional investigation targets**, not card recommendations or guaranteed answers.

| Candidate pressure | Why investigate it | Evidence still needed |
| --- | --- | --- |
| Remove or disable the payoff before changing the opponent's Debt | Extra Debt may be harmful only after its conversion into strength or summons is interrupted. | Current removal/disable rules, legal targets, available cards in the opposing faction, and the correct timing window. |
| Interrupt terrain-dependent rebuilding | The Gunderworld's recurring summon is attached to a terrain and requires a qualifying hand card. | Whether terrain interaction is available, affordable and effective before its start-of-turn trigger. |
| Make repeated life payments matter | Cavalry's data retains a 600-life cost alongside its draw. | Live life totals, defensive options, trigger limits and whether the opposing deck can turn that cost into a realistic clock. |
| Preserve field pressure through resource disruption | Plot's declared operation list targets terrains, hands and baseplates. | Actual field survival, opponent blockers, combat restrictions, and the risk of committing cards before a reset. |
| Reduce the supply of qualifying summons | Gunderworld consumes eligible cards in hand; Margaret requires itself in specified zones. | Current hand/graveyard interaction, targeting details, faction restrictions and whether disruption costs more than rebuilding. |

Do not recommend adding Debt to the opponent as a generic counter. Record the exact intended consequence first: which payoff is absent, which threshold occurs, and what the opponent can do before or after it.

## What would justify a balance conclusion

We need the complete current lists for both faction decks, verified card versions, starting resources, event restrictions and comparable games with decision traces. Keep first-player advantage, draw quality, player choices and patch version separate. A short losing streak or a successful isolated counter is insufficient to estimate a matchup win rate.

The supplied repository's approximate server does not implement the Debt operation family adequately to validate these conclusions. The [runtime evidence](../../mechanics/resources/debt.md#why-this-remake-cannot-validate-the-mechanic) blocks treating its automated matches as live-event evidence.

No complete current collection for Tekno or Xavier is established here. Follow-up deck construction must use confirmed ownership and prioritize acquisition without Robux, as required by the [project prompt](../../PROJECT_PROMPT.md).

## Known conflicts and next work

High Treason's text specifies 13 Debt while its operation table specifies 8; Phlogiston Barrel's text describes a per-turn limit while its definition sets a total-trigger limit. Preserve both conflicts until current evidence resolves them. See the [verification queue](../../research/unresolved/debt-questions.md).

Next: collect current card screenshots or exports for the two actual faction decks, resolve the conflicts, then test the conditional counterplay questions with reproducible game states. Preserve the [original user observation](../../battle-journal/observations/2026-12-14-debt.md) while recording corrections separately.
