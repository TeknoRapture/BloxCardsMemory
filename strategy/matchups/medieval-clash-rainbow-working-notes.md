# Rainbow versus Debt: conditional investigation notes

**Status: hypotheses based on a preserved user export and dated community documentation. No live matchup, deck legality or win-rate claim is established.**

The [supplied rainbow list](../../decks/event/README.md) has 40 cards across 15 names. Twelve names have [revision-pinned text evidence](../../research/findings/current-evidence-2026-12-14.md); the three remaining names account for eight slots. The full opposing red list is still unknown. This is enough to identify specific questions and candidate interactions, but not to declare the event balanced, imbalanced, solved or unwinnable.

## 1. Recheck the Red model before choosing a counter

The old Debt investigation uses the November source explicitly. Later documentation changes several strategically important premises:

- [Abbey Tyrant](../../wiki/evidence/evidence-wiki-abbey-tyrant-r129487.md) is described as accumulating Power at cast/attack triggers. The snapshot instead assigns a value based on current Debt. If the newer wording is accurate, repaying Debt after a trigger need not undo earlier gains; this is a question to test, not a confirmed ruling.
- [The Phlogiston Plot](../../wiki/evidence/evidence-wiki-the-phlogiston-plot-r129411.md) is described as an initial enemy-damage sweep plus a prepared sweep on a later Debt event. Counterplay premised on the snapshot's hand/baseplate wipe is unsupported for that description. The two amounts must not be combined into a guaranteed immediate 600-damage event.
- [Royal Torturer](../../wiki/evidence/evidence-wiki-royal-torturer-r129447.md) has a newer 4-Debt claim, while [High Treason](../../wiki/evidence/evidence-wiki-high-treason-r129480.md) has a 13-Debt claim that still needs execution confirmation. These change threshold arithmetic.
- [Margaret's newer description](../../wiki/evidence/evidence-wiki-margaret-castor-the-forgotten-r129207.md) leaves the origin zone unrestricted. Until identity and execution are verified, moving that threat to a particular zone cannot be assumed to disable its payoff.

The consistent working principle is narrower than a balance judgment: Debt can enable payoffs, so adding Debt to an opponent is not automatically beneficial counterplay. Its value depends on timing, the opponent's payoffs, their ability to use them and the actual version of the rules.

## 2. Investigate color access before drawing curve conclusions

[Herald of Court Susminstre](../../wiki/evidence/evidence-wiki-herald-of-court-susminstre-r129211.md) is documented with a Green/Blue/Yellow choice on cast or baseplate entry. [Pathetic Oddsmaker](../../wiki/evidence/evidence-wiki-pathetic-oddsmaker-r125633.md) supplies Crystal options in those colors. They are candidates for helping a deck whose documented cards often require multiple colors.

The next useful check is the exact generation and placement behavior of these pieces under the event restrictions. A reliable turn-by-turn resource curve cannot yet be computed: two cards use unexplained `W` notation in their wiki costs, the three missing names have no usable costs, and the live timing contract remains unverified. Keep raw costs visible instead of guessing missing resource amounts.

## 3. Test an own-turn removal and copying sequence

[Defiled Dogsbody](../../wiki/evidence/evidence-wiki-defiled-dogsbody-r129370.md) describes a once-during-own-turn payoff when an enemy fighter dies: a 100/100 copy followed by a split operation. [Studbomb](../../wiki/evidence/evidence-wiki-studbomb-r129387.md) has a same-color target condition, and [Glaecium](../../wiki/evidence/evidence-wiki-glaecium-r128287.md) supplies conditional damage while also increasing Power.

**Hypothesis:** if the documented effects and targeting are current, own-turn removal may gain more than a simple trade when Dogsbody is already active. Against a mono-red board, matching-color targets may be readily available, but availability is not proof that both selections are legal or distinct.

Verify which fighter is copied, when the copy enters, what "smaller" means, which fighter may be divided, and whether trigger/target legality is recalculated during resolution. Glaecium's condition is explicitly control of a **non-Green** fighter; changing Glaecium's own color does not justify rewriting that condition. Its Power increase can also benefit the selected enemy if that target survives.

Small copied bodies may be vulnerable to the newer Plot damage description. A successful copying sequence therefore needs to be evaluated against the opponent's prepared effects, not counted as permanent board advantage.

## 4. Treat Witch Inquisitor's reduction as symmetric

[Witch Inquisitor](../../wiki/evidence/evidence-wiki-witch-inquisitor-r129338.md) describes a 300-Power reduction to **all** fighters. The effect can reduce the rainbow side's attacking Power as well. Several documented allies begin at 300 Power, so sequencing it after versus before using those fighters may matter.

This is a conditional timing question, not a prescribed turn. Confirm the meaning of each fighter's "next endstep", Haste, attack availability and interaction with stat reset or replacement before relying on the reduction as a counter. [Imperial Usurer](../../wiki/evidence/evidence-wiki-imperial-usurer-r129224.md) has an endstep stat reset, but its interaction with temporary reductions is not established by the two card descriptions alone.

## 5. Separate value generation from reliable answers

[Civilised Brute](../../wiki/evidence/evidence-wiki-civilised-brute-r129196.md) documents a start-of-turn search excluding Blue cards. [Frinigus](../../wiki/evidence/evidence-wiki-frinigus-r125605.md) produces a random Green or Yellow action. [Akitopharan Mortomigrant](../../wiki/evidence/evidence-wiki-akitopharan-mortomigrant-r129328.md) documents choice options and corresponding tokens. These suggest different forms of access to cards, but random output and incomplete choice semantics do not establish a repeatable answer to a particular threat.

[Shimmering Stems Sanctify Schisms](../../wiki/evidence/evidence-wiki-shimmering-stems-sanctify-schisms-r129194.md) suggests a conversion of existing fighters through attachment and splitting. Preserve exact intermediate states before evaluating the resulting stats or attack count; neither an attachment formula nor a duplication exploit is demonstrated here.

[Robert Haxbury](../../wiki/evidence/evidence-wiki-robert-haxbury-r129332.md) gives the opponent a separate Henry token. That token's full effect and timing need their own analysis. A 0-Power body is not sufficient evidence that the gift is harmless, and the page's Blue classification alongside a Yellow cost must remain visible.

## Evidence required for a useful matchup verdict

1. Current red deck export and the event's actual rules for modifying decks or generating outside cards.
2. Current screens for Aenigma Scholar, Pumpkindread Knight and Urbis, the Holy Isles; resolve the literal cost issues on the other cards.
3. One clearly recorded Abbey cast/attack/repayment sequence and one prepared Plot sequence, with patch/date and intervening effects.
4. Controlled Dogsbody and Witch sequences showing targets, zones, stats and trigger order.
5. Repeated games with draw order, turn order, meaningful decisions and outcomes. Isolated wins or losses cannot supply matchup percentages.

Record results in the [battle journal](../../battle-journal/README.md), link them to the [Debt verification questions](../../research/unresolved/debt-questions.md), and revise the hypotheses when stronger evidence conflicts with them. No card purchase or deck substitution is recommended by these notes.
