# Tank Refit Core-Part Fees and Turreted SPAA: Design

**Purpose.** This design sets a refit fee on every core tank part and on every variant housing. It also makes turreted SPAA refits as cheap as open-top ones.
**Applies to.** The engineer who plans and builds this change, in the MFU-Updated mod only. Hearts of Oak 2 - Updated stays untouched.
**Relies on.** The conversion design ([2026-12-01-tank-conversion-discount-design.md](2026-12-01-tank-conversion-discount-design.md)) and the approved fee design ([2026-12-02-tank-special-module-fees-design.md](2026-12-02-tank-special-module-fees-design.md)).
It also relies on the research of 2026-12-03 (`result_wf_f546e981-2e1.json`) and the joint-model workflow wf_9e4968a0-202.
That workflow built one model, ran four search lanes and two skeptics.

**Status.** Draft for Adam's approval. Nothing in it is built. Only the M3 Lee edit (chapter 5.9) is live.

Fact labels: **measured** means a script or a file showed it. **Worked out** means code reading or the calculator, with no game run. **Assumed** means nobody checked.
No number in this document comes from the game.
Every price is worked out with the calculator at country bonus 0, unless the row says otherwise.

## 1. What Adam wants and why

1.1 Adam chose a 100 IC removal fee on each of the 32 core parts (D1, "flat100").
1.1.1 Core parts are the engines, suspensions, armour types, sloping parts and plain turrets (chapter 3).
1.1.2 The aim: a refit that changes a tank's core shall cost more than a new tank.
1.2 Adam chose the "variant fee" (D2). Casemate and open-top housings also pay 100 IC to leave.
1.2.1 Reason: a tank could go to a casemate variant, then to a tank with another turret. That skipped the turret fee.
1.3 Adam chose "A" (D3) and wrote "also do the turreted spaa fix option A".
1.3.1 A turreted SPAA refit shall then cost the same as an open-top SPAA refit.
1.4 D4. Adam: "everything already applies to variants as well".
1.4.1 The files confirm it (worked out): `x_tank_chassis.txt` gives every role template `archetype = <size>_tank_chassis`.
1.4.2 So country ideas keyed on light, medium or heavy chassis cut variants too. The model gives both designs the same bonus.
1.5 D5. Adam asked whether the Soviets can print with "tankograd company -27,5%, soviet spirit -10% and astrov -5%".
1.5.1 On the never-granted Soviet spirit (SOV_tankograd), Adam answered: "no it shouldnt its just some unsused legacy code".
1.5.2 So the spirit stays ungranted ("leave"), and this design drops the -47.5% case (measured, SDD ledger).
1.6 D6 "yes". Each of the 32 core parts gets a short "do not refit" line in its description.
1.7 D7 "leave". A gun swap into another gun family stays undiscounted.
1.7.1 Adam: "that always requires new turret and new turret should always be very expensive to refit".
1.7.2 His premise is not always true: the improved three-man turret takes small and medium guns.
1.7.3 Such swaps stay at about 89% of a new tank, which fits his intent (worked out, SDD ledger).
1.8 The M3 Lee. Adam: "make the M3 lee a regular tank with hull mounted gun".
1.8.1 Then: "replace machine-gun turret with something more fitting", and later "keep three man".
1.8.2 Claude applied it by hand on top of the package. Chapter 5.9 moves it into the conversion tool.
1.9 Adam's standing rules for every refit layer:
- 1.9.1 "forced removals pay" (fee spec F4).
- 1.9.2 An SPAA going back to a tank with the same turret pays no turret fee. Any other turret pays.
- 1.9.3 New-build prices and resources never change.
- 1.9.4 Every premade design and every AI tank template stays valid.

1.10 Decisions:

| # | Decision | Source |
|---|---|---|
| D1 | Each of the 32 core parts gets removal fee 100 IC. | Adam: "flat100" |
| D2 | Every housing part, clones included, gets removal fee 100 IC. | Adam: "variant fee" |
| D3 | Build turreted SPAA option A, with A-ext (J1). | Adam: "A"; ledger ruling on A-ext |
| D4 | Country cost ideas apply to plain tanks and variants alike. | Adam; files confirm |
| D5 | The SOV_tankograd spirit stays ungranted. | Adam: "no it shouldnt its just some unsused legacy code" |
| D6 | Each core part gets a "do not refit" line. | Adam: "yes" |
| D7 | Cross-family gun swaps stay undiscounted. | Adam: "leave" |
| J1 | A-ext covers casemates and open-tops (74 entries). A switch drops it. | my call (4.3) |
| J2 | The anti-air copies also carry removal fee 100. | my call (4.2.5) |
| J3 | Riveted armour's 1.5 becomes 100, replaced in place. | my call (3.5); D1 is later than fee spec 3.8 |
| J4 | Each anti-air copy's entry names its original exactly, not its category. | my call (4.2.4) |
| J5 | The fee layer and D1 to D3 ship as one joint layer. | my call (5.2) |
| J6 | Housing parts get no warning line. | my call (3.9.6) |
| J7 | The M3 Lee fold-in keeps the live file's bytes. | my call (5.9) |

