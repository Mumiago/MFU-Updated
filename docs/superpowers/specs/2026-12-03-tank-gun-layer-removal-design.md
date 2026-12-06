# Tank refit: drop the gun layer (short design)

**Purpose.** This document records Adam's choice to drop every gun copy from the tank refit build.
**Applies to.** The tank refit build in MFU-Updated, run from the build log `.superpowers/sdd/2026-12-01-tank-conversion-discount/progress.md`.
**Relies on.** The main spec `2026-12-01-tank-conversion-discount-design.md`, the joint fee spec `2026-12-03-tank-refit-core-fees-spaa-design.md`, and the gun-layer extension spec `2026-12-03-tank-gun-layer-extension-design.md`, which this document drops.

## 1. Decision

1.1 Adam, 2026-12-03, verbatim: "lets just do plain tanks to support tanks to make it simpler".
1.2 Adam also said: "there has to be no "one discount per refit" rule if that would help".
1.3 With no gun copies, only the housing discount exists, so that rule has no effect.
1.4 The reason, measured by Adam on a plain Tiger: the designer lists every unlocked gun of every group.
1.5 It does so even for guns the design may not use.
1.6 A plain-tank copy beside its support-tank original therefore always shows twice.
1.7 Goal: each gun group shows once per hull, and each gun shows once per group.
1.8 Adam, verbatim: "you can leave the m3 lee edit". The premade M3 Lee stays a plain tank.

## 2. What goes and what stays

