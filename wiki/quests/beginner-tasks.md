# Beginner Tasks and Travelling Student

**Evidence level:** source-snapshot facts checked December 14, 2026 against the unofficial November 11, 2026 playtesting remake. Current quantities, task requirements and claim behavior still need live verification.

## The reward source was found

`AllSpecialQuests.lua` explicitly places **one Travelling Student** in the completion reward for the six starter tasks. The same completion record lists ten Strife's Arsenal packs and the Fast Learner rank. These are the saved source's values, not a newly verified promise about today's rewards. [Pinned completion record](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/Quest/AllSpecialQuests.lua#L78-L88) · [Canonical imported facts](source-quests.md#completestarterquests).

This supports Tekno's reported correction that he obtained the card from Beginner Tasks. The earlier search of `AllQuests.lua` and the exploration checklist `AllTasks.lua` did not cover this separate special-quest table. Their lack of that reward was not evidence that the acquisition route did not exist.

## What the six task records actually measure

The [generated beginner-task section](source-quests.md#beginner-tasks) preserves each raw stat, threshold and reward. Two names are easy to misread: `CheckQuests` checks a completed-quest counter, while `BeatAnAI` has a threshold of **two** bot wins. The task key alone is therefore insufficient to infer its requirement. All six task records carry `StarterQuest = true`; the completion record checks `CompleteStarterQuests` against six. [Pinned task definitions](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/Quest/AllSpecialQuests.lua#L6-L88).

The saved client presents separate claim actions for the tasks and the completion reward, sends a `SpecialQuestAward` request, and updates the display after a successful response. It also explicitly binds the completion panel's Travelling Student image to the card library. These client references corroborate the association; they do not establish the official server's current award logic. [Claim flow](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedFirst/Main%20Nieuw/Quest.lua#L952-L1053) · [Card binding](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedFirst/Main%20Nieuw/Quest.lua#L1237).

## Card identity and spelling

The exact source key is **Travelling Student**, with two consecutive letters `l`. The catalogue resolves it to variant `card-ff4ebc87f9c13132`, under [Mzh3000](../cards/card-29c4413bb87d2c5f.md). Preserve that specific variant identity when recording a reward; do not replace it with an assumed independent fighter or silently add a copy of the parent to a player's inventory. [Pinned variant](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary/StrifeArsenal.lua#L5399-L5406).

## Remaining current checks

- Capture the live completion panel and its displayed rewards, with a date.
- Record whether the completion counter advances when a task is satisfied or when its reward is claimed.
- Confirm the live card identity and any restrictions on replaying or claiming these tasks.

No ownership quantities were inferred from this source. See [collection policy](../../collections/README.md) and [acquisition data](../../database/acquisition/README.md).