## 2. Goals, non-goals and anti-goals

2.1 Goals:
- 2.1.1 A refit that changes a core part shall cost at least a new tank, on every premade design.
- 2.1.2 A refit out of a variant into another housing or turret shall cost at least a new tank.
- 2.1.3 A turreted SPAA refit shall cost the same as an open-top SPAA refit, on every chassis.
- 2.1.4 An SPAA going back to its own turret shall pay no turret fee.
- 2.1.5 No refit route shall print at country bonus 0.
- 2.1.6 With Adam's three Soviet discounts on both designs, no Soviet refit shall print.
2.2 Non-goals:
- 2.2.1 Cross-family gun swaps (D7).
- 2.2.2 Flame tanks that keep a normal turret. They still get no discount (conversion spec 2.2.2).
- 2.2.3 The company gap (6.10.5). It belongs with option D, the design-company question.
- 2.2.4 Old saves. A new game is assumed.
2.3 Anti-goals (a failure even if the fees work):
- 2.3.1 Any change to a new tank's build price or resources.
- 2.3.2 Any premade design or AI template that becomes invalid.
- 2.3.3 Any country left unable to design a tank or an SPAA.
- 2.3.4 Any new printing route.

## 3. Core-part fees, the variant fee and warning lines

3.1 A removal fee (`dismantle_cost_ic`) is charged when a slot's part changes and no entry matches (fee spec 9.1).
3.1.1 It is never scaled by cost percent and never absorbed (worked out, fee spec 9.7).
3.1.2 Every core slot is required, so every core change pays it (worked out, research).
3.2 The 32 core parts (measured, dataset; model lane):

| Group | Parts (keys) | Count |
|---|---|---|
| Engines | tank_gasoline_engine, tank_diesel_engine, tank_petrol_electric_engine, tank_gas_turbine_engine, oak_vickers_aec_diesel | 5 |
| Suspensions | tank_bogie_suspension, tank_christie_suspension, tank_interleaved_suspension, tank_torsion_bar_suspension | 4 |
| Armour types | tank_riveted_armor, tank_cast_armor, tank_welded_armor | 3 |
| Sloping | unsloped_armor, rounded_armor, sloped_armor, advanced_sloped_armor | 4 |
| Plain turrets | light one-, two-, three-man and oscillating; medium one-, two-, three-man and oscillating; medium improved three-man; medium advanced three-man; Vickers Valentine; heavy two-, three-, four-man and oscillating; heavy advanced three-man | 16 |

3.3 Each core part shall carry `dismantle_cost_ic = 100`.
3.4 No entry shall name a core part or a core category, with two exceptions from chapter 4.
- 3.4.1 Each anti-air copy's own entry from its original.
- 3.4.2 The 0-priced rule-(e) entries on the 16 plain turrets.
3.5 Riveted armour's 1.5 (conversion D6) shall become 100, replaced in place (J3). Its -4% stays.
3.5.1 This supersedes fee spec 3.8's "Riveted armour keeps 1.5".
3.6 Compact Design stays a listed part of the fee layer: removal 2.0, add 8.0.
3.7 Two turret changes stay discounted on purpose:
- 3.7.1 A plain turret to its own housing clone (the package discount).
- 3.7.2 A plain turret to its own anti-air copy (chapter 4).
3.8 The variant fee (D2). All 76 housing parts shall carry `dismantle_cost_ic = 100` (measured count).
3.8.1 They are 17 originals, the archer mount included, plus 59 clones.
3.8.2 No entry absorbs a housing removal (measured, joint.json).
3.8.3 So a refit out of a variant into another housing or a turret pays 100.
3.8.4 A refit that keeps the housing pays no fee. Example: open-top SPAA to open-top tank destroyer.
3.8.5 The two-step bypass closes (worked out). Pz III H through a StuG to the one-man turret costs 142.43 IC.
3.8.6 The direct turret swap costs 128.87 IC, so the detour no longer pays.
3.9 Warning lines (D6):
- 3.9.1 Each core part's description shall end with a short warning, as fee spec 8.5 does.
- 3.9.2 Proposed for engines, suspensions, armour and sloping: `§RDo not refit this part.§!` and `In a refit, replacing it costs 100 IC.`
- 3.9.3 Proposed for turrets: `§RDo not refit this turret.§!` and `In a refit, another turret costs 100 IC more.`
- 3.9.4 29 of the 32 parts have a description key. The 3 oscillating turrets have none (measured grep, model lane).
- 3.9.5 Each oscillating turret shall get a new description key for its warning.
- 3.9.6 Housing parts get no warning (J6). D6 names the core parts only, and same-housing refits stay normal.
- 3.9.7 Adam may extend the warning to housings. The cost is 76 more text lines.

## 4. Turreted SPAA: option A with A-ext