| Part | After this change |
|---|---|
| Gun copies, their groups, pictures and names (the tool's gun stages 8A to 8D) | Removed |
| Bars that keep plain tanks off the original guns | Removed; plain tanks use the original guns again |
| Housing clones (per-price casemate and open-top parts) and their discounts | Kept |
| Chassis and support-tank changes of Tasks 5 to 8 | Kept |
| The tick offset of decision D20 | Kept (it sits outside the package) |
| M3 Lee as a plain tank | Kept, with the normal small cannon (`tank_small_cannon`) |
| Joint fee layer: D1 with row J3 (riveted armour), D2, D5, D6, D7, the M3 Lee fold-in, the Bulgarian typo fix | Kept; still to be built |
| Joint fee layer: D3 option A, A-ext, rows J1, J2 and J4 (anti-air turret copies) | Dropped |
| Main spec decisions D15, D15b and D18 | Dropped; D8 ("gun swap prices stay") holds for every role again |
| Extension spec: A (six-gun copies), B (four-man turret copies), group titles | Dropped |
| Task 8E (howitzer copies) | Dropped |

## 3. Price effects

3.1 Prices below are in IC, worked out by the calculator on the installed data.

| Refit | With gun copies | Without |
|---|---|---|
| Tiger: heavy cannon to heavy cannon II | 22.9 | 69.3 |
| Tiger to casemate destroyer, gun kept | 13.7 | 13.7 |
| Tiger to casemate destroyer, gun changed | 21.9 | 22.9 |
| Panzer III (1940 hull): small cannon II to high-velocity cannon | 9.8 | 29.3 |
| Panzer III to casemate destroyer, gun kept | 5.8 | 5.8 |
| Panzer III to casemate destroyer, gun changed | 8.8 | 9.8 |

3.2 A new Tiger costs 58.6, so a gun swap on a plain tank will cost more than a new tank.
3.3 A refit to an open-top anti-air tank will keep its housing discount.
3.4 The refit to a turreted anti-air tank is open; chapter 7 holds the choice.

## 4. Steps

4.1 Claude shall copy the backup folder `hoi4-mod-backups/tank_conversion/apply` to `apply_guns_2026-12-03`.
4.2 Claude shall copy `dataset/after.json` beside it, so the gun-era numbers stay reproducible.
4.3 Claude shall undo the M3 Lee hand edit with its own script (`m3lee_plain.py undo`).
4.4 Claude shall run `tc_apply.py status` and shall go on only if all 57 files read "applied".
4.5 Claude shall run `tc_apply.py revert`, then `status`, and shall go on only if all 57 files read "untouched".
4.6 Claude shall run `tc_apply.py plan --no-guns` and shall go on only if all four of these hold:
- it plans 26 files;
- it shows no gun counts;
- its dataset line reads "equal";
- its drift list shows only known files (`canada.txt`, six sub-unit files, edits made before the first apply).
4.7 Claude shall run `tc_apply.py apply --no-guns`.
4.8 Claude shall run `tc_check.py` and shall stop on any failed row; all 23 rows should pass.
4.9 Claude shall copy the M3 Lee script to a new folder, `m3lee_plain_noguns_2026-12-03`.
4.10 In that copy, Claude shall point the save folder there and change the gun to `tank_small_cannon`.
4.11 Claude shall run the copy's `check`, then its `apply`.
4.12 Claude shall run `tc_check.py` again.
4.13 Exactly two rows should fail: "design keys" and "7 written files", both caused by the M3 Lee edit.
4.14 Any other failed row means stop.
4.15 Claude shall run a read-only scan of every hull's gun picker groups (hull list plus all turret grants).
4.16 The scan shall find no gun-copy name and no original gun barred on plain tanks.
4.17 Claude shall build a fresh calculator data file from the final tree.
4.18 Claude shall update these documents:
- the in-game checklist: drop the gun-copy items, add a check that each group and gun shows once;
- the main spec: a dated note that D15, D15b and D18 are dropped and D8 holds again;
- the extension spec: marked as dropped;
- the joint spec: trimmed, with every price and printing number rerun on the new data before its plan;
- Claude's memory notes.
4.19 Adam shall start a new game before he tests.

## 5. Facts checked before this design (2026-12-03)

5.1 Measured (tool status): 56 of 57 package files read "applied"; the US tank file differs.
5.2 Measured (file hash): the US tank file holds exactly the M3 Lee edit's recorded text.
5.3 Measured (text search): every mod file that names a gun copy is one of the 57 package files.
5.4 Measured (Task 9 review): an apply without guns writes 26 files and undoes byte for byte.
5.5 Worked out (read-only check, two lanes and 17 skeptics): the route has no blocker.
5.6 Worked out: the no-guns apply writes the same M3 Lee block as the gun apply, so only the gun name changes.
5.7 Measured: the drift report and dataset line only print; they never stop an apply, hence step 4.6.

## 6. Risks

6.1 The undo will refuse if any package file changes before it runs; Claude shall then stop and ask.
6.2 Assumed (nobody checked): a save made with the package will lose tank designs that use gun copies.
6.3 Adam shall therefore start a new game, as the checklist already requires.
6.4 Worked out: the super-heavy refit residual Adam accepted (joint spec, question 5) came from gun-copy swaps.
6.5 It may disappear on the new data; Claude shall ask Adam again only if one remains.
6.6 In no-gun mode, 7 of the checker's 23 rows have nothing to check; Claude shall report them as not applicable.

## 7. Open: turreted anti-air refits

7.1 Adam asked to keep cheap refits from plain tanks to turreted anti-air tanks, with no visible copies.
7.2 Adam also asked that casemate anti-air stay impossible.
7.3 Worked out: no casemate part accepts an anti-air gun today.
7.4 Adam's choice between three options is pending:
- 1: the three anti-air guns move to their own group, one version per hull price, full discount; open-top anti-air keeps working; worst loophole 3.15 IC per refit;
- 2: as 1, but anti-air guns no longer fit open-top parts;
- 3: no new parts; 3.5 IC off the three anti-air guns.
7.5 Options 1 and 2 need their own short design and plan, built after this removal.

## Appendix A. Definitions (alphabetical)

- **Gun copy**: a priced duplicate of a tank gun, used only by plain tanks to carry the refit discount.
- **Gun layer**: all gun copies, their groups and the edits that make plain tanks use them.
- **Housing clone**: a per-price copy of a casemate or open-top part that carries the support-tank refit discount.
- **Loophole**: a refit that costs less than the new-build price difference between the two tanks.
- **Package**: the 57 mod files the build tool (`tc_apply.py`) changed on 2026-12-03.
- **Plain tank**: a tank design with a normal turret and no support role.
- **Support tank**: a tank destroyer, assault gun, artillery or anti-air design.

## Appendix B. Acronyms

- **IC**: industrial capacity, the game's production cost unit.
