# Duelist Devil, the queue bots and later duelists

**Evidence level:** historical source-snapshot facts and a live-verification lead. This is not a verified current battle-unlock guide.

## The relevant chain in the saved source

The three source records form an explicit prerequisite chain: `BotDuelists1` → `BotDuelists2` → `BotDuelists3`. The first records interaction with the Duelist Devil. The second tracks a win against each of nine named queue bots. The third tracks a win against each of nine later duelists, including **Spicy316** and **Stars321**. [Pinned definitions](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/Quest/AllQuests.lua#L4751-L4835) · [Generated quest facts and full counter lists](source-quests.md#duelist-devil).

The queue-bot step uses nine separate counters, each with a required value of one. The saved client caps each individual contribution at its required amount when calculating a multi-counter objective. Under that display calculation, repeating one bot does not substitute for the other missing bot counters. This is a reading of the snapshot's client and data, not an independently verified server rule. [Counter calculation](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedFirst/Main%20Nieuw/Quest.lua#L366-L384).

The imported records retain the source quest names, exact counter identifiers, rewards, and prerequisite IDs. They provide a focused place to investigate an NPC who directs the player back to the battle queue.

## What this does and does not explain about refusals

**Working hypothesis:** progress through the Duelist Devil's queue-bot quest may be relevant when one of the later duelists refuses a battle. Both Spicy316 and Stars321 are explicitly named in the third quest. This is a better-supported research lead than guessing a leaderboard-rank requirement.

No leaderboard-rank prerequisite appears in these three quest records. That does not rule out an additional condition elsewhere. The records specify quest progression, not the exact condition controlling either NPC's challenge dialogue.

The remake's server dialogue handler cannot resolve this uncertainty. For ordinary duelists it generates a generic battle invitation, and its `CheckForQuestDataRequirement` endpoint always returns true. The actual refusal reported by Tekno is therefore not modeled by that handler. [Pinned generic handler and unconditional check](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ServerScriptService/Handlers/DialogHandlers.lua#L46-L59).

## Smallest useful live check

Record the player's current Duelist Devil quest stage and missing queue-bot counters, then capture the NPC's exact response. If progression changes the response, retain both before-and-after states. Do not record a confirmed unlock until the challenge becomes available under documented conditions.

Related NPC entries: [Spicy316](../NPCs/spicy316.md) · [Stars321](../NPCs/stars321.md). Related data: [the three source records](source-quests.md#duelist-devil).