4.1 The problem. A turreted SPAA keeps its turret, so no housing discount fires today.
4.1.1 It pays the full chassis fee. Pz III H: 28.36 IC turreted against 8.47 IC open-top (worked out, package).
4.2 Option A: one anti-air-only copy of each plain turret per chassis price band.
- 4.2.1 151 copies named `<turret>_aa_p<band>`, in 35 band categories `tank_aa_turret_p<band>_type` (measured, model).
- 4.2.2 Each copy equals its original in stats, price, resources, grants and unlocks.
- 4.2.3 Each copy forbids the other roles and plain armor by exact match. So only SPAA designs offer it.
- 4.2.4 Each copy's only entry is `module = <original>` at -d, the d of that band's housing clones (J4).
- 4.2.5 Each copy carries removal fee 100 (J2). Without it, copy to another turret would skip D1.
- 4.2.6 The 16 originals gain `anti_air` in their one forbid block. SPAA designs then offer the copy only.
- 4.2.7 Rule (e): each original gets `module = <its own copy>` at 0, 151 entries in all.
- 4.2.8 So an SPAA going back to the same turret pays no turret fee. Any other turret pays the copy's 100.
- 4.2.9 73 chassis blocks get their band category in the turret slot list. Role copies follow (measured: no inherit block among them).
4.3 The reading of "A" (J1, ledger ruling): option A with A-ext, as the question recommended.
- 4.3.1 A-ext: each housing part with the negative turret entry also accepts its band's anti-air category at the same price.
- 4.3.2 That adds 74 entries: 36 on casemates and 38 on open-tops (measured, model).
- 4.3.3 Why: without A-ext, turreted SPAA to tank destroyer costs 116.90 to 169.32 IC. With it, 35% to 41% of new.
- 4.3.4 The research prose and the task text said "open-top". The research code and its count of 74 cover casemates too.
- 4.3.5 To drop A-ext, the generator shall carry a switch, like the model's `joint_ds.py --aext off` (0 entries).
- 4.3.6 To keep only the open-top half, use `--aext opentop` (38 entries). Table 6.2 prices all three readings.
4.4 Why an exact entry (J4). The research found category entries print +1.90 IC on light 1934 (its F8).
4.4.1 Several turrets share one category, so a category entry also discounts swaps between different turrets.
4.5 The oscillating turrets. Their 36 copies can unlock only through a special project (measured).
- 4.5.1 The site is `sp_land_oscilating_turret` in `common/special_projects/projects/land_projects.txt`, lines 156-158.
- 4.5.2 That file is outside the tool's allowed paths (conversion spec 13.2.12).
- 4.5.3 Adam lifted that ban for the smoothbore copies only. Extending it is open for Adam (7.3.1).
- 4.5.4 Without those tokens, nobody can put an oscillating turret on an SPAA, because the original is barred.
4.6 Text and icons. Each copy takes its original's name, description and sprite texture.
4.6.1 The 35 categories get titles and sprites. The 3 oscillating originals have no name key (7.2.3).

## 5. How it layers with the package and the fee layer

5.1 Layers, bottom first:
- 5.1.1 The hull research layer.
- 5.1.2 The conversion package, applied on 2026-12-03 (57 files, measured manifest), with the M3 Lee folded in.
- 5.1.3 This joint layer.
- 5.1.4 Later layers, if approved: the gun-layer extension and the howitzer copies (conversion Task 8E).
5.2 The joint layer holds the approved fee layer plus D1, D2 and D3 (J5).
5.2.1 Reason: they edit the same parts, chassis lists, unlock blocks and text file.
5.2.2 Reason: the printing searches ran on the combination, not on each part alone.
5.3 It keeps fee spec F10 and 4.1: a separate layer after the package.
5.3.1 It shall have its own snapshot, manifest, backups, apply, revert and live gate.
5.4 Its snapshot shall go to its own folder, with the switch for the housing guard (fee spec 12.2.1).
5.4.1 Reason: this layer adds entries and fees to housing parts, which the package snapshot refuses.
5.5 Its apply shall refuse any file that changed since its snapshot, like the package's hash guard.
5.6 Revert order: the joint layer first, then the package, then the hull research layer.
5.7 Fee spec text this design amends:
- 5.7.1 3.8: riveted armour's fee becomes 100, not 1.5.
- 5.7.2 7.8: the fills are 380 slots, not 382. The live M3 Lee leaves only slot 3 empty (measured, model).
- 5.7.3 12.3: the revert order is 5.6.
- 5.7.4 13.2.7: core parts and housing parts change as chapter 3 says.
- 5.7.5 13.2.11: the printing search runs on the joint data, with the anti-air-copy class (AACLONE).
5.8 Conversion spec text this design amends:
- 5.8.1 2.2.2: a turreted SPAA now gets a discount, through its anti-air copy.
- 5.8.2 6.4 and D6: riveted armour's 1.5 becomes 100.
- 5.8.3 12.5: the M3 Lee becomes a plain tank, not a casemate variant.
5.9 The M3 Lee fold-in.
- 5.9.1 Today the package's design patch (`tc_techs.patch_designs`) makes the M3 Lee a casemate tank destroyer (measured, code).
- 5.9.2 It also drops two secondary turrets (`M3_DROPPED`).
- 5.9.3 Adam's layout sits on top, applied by hand with `m3lee_plain.py` (backup folder `m3lee_plain_2026-12-03`).
- 5.9.4 Live layout (measured, NSB_USA_armor.txt:688-705): plain `medium_tank_chassis_1940`, three-man turret, Small Cannon copy (`tank_small_cannon_p115`).
- 5.9.5 Its special slot 1 holds the Hull Mounted Support Gun. Special slot 2 holds Additional Machineguns.
- 5.9.6 The live file hashes to `a12490af…`, the edit record's after-hash (measured, sha256).
- 5.9.7 The package checker (`tc_check.py`) shows 21 of 23 until the fold-in (measured, 12:48 run on the first edit version).
- 5.9.8 The two failing rows: "design keys" (the old tank-destroyer key is gone) and "7 written files" (hash moved).
- 5.9.9 Assumed: the 13:08 version fails the same two rows. Nobody re-ran the checker on it.
- 5.9.10 The build's first task shall change `patch_designs` to write Adam's layout.
- 5.9.11 The live file's bytes shall not change (J7). The tool's output shall equal the live file.
- 5.9.12 The package manifest shall then record the new after-hash through a logged tool step.
- 5.9.13 After the fold-in, the package checker shall show 23 of 23.
- 5.9.14 Until then the revert order stays: `m3lee_plain.py undo`, then `tc_apply.py revert` (ledger ruling).
- 5.9.15 The model data (joint.json) still holds the older MG-turret layout. Table 6.7 prices the live layout.
5.10 The gun-layer extension is a separate design in progress (workflow wf_5023204a-ad0).
- 5.10.1 It adds per-hull copies of the four-man turret. Each such copy is a plain turret.
- 5.10.2 So each needs the D1 fee, its own anti-air copy and a rule-(e) entry.
- 5.10.3 Whichever design is built second shall add them.
5.11 What the joint layer adds (worked out from the model unless marked):

