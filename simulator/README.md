# Simulator acceptance gates

Simulation is a later phase. The current repository contains a metadata importer and evidence-backed research, not a validated game engine.

Before implementing matchup evaluation, establish independently supported rules for deck construction, turns, resources, costs, targeting, timing, trigger order, combat, zones, tokens, randomness, Debt, and end conditions. Maintain replayable examples and distinguish assumed behavior from demonstrated behavior.

The reference remake explicitly approximates gameplay and skips unsupported effects. Reusing it without fixing and validating those gaps would produce misleading results, particularly for the Debt case. See [the case study](../strategy/balance-analysis/medieval-clash.md).

Statistical outputs must name the engine version, policies, card versions, unimplemented behavior, sample size, random seeds, and uncertainty. Simulated win rates describe those conditions; they are not automatically live-game win rates.