| Item | Count |
|---|---|
| New parts | 152: 151 anti-air copies and the None stand-in |
| New categories | 35 anti-air bands |
| New entries | 729: fee layer 353, copy entries 151, rule (e) 151, A-ext 74 (38 open-top only, 0 off) |
| Removal fee lines | listed parts 17, core parts 32, housing parts 76, anti-air copies 151 |
| Values replaced, not added | 2: compact design 1.5 to 2.0, riveted armour 1.5 to 100 |
| Forbid edits | 16 originals gain anti_air |
| Chassis edits | 311 special slots to required (measured grep); anti-air category in 73 blocks |
| Unlock tokens | the None stand-in in 184 techs; copies 1,561 in 16 tech files; 36 in the special project |
| Design fills | 357 None lines in 182 premade designs; AI: 44 None lines, 21 radio moves, 1 size fix |
| New text keys | 266: copy names 115 and descriptions 115, category titles 35, None 1 |
| Warning lines | 17 listed parts, 29 core parts, plus 3 new oscillating description keys |
| Sprites | 187: copies 151, categories 35, None 1 |

## 6. Expected prices (worked out, calculator)

6.1 Plain tank to SPAA with AA gun 2, IC (share of the new SPAA):

| Donor (hull) | Open-top, package = joint | Turreted, package (same turret) | Turreted, joint (own copy) | Turreted, joint (another turret's copy) |
|---|---|---|---|---|
| Panzer II Ausf.a (light 1936) | 5.80 (37.9%) | 13.40 (90.5%) | 5.80 (39.2%) | 115.90 to 118.40 |
| Panzer III Ausf.H (medium 1940) | 8.47 (29.3%) | 28.36 (88.8%) | 8.47 (26.5%) | 131.42 to 134.99 |
| T-34 (medium 1941) | 8.49 (30.3%) | 28.92 (99.8%) | 8.49 (29.3%) | 131.77 to 135.09 |
| KV-1 (heavy 1940) | 14.78 (36.5%) | 56.18 (127.8%) | 14.78 (33.6%) | 161.68 to 165.18 |
| Panzer VI Tiger (heavy 1942) | 16.28 (31.9%) | 62.69 (115.0%) | 16.28 (29.9%) | 168.30 to 171.87 |

- 6.1.1 The shares differ only because a new open-top SPAA and a new turreted SPAA have different prices.
- 6.1.2 Open-top and turreted cost the same to 0.000 IC on all 12 research donors (model lane).
- 6.1.3 The others: M3 Stuart 5.80, Panzer 38(t) 6.00, Crusader 10.97, M4 9.51, Panther 9.12, Panzer IV 9.18, E-100 32.81.
- 6.1.4 Crusader (+3.0) and E-100 (+9.9) rise on both routes. The anti-air role bans their secondary turret (F4).
- 6.1.5 AA gun 1 is about 0.5 IC cheaper and AA gun 3 about 0.5 IC dearer, on both routes.
6.2 Turreted SPAA to tank destroyer (HV cannon 2), IC, by A-ext reading:

| Donor | Package | A-ext all (casemate / open-top TD) | Open-top only (casemate / open-top TD) | Off (either TD) |
|---|---|---|---|---|
| Panzer II Ausf.a | 7.30 | 7.30 / 7.30 | 116.90 / 7.30 | 116.90 |
| Panzer III Ausf.H | 11.02 | 11.02 / 11.02 | 133.46 / 11.02 | 133.46 |
| T-34 | 10.87 | 10.87 / 10.87 | 133.67 / 10.87 | 133.67 |
| KV-1 | 17.28 | 17.28 / 17.28 | 162.68 / 17.28 | 162.68 |
| Panzer VI Tiger | 18.83 | 18.83 / 18.83 | 169.32 / 18.83 | 169.32 |

- 6.2.1 With A-ext, these equal the plain tank to tank destroyer price: 35% to 41% of new.
6.3 Other refits on the joint data, IC (package price in brackets where it differs):

| Donor | Turreted SPAA back to the same tank | Open-top SPAA to the plain tank | Open-top SPAA to turreted SPAA | Turreted SPAA to open-top SPAA, A-ext all (off) | Open-top SPAA to open-top TD |
|---|---|---|---|---|---|
| Panzer II Ausf.a | 10.90 (82.0%) | 112.40 (12.40) | 111.40 | 2.30 (111.90) | 14.90 (83.7%) |
| Panzer III Ausf.H | 28.36 (88.8%) | 133.97 (33.97) | 131.42 | 5.92 (128.36) | 30.91 (98.4%) |
| T-34 | 30.82 (99.8%) | 134.14 (34.14) | 129.87 | 6.12 (128.92) | 31.29 (102.9%) |
| KV-1 | 58.18 (126.6%) | 165.68 (65.68) | 161.18 | 12.28 (157.68) | 58.68 (136.6%) |
| Panzer VI Tiger | 66.77 (113.9%) | 174.42 (74.42) | 167.79 | 13.73 (164.22) | 65.24 (121.9%) |

- 6.3.1 The return to the same tank costs the same as on the package. Rule (e) waives only the turret fee.
- 6.3.2 The chassis fee (2.2 × chassis price) is still paid in full on that return.
6.4 Resources. A refit line needs the new SPAA's full resources (conversion D16, factor 1).
6.4.1 Option A changes no resources (worked out, SPAA lane). No part carries refit resources (0 of 550, measured).
6.5 Core changes, Panzer III Ausf.H, same hull, IC:

| Refit | Package | Joint |
|---|---|---|
| Gasoline to diesel engine | 28.866 | 128.866 |
| Three-man to one-man turret | 28.87 | 128.87 |
| Same turret change, two steps through a StuG | not priced | 11.02 + 131.42 = 142.43 |
| Add Compact Design | -1.27 | +6.50 |
| Remove Compact Design | +4.17 | +4.67 |

6.6 How much of a new tank a core change costs (share of the target's new price):

| Set | Refits | Below 100% | Cheapest |
|---|---|---|---|
| Premade designs, one core part changed | 90,394 | 0 | 149.85% (E-100, welded to cast plus a gun-copy swap) |
| Same set, conversion-speed bonus 0.5 | 90,394 | 0 | 123.97% |
| Custom fully loaded designs (levels 20/20, dearest parts) | 307,534 | 104 | 97.65% (super heavy 1944, cast to welded plus a gun swap) |
| Turret family change, any route length | 293 hull-role combos | 0 | bound 108.42%, found 108.48% |
| Core change, one step, super heavy 1944 and 1944_b | not counted | 149 legal pairs per chassis | 97.652% |
| Core change, one step, super heavy 1942 and 1942_b | not counted | 13 legal pairs per chassis | 99.100% |
| Core change, two or three steps | 279,857 end states | 0 | 130.40% and 163.77% |

- 6.6.1 The research loop with FLAT100 reproduces 0 of 91,072 below 100% (printing lane).
- 6.6.2 The counts differ because the joint data holds the real gun copies, the M3 Lee edit and the None fills.
- 6.6.3 The super heavy cases need six big support-gun secondaries and a same-family gun swap in the same step (7.1.1).
6.7 The M3 Lee, live layout, IC (share of the target's new price):

| Refit | Package | Joint |
|---|---|---|
| New build | 30.588 | 30.588 |
| To casemate tank destroyer, HV cannon (new 24.432) | 8.448 (34.6%) | 15.448 (63.2%) |
| To turreted SPAA, AA cannon (new 26.352) | 26.208 (99.5%), same turret | 14.488 (55.0%), own copy |
| That SPAA back to the M3 Lee | 34.366 (112.4%) | 49.332 (161.3%) |

- 6.7.1 Source: my run of the model calculator with special slot 2 set to Additional Machineguns (`q38/joint/write/w01_lee_live.py`).
- 6.7.2 The joint price includes 7.0 IC: the Hull Mounted Support Gun's removal fee, a forced removal.
- 6.7.3 The package bans secondary turrets on variants (conversion D5). Additional Machineguns stays legal there.
- 6.7.4 The return pays the support gun's add fee, 14.0 × (1 + 0.135).
- 6.7.5 The lanes priced the older MG-turret layout: 18.448 IC (75.5%) to the tank destroyer. Those numbers are out of date.
6.8 Printing at country bonus 0 (worked out):

| Search | Result |
|---|---|
| Six search classes, every role pair, 36 chassis signatures | 0 of 6,415 pairs print (package data: 0 of 6,312) |
| Best exact margin | -1.365 IC (light 1934) |
| The search's own upper bound | -0.971 IC (light 1934, SPAA copy to open-top SPAA) |
| Independent hill climb (skeptic) | 6,472 climbs, 5,196,411 evaluations, 0 positive, best -1.365 IC |
| Worst margin on the package data | -0.703 IC; every chassis is equal or lower on the joint data |
| 13 conversion samples | 12 unchanged; Crusader to casemate 35.880% to 46.262% (+3.000 IC, fee spec expects it) |
| New-build IC of all 252 premade designs | largest change 0.000000000000; resources changed on 0 |

- 6.8.1 The bound holds because K + B never falls below 0: its smallest value is +2.000 IC (worked out).
- 6.8.2 The bound holds only at bonus 0. At -42.5% the search value is not an upper bound.
6.9 Refit routes of several steps (worked out, 263 donors, 22,070,138 priced steps):

| Route length | Printing routes | Best margin |
|---|---|---|
| 1 step | 0 | -1.440 IC |
| 2 steps | 0 | -4.320 IC |
| 3 steps | 0 | -7.680 IC |
| 1 to 3 steps with core-part changes (82 donors, 195,095,113 steps) | 0 | not reported |

- 6.9.1 A route's margin is the sum of its steps' margins. So no single step printing rules out any route (worked out).
- 6.9.2 Stepping stones never beat the direct route for a turret change (0 of 263 and 0 of 82 donors).
- 6.9.3 Each of the 151 copies returns to its own turret at 0.0 IC. 190 premade round trips confirm it.
6.10 The Soviet answer (D5). Adam's three discounts sum to -42.5% (measured, files):
- 6.10.1 The Tankograd design company (Chelyabinsk Tractor Plant): -27.5% on armour (SOV_organization.txt:824).
- 6.10.2 The armament-plan spirit: -10%, instant (soviet.txt:1443).
- 6.10.3 The Astrov design bureau: -5%, not instant (soviet.txt:2976).
- 6.10.4 Answer: with all three on both designs, no Soviet hull prints. The best is light 1934 at -0.08 IC (worked out).
- 6.10.5 That answer rests on search plus exact climbing, not on a proven bound.
- 6.10.6 The company gap is different. The old tank comes from Tankograd, the new design from a weaker company.
- 6.10.7 At Kharkov's or Kirov's worst (+10%), the cost-percent gap is 0.375.
- 6.10.8 The gap prints on some hulls. How many depends on the surcharge reading (Appendix A).

| Soviet hull | Uniform -42.5%, calc reading | Gap 0.375, calc reading | Gap 0.375, plain reading |
|---|---|---|---|
| Light 1934 | -0.08 | +7.66 | +3.18 |
| Light 1936 | -0.25 | +7.47 | +2.89 |
| Light 1939 | -0.56 | +7.65 | +2.10 |
| Light 1942 | -1.14 | +7.11 | +1.01 |
| Medium 1936 | -0.90 | +7.37 | +2.22 |
| Medium 1939 | -1.44 | +7.34 | +0.93 |
| Medium 1941 | -2.01 | +6.79 | -0.12 |
| Medium 1943_b | -2.00 | +7.48 | -0.29 |
| Medium 1945_c | -2.82 | +7.28 | no print |
| Heavy 1934 | -3.27 | +7.21 | no print |
| Heavy 1940 | -4.61 | +5.87 | no print |
| Heavy 1943 | -5.33 | +5.74 | no print |
| Heavy 1945_b | -5.83 | +5.27 | no print |
| Super heavy 1941 | -7.44 | +3.70 | -9.76 |
| Amphibious 1 | -2.22 | +4.00 | no print |
| Hulls that print | 0 of 15 | 15 of 15 | 6 of 15 |

- 6.10.9 Margins are IC per refit. The plain reading also gives 0 of 15 in the uniform case (best -0.57 IC).
- 6.10.10 Hulls printing by gap, calc reading: 0.375, 0.325 and 0.275 give 15; 0.225 gives 14; 0.175 gives 12.
- 6.10.11 Smaller gaps: 0.125 gives 10 and 0.075 gives 6.
- 6.10.12 The package alone prints on 15 of 15 hulls in the uniform case (calc reading, up to +8.73 IC).
- 6.10.13 So the joint layer is what closes the uniform Soviet case.
- 6.10.14 Whether instant bonuses enter a refit price is unchecked. Left out, the uniform case stays 0 of 15.
- 6.10.15 Left out, the gap case gives 14 of 15 (calc reading) or 6 of 15 (plain reading).
- 6.10.16 The SOV_tankograd spirit stays ungranted (D5). Granting it later would need a new printing check.
- 6.10.17 A separate workflow (wf_5c59344b-97a) answers Adam's later company-gap question. I did not read its result.

## 7. Known gaps and risks

7.1 Accepted (Adam may overrule each):
- 7.1.1 A super heavy armour change can cost 97.65% to 99.10% of new (6.6). It does not print.
- 7.1.2 The research Adam decided on already named this: "two super-heavy armor cases at about 98%".
- 7.1.3 The 1942 and 1942_b pair at 99.10% is new (skeptic finding).
- 7.1.4 A flat fee of 103.6 IC closes the found pairs. 106.1 IC closes the relaxed bound (worked out).
- 7.1.5 An open-top SPAA to open-top tank destroyer costs 84% to 137% of new. The turreted route costs 35% to 41%.
- 7.1.6 That asymmetry exists on the package too: a kept housing fires no discount.
- 7.1.7 An SPAA back to its own tank costs 82% to 127% of new, as on the package (6.3.2).
- 7.1.8 The M3 Lee is a dear variant donor: 63.2% to a tank destroyer (6.7). "Forced removals pay" causes it.
- 7.1.9 The remaining near misses run through fee-free percent parts: autoloaders (+5%) and the amphibious drive (+15%).
- 7.1.10 The fee layer's own gaps stay (fee spec chapter 11), and AI tanks gain their radios (fee spec 8.2.2).
7.2 Open risks, assumed until a live check:
- 7.2.1 The game may not honour a negative exact `module =` entry on a turret. The housing clones use category entries only.
- 7.2.2 The anti_air bar on the 16 originals, required special slots and the surcharge reading are unchecked live.
- 7.2.3 The 3 oscillating turrets have no name or description key (not found where I looked). What the game shows is assumed.
- 7.2.4 A plain design's turret list may show the anti-air group as an empty header.
- 7.2.5 Reason for 7.2.4: barred gun groups showed in Adam's screenshots. Whether turret groups behave alike is assumed.
- 7.2.6 The -42.5% Soviet answer is not proven by a bound. A fees-aware bound mode exists but did not finish.
7.3 Open for Adam, each with my recommendation:
- 7.3.1 Oscillating anti-air copies. Recommend: allow their 36 unlock tokens in the special-project file (4.5).
- 7.3.2 Without that, no country can put an oscillating turret on an SPAA.
- 7.3.3 Soviet discounts outside Adam's list. Uralvagonzavod (-20%) and the light-tank bureaus (-10%) can stack (measured).
- 7.3.4 Then the uniform case prints on 6 of 15 hulls at -67.5%, up to +1.06 IC (calc reading).
- 7.3.5 The plain reading gives 0 of 15. Recommend: decide after the live surcharge check (8.1.6).
- 7.3.6 The company gap (6.10.6). Recommend: decide it together with option D.
- 7.3.7 Option D, the design-company kit idea: Adam's "test D" or "wait" is pending.
- 7.3.8 Heavy smoothbore and twin copies now sit in the gun-layer extension design.
- 7.3.9 There Adam chose copies "with project" and the four-man turret copies. The gun-header choice is still pending.
- 7.3.10 Howitzer copies (conversion Task 8E): yes or no.
- 7.3.11 Tankette names: the light housing names look swapped (ledger). I read this item as that one (assumed).
- 7.3.12 Example: the early light casemate reads "Improved Casemate" (tank_modules_l_english.yml:131-135, quoted from the ledger).
- 7.3.13 The Bulgarian typo: NSB_BUL_armor.txt lines 424, 510 and 581 write `armor_bulping_slot`.
- 7.3.14 Three Bulgarian designs fail to load today. This layer edits that file anyway (154 unlock tokens).
- 7.3.15 Recommend: fix the three words in the same pass, on Adam's yes.
- 7.3.16 The super heavy residual (7.1.1). Recommend: accept.

## 8. Checks

8.1 Live gate first. Before the generator runs, hand-made test lines in the live mod shall prove these points.
8.1.1 Adam runs the gate in a new game.
- 8.1.2 Fee spec points 13.1.1 to 13.1.7.
- 8.1.3 A removal fee of 100 on the gasoline engine shows. Pz III H to diesel reads about 128.9 IC, not 28.9.
- 8.1.4 A negative exact `module =` entry is honoured and wins over a category entry on a turret-slot part.
- 8.1.5 An original turret with `anti_air` in its forbid block is refused on an SPAA design. A plain tank still offers it.
- 8.1.6 The surcharge reading: the package checklist's refit with a higher target cost percent.
- 8.1.7 That refit adds a Hull Mounted Support Gun to the Pz III H. It costs 35.41 IC (calc reading) or 35.31 IC (plain reading).
- 8.1.8 If any gate point fails, the build shall stop and return to Adam.
8.2 Static checks after the generator:
- 8.2.1 Fee spec checks 13.2.1 to 13.2.12, with 13.2.7 and 13.2.11 as amended in 5.7.
- 8.2.2 Exactly one `dismantle_cost_ic = 100` on each core part, housing part and anti-air copy. Riveted has no second line.
- 8.2.3 No entry names a core part or a core category, except the copy entries and the rule-(e) entries.
- 8.2.4 No entry absorbs a housing removal.
- 8.2.5 Each copy equals its original in stats, price, resources and grants. It has one entry, its forbids and its band category.
- 8.2.6 Each original has `anti_air` in one forbid block and one 0-priced entry per copy.
- 8.2.7 On all 73 anti-air-capable chassis, the copy set equals the plain-turret set.
- 8.2.8 The A-ext entry count matches the switch: 74, 38 or 0.
- 8.2.9 Every tech that unlocks an original also unlocks its copies (1,561 tokens). The project adds 36 if Adam agrees.
- 8.2.10 New-build IC and resources of all 252 premade designs are unchanged.
- 8.2.11 No premade design or AI template becomes invalid.
- 8.2.12 The bounded printing search, the anti-air-copy class included, finds a maximum below 0 at bonus 0.
- 8.2.13 Open-top and turreted SPAA cost the same to 0.001 IC on the 12 research donors.
- 8.2.14 No premade single-core-part refit costs below 100% of new.
- 8.2.15 The 13 samples: 12 unchanged, Crusader at 46.26%.
- 8.2.16 After the M3 Lee fold-in the package checker shows 23 of 23, and the live file still hashes to `a12490af…`.
- 8.2.17 Line ends, BOM state and every byte outside the edits are kept.
8.3 In-game checks (Adam, new game):
- 8.3.1 Fee spec checks 13.3.1 to 13.3.7.
- 8.3.2 error.log has no new missing-part, category, sprite or text lines.
- 8.3.3 The SPAA designer lists each turret once, as its copy, with the original's name and icon.
- 8.3.4 The plain designer offers no anti-air copy. Note whether an empty anti-air turret header shows.
- 8.3.5 Conversion Cost field, Pz III H: about 8.5 IC to turreted SPAA, and about 28.4 IC back to the tank.
- 8.3.6 The premade M3 Lee loads and shows about 30.6 IC.
- 8.3.7 After the oscillating-turret project, an oscillating SPAA can be designed (only if 7.3.1 is yes).

## 9. Left to the builder

9.1 The tool layout, test names and task split. Fee spec chapter 14 still applies.
9.2 The method of the M3 Lee fold-in, within 5.9.
9.3 The exact warning text per core part, within two short lines, following 3.9.
9.4 Copy and category names. The model's names are a proposal.
9.5 Text for the 36 oscillating copies, once 7.2.3 is known.
9.6 Moving the model's calculator changes into `tools/tank_conversion/calc/`.
9.6.1 These are the None fill in the design function and the anti-air-copy search class (`ff_bound.py`).
9.7 Whether to finish the fees-aware bound mode (`search2.py`, mode "fees") for nonzero country bonus.

## Appendix A. Definitions (alphabetical)

- **A-ext**: entries that let casemate and open-top housings accept the anti-air copies at the housing discount.
- **Anti-air copy**: an anti-air-only copy of a plain turret for one price band (`<turret>_aa_p<band>`).
- **Band**: one chassis price, written in tenths of IC; p115 means 11.5 IC.
- **C and U**: in the surcharge, the chassis value (C) and the value of the parts the refit keeps (U).
- **Calc reading**: the calculator's surcharge, max(0, Mt − Ms) × (1 + Ms) × (C + U) (conversion spec 4.1).
- **Chassis fee (B)**: 2.2 × the chassis price, the base of every refit price.
- **Company gap**: old and new designs from different design companies, so their cost percents differ.
- **Core part**: one of the 32 parts in 3.2.
- **Cost percent (Mt, Ms)**: a design's summed build-cost percent from parts, companies and ideas. Mt is the target's, Ms the old tank's.
- **Entry**: a `can_convert_from` block on a part, which sets a refit price from a named part or category.
- **Forced removal**: a part the target role bans, so the refit must take it out.
- **Housing part**: a casemate or open-top part, one of its clones, or the archer mount.
- **K**: the sum of the matched entries' prices in one refit.
- **Listed part**: one of the fee layer's 17 special parts (fee spec chapter 3).
- **Margin**: the target's new price minus the old tank's new price minus the refit price. Above 0 prints.
- **None (stand-in)**: the zero-cost part `tank_special_none` that fills an empty special slot (fee spec chapter 6).
- **Package**: the tank conversion discount build applied on 2026-12-03.
- **Plain reading**: the surcharge without the (1 + Ms) factor.
- **Printing**: building a tank only to refit it, so that both together cost less than a new build.
- **Removal fee**: what a refit charges to take a part out (`dismantle_cost_ic`).
- **Rule (e)**: the 0-priced entry on each plain turret from its own anti-air copy.
- **Search bound**: the search's own value, an upper limit on every exact margin at bonus 0.
- **Surcharge**: the part of a refit price charged when the new design's cost percent is higher.
- **Uniform bonus**: the same country cost percent on both designs.
- **Variant**: a design with a casemate or open-top housing.
- **Variant fee**: D2's removal fee on housing parts.

## Appendix B. Acronyms

- **AA**: anti-aircraft.
- **AI**: artificial intelligence (the computer players).
- **BOM**: byte order mark, an invisible marker at the start of a text file.
- **HV**: high velocity.
- **IC**: industry cost, the game's production price unit.
- **MG**: machine gun.
- **SDD**: subagent-driven development, the build's ledger folder.
- **SPAA**: self-propelled anti-aircraft gun.
- **TD**: tank destroyer.
