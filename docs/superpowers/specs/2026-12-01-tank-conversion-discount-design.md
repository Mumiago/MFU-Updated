# Tank conversion discount — design

**Purpose.** This document sets what to change so that converting an old turreted tank into a same-chassis variant is worth it, without allowing tank printing.
**Applies to.** The person who builds the change in the MFU-Updated mod. It covers tank conversion only.
**Relies on.** The conversion study of 2026-11-29 to 2026-12-01 (memory note `tank-conversion-study-2026-11-29`) and the NASA Plain style.

Fact labels: **worked out (static)** means read from `hoi4.exe` 1.20.1 or computed with the study calculator. **Measured** means read from a file. **Assumed (nobody checked)** means no one verified it. No part of this design has been run in the game.

## 1. Intent and why
1.1 Adam wants old turreted tanks to be worth converting into variants (tank destroyers, assault guns, self-propelled guns, self-propelled anti-air). The variants carry bigger guns on the same chassis.
1.2 Today a refit costs 93% to 143% of building the variant new (worked out). Converting is pointless.
1.3 Tank printing must not pay. Tank printing means building a cheap shell and converting it, so that shell plus conversion costs less than a new build. Adam's wording: "avoid tank printing as much as possible".

## 2. Goals, non-goals, anti-goals
### 2.1 Goals
2.1.1 A refit from a turreted tank to a casemate or open-top variant shall cost far less than a new build. The 13 sample refits in chapter 11 come out at 34% to 44% (worked out, static). Other chassis follow the same rule; the static check lists any that do not.
2.1.2 With no design-company bonus, no shell-then-convert path shall be cheaper than a new build.
2.1.3 Every change shall touch tank files only.
### 2.2 Non-goals
2.2.1 Plane and ship conversion, the defines file, upgrade costs and resource rules stay as they are. Gun swap prices stay for variant roles. Amended by chapter 13: plain turreted tanks get gun copies (D15). Amended by D20: the two tank upgrades get the tick offset (13.9). Their new-build price stays.
2.2.2 Refits from one variant to another, between casemate and open-top, and SPAA or flame tanks that keep a normal turret get no discount.
### 2.3 Anti-goals
2.3.1 Any new route that builds a variant for less than a new build.
2.3.2 Any change to the new-build price of an existing design.
2.3.3 Any effect on plane conversion.

## 3. Decisions by Adam
| # | Decision | Date |
|---|---|---|
| D1 | Scope is tanks only. No plane conversion change. | 2026-12-01 |
| D2 | Route: a negative convert price on the turret swap (turreted turret to casemate or open-top). | 2026-12-01 |
| D3 | Kept share 50% on every tank. After the discount a refit still pays 50% of the chassis price as fee. | 2026-12-01 |
| D4 | Exact housing clones: one copy of each casemate and open-top part per distinct chassis price. | 2026-12-01 |
| D5 | Ban secondary turrets on all five variant roles (tank destroyer, artillery, rocket, anti-air, flame). | 2026-12-01 |
| D6 | A 1.5 IC removal fee on riveted armour and compact design. Their percentages stay. | 2026-12-01 |
| D7 | Percentage parts (cast armour, petrol-electric engine, basket, frontal engine, auto-loaders) stay as they are. | 2026-12-01 |
| D8 | Gun swap prices stay. Adam: "the way gun swapping works seems fine". | 2026-12-01 |
| D9 | Upgrade levels stay. Amended by D20: a level added in a refit costs three times its new-build price; new-build level prices stay. | 2026-12-01 |
| D10 | Resource rules stay (conversion line needs the full new-design resources). | 2026-12-01 |
| D11 | The amphibious drive is barred on all variants, assault guns included. Applied in MFU on 2026-12-01, not committed. | 2026-12-01 |
| D12 | MFU-Updated only. Hearts of Oak 2 stays untouched. Adam: "dont worry about hearts of oak 2 only do it to mfu-updated". | 2026-12-01 |
| D13 | The design document is approved as written, including the builder's calls marked "(my call)". Adam: "doc approved, write the plan". | 2026-12-01 |
| D14 | Restore the production-line convert button in MFU-Updated. Adam: "only add it back for tanks if possible". Finding 12.12: tanks only is not possible, so the button would return on every military line. Adam has not yet chosen how to treat planes. Amended by 13.4: planes and non-modular land gear show no button, so in effect only tank lines get it. | 2026-12-01 |
| D15 | Gun swaps on plain turreted tanks use exact gun copies (Adam: "option E"). A same-family gun swap keeps 50% of the chassis price as fee, about a third of a new tank. Replaces D8 for plain turreted designs; D8 stays for variant roles. See 13.2. | 2026-12-02 |
| D15b | "One each" (Adam, 2026-12-02): a plain turreted design is offered only the gun copy. A variant design (tank destroyer, artillery, rocket, anti-air, flame, amphibious) is offered only the original gun. Existing plain designs that name an original gun are renamed to the copy. See 13.2.4. | 2026-12-02 |
| D16 | Resource rules stay: the factor `MIN_LAND_EQUIPMENT_CONVERSION_RESOURCE_COST_FACTOR` stays 1 and `common/defines` stays untouched. Adam: "factor 1". See 13.3. | 2026-12-02 |
| D17 | Planes need no change and no block. Plan Task 12 is dropped. See 13.4. | 2026-12-02 |
| D18 | Howitzer copies come last, after Adam's live check of the gun layer (my call on order). See 13.2.9. | 2026-12-02 |
| D19 | Light-hull tungsten (Adam: "1 A", "2 A"): on the 1934 light hull (price 4.0) and the 1936 light hull (price 4.5), the casemate and open-top clones carry `tungsten = -2` instead of `-3`. Steel and tank production stay as the original. See 13.8. | 2026-12-02 |
| D20 | Tick offset (Adam: "lets try the F=2", then "seems like total victory" after the live test, then "can we make it 3 times more expensive ?"): an armor or engine level added in a refit costs three times its new-build price. New-build prices stay. See 13.9. | 2026-12-02 |

## 4. Engine facts
4.1 Conversion IC = max(0, (1+Mt)(K+B)) + max(0, (1+Mt)A) + max(0, D) + surcharge. (worked out, static)
- B = 2.2 × chassis price. It comes from `BASE_LAND_EQUIPMENT_CONVERSION_IC_COST_FACTOR` 0 minus `CONVERSION_SPEED_BONUS` −2.2.
- K is the sum of matched `can_convert_from` prices. A is the added parts and added upgrade levels at full price. D is the removal fees.
- Mt is the target design's cost percentage, including design-company bonuses. The surcharge is max(0, Mt − Ms) × the old tank's chassis and kept-part value. It does not include upgrade levels.
- Reading used by the calculator (final review, 2026-12-03): the surcharge is max(0, Mt − Ms) × (1 + Ms) × (C + U), where C is the chassis value and U the kept-part value. The plain reading drops (1 + Ms). Neither prints: worst HOUSING −0.703 IC with the calculator's reading, −0.795 IC with the plain one (measured, classes_argmax.py). Which one the game uses is not checked; plan Task 11 Step 7 adds a live refit with Mt > Ms to tell them apart.

4.2 A swapped slot whose new part has a matching `can_convert_from` pays only K. It replaces both the new part's price and the old part's removal fee. An exact `module` match wins. Otherwise the last matching `module_category` entry wins. (worked out, static)
4.3 K and B share one clamp at 0. A negative K cancels part of B and never goes below 0 in total. The parser and cost function accept negative values. (worked out, static; no live test yet)
4.4 Kept parts and kept upgrade levels are free. Added parts and added levels pay full price. Lowering levels is free. (worked out, static) Amended by D20: an added level pays three times its new-build price (13.9).
4.5 The percentage gap between the two designs is charged on chassis and kept parts but not on kept upgrade levels. This is the only source of printing left. (worked out, static)
4.6 A conversion line needs at least the new design's full resources per factory, because the mod sets `MIN_LAND_EQUIPMENT_CONVERSION_RESOURCE_COST_FACTOR` to 1. (worked out, static)
4.7 Conversion works only inside one chassis-year group: the base chassis and its role copies. The role copies share the base chassis price (measured). `_b`, `_c` copies are separate groups.
4.8 An own old design appears as a conversion source only when marked obsolete. (worked out, static; needs a live check)

## 5. Approaches considered
| Approach | Result | Picked |
|---|---|---|
| A. One shared discount per housing part | StuG refit 62% of new, Jagdpanzer 36%. The cheapest chassis sets the discount. | No |
| B. Price groups, about 18 new parts | StuG 30%. Less work than C. | No |
| C. Exact clones, about 59 new parts | Every chassis keeps exactly 50% of its fee. | **Yes (D4)** |
| D. Lower the global conversion defines | Cheap to write, but planes share them and become printable. | No (D1) |
| E1. Flatten the percentage parts to flat prices | Closes the leak, but changes new-build prices. | No |
| E2. Ban secondaries plus a removal fee | Closes the leak and changes no existing new-build price (measured: 13 samples). One sample target, the Crusader casemate, loses its banned secondary turret; see 9.2. | **Yes (D5, D6)** |

## 6. Design
### 6.1 Housing clones
6.1.1 For each housing part, make one copy for each additional distinct chassis price. The part's stats, build price (2, 2.5, 3 or 4), resources, allowed roles and loc text stay identical. One exception: the four light-hull clones of D19 (13.8) change their tungsten line.
6.1.2 Distinct prices per part (measured from the chassis files; super heavy prices are included in the heavy rows):

| Part | Chassis prices | New clones |
|---|---|---|
| `tank_light_casemate_turret` | 4.0, 4.5, 5.0, 5.5, 6.5, 7.0, 8.0, 9.0 | 8 (D19: the 4.0 band is a clone too) |
| `tank_light_casemate_turret_late` | 10.0, 10.5 | 1 |
| `tank_light_opentop_turret` | same as the light casemate | 8 (D19) |
| `tank_light_opentop_turret_late` | 10.0, 10.5 | 1 |
| `tank_medium_casemate_turret_early` | 6.1, 7.3, 9.1, 10.4, 11.5 | 4 |
| `tank_medium_casemate_turret` | 12.7, 13.0, 13.6 | 2 |
| `tank_medium_casemate_turret_late` | 13.1, 15.8, 17.0 | 2 |
| `tank_medium_special_casemate_turret` | 9.1 | 0 |
| `tank_medium_opentop_turret_early` / `_turret` / `_turret_late` / `special` | same as the matching casemate | 4 / 2 / 2 / 0 |
| `tank_heavy_casemate_turret` | 19.0, 20.0, 23.5, 24.4, 25.7, 31.0, 34.8, 36.6, 37.7, 39.8 | 9 |
| `tank_heavy_casemate_turret_late` | 26.8, 27.8, 29.0, 30.0 | 3 |
| `tank_heavy_opentop_turret` / `_late` | same as the heavy casemate | 9 / 3 |
| `oak_vickers_archer_mount` | 7.3, 13.0 | 1 |
| **Total** | | **59** (57 before D19) |

6.1.3 Each clone needs its own module category, so that each chassis offers only its own clone. The builder replaces the original category in the turret slot list of every chassis block that carries it. Role copies inherit the slot lists. The `_b`, `_c`, `_d` chassis copies are separate blocks in `tank_chassis.txt` and each needs the edit (measured: the early casemate category sits in 10 chassis blocks).
6.1.4 Each clone and category needs a sprite (`GFX_EMI_<name>` and `GFX_EMI_<category>` in `interface/tank_modules_icons.gfx`, same texture as the original; the archer mount uses `interface/zzz_oak_vickers_modules.gfx`), a name and description, and a category title (`EQ_MOD_CAT_<category>_TITLE`). All keep the original's text. (measured from the early casemate)
6.1.5 Every technology that unlocks a housing part must also unlock its clones. Technology files that name a housing part: the 13 country files `NSB_BUL_armor.txt` to `NSB_USA_armor.txt`, `NSB_armor.txt`, `Tank_modules.txt` and `zzz_oak_vickers_hidden_techs.txt`. (measured by search)
6.1.5a Two more files name the archer mount: `common/military_industrial_organization/organizations/ENG_organization.txt` and `common/scripted_effects/zzz_oak_vickers_effects.txt`. The builder checks whether either names the module itself or only its technology.
6.1.6 Non-technology references to housing parts: starting designs in `history/countries` for ITA, POL and SOV (light casemate), `common/ai_equipment/USA_tank.txt` (medium casemate, two sites) and `common/national_focus/spain.txt` line 13836 (light casemate). Each shall name the clone that its chassis offers. (measured)
6.1.7 The original name stays with the cheapest price band of each part. The naming of clones is the builder's call.
6.1.8 Which chassis blocks get a clone:
- Every tech-unlocked chassis block that can legally mount the part gets the clone for its own price. Copies (`_b`, `_c`, `_d`) share the base price and so the same clone.
- Chassis that no role can legally use the part on keep their block unchanged. Example: `amphibious_tank_chassis_1` (the casemate and the open-top forbid the amphibious role).
- Unreachable chassis keep their block unchanged. These are 15 base chassis with no tech unlock found: `light_tank_chassis_0` to `_3`, `medium_tank_chassis_0` to `_3` and `_1937`, `heavy_tank_chassis_0`, `_1`, `_2`, `_3`, `_1937`, `super_heavy_tank_chassis_1`, plus their role copies (measured by the study dataset; no loaded history file references them).
- If one of them were ever unlocked, a refit there could be free (its fee is smaller than the original part's discount). The static check lists them. Giving them clones would add 28 parts. That is Adam's call (10.2.4).
6.1.9 Existing saves and designs: a design that names the original part on a chassis that now offers a clone becomes invalid. The change therefore needs a new game. The mod-wide search for names of housing parts (all file types, `.git`, `docs` and `tools` excluded) found no reference beyond the files named in 6.1.5, 6.1.5a and 6.1.6, apart from review diffs under `.superpowers`. (measured)

### 6.2 Discount lines
6.2.1 For each clone with chassis price C, add to the clone:
`can_convert_from = { module_category = <turreted turret category> convert_cost_ic = -d }`
6.2.2 d = floor(1.7 × C × 10) / 10. Example: C 11.5 gives 19.5. C 4.0 gives 6.8. After the discount, the fee left is at least 0.5 × C.
6.2.3 One line for each turreted turret category that can sit on that chassis. The turreted categories are the light, medium, medium improved three-man, medium advanced, Vickers, heavy and heavy advanced categories (measured). No turret part carries a `can_convert_from` line today.
6.2.4 Add these lines in the same file and block style as the existing entries. Keep CRLF line endings. Do not add `module =` entries; the category entry suffices.

### 6.3 Secondary turret ban
6.3.1 On the nine secondary turret parts (`secondary_turret_hmg`, `_hmg_small`, `_hmg_big`, `_small_cannon_small`, `_small_cannon`, `_small_cannon_big`, `secondary_cannon_support_cannon_small`, `_support_cannon`, `_support_cannon_big`), forbid the roles anti_tank, artillery, rocket, anti_air and flame.
6.3.2 Write one `forbid_equipment_type = { ... }` block. Several single lines keep only the last one (worked out, static; this was the amphibious drive bug).
6.3.3 No starting design and no AI design in the mod puts a secondary turret on a variant chassis (measured by search of `history` and `common/ai_equipment`).

### 6.4 Removal fee
6.4.1 Add `dismantle_cost_ic = 1.5` to `tank_riveted_armor` and `compact_design`. Their percentage costs stay.

### 6.5 Amphibious drive
6.5.1 Done: `forbid_equipment_type = { anti_air artillery anti_tank flame rocket }` in one block in `00_tank_modules.txt`. Not committed.

### 6.6 Files that may change
6.6.1 `common/units/equipment/modules/00_tank_modules.txt`, `zzz_oak_vickers_modules.txt`, `common/units/equipment/tank_chassis.txt`, the technology files in 6.1.5, `interface/tank_modules_icons.gfx`, `interface/zzz_oak_vickers_modules.gfx`, `localisation/english/tank_modules_l_english.yml`, the references in 6.1.5a and 6.1.6, and the tool folder `tools/tank_conversion/`.
6.6.1a Chapter 13.7 adds the design files that the gun rename plan names.
6.6.2 No other file may change. Not allowed: `common/defines`, any plane or ship module file, any upgrade file.
6.6.2a Exception (D20): `common/units/equipment/upgrades/land_upgrades.txt` holds the tick offset. Claude applied it by hand on 2026-12-02 (13.9). The tools only read this file.
6.6.3 Planes: the mod has no plane module file, so plane conversion keeps using the game's own files. No touched part name occurs in the ship module file (measured).

## 7. Expected results (worked out, static)
7.1 Sample refits at 50% kept share, with exact clones. "Today" is the mod as it stands.

| Refit | Today | Package |
|---|---|---|
| Pz III H to StuG HV2 | 106% | 35% |
| Pz III H to StuG HV3 | 106% | 37% |
| Pz III H to StuH | 106% | 36% |
| Pz IV to Jagdpanzer | 115% | 40% |
| Pz 38(t) to Marder | 93% | 35% |
| T-34 to SU-85 | 110% | 39% |
| T-34 to SU-100 | 110% | 41% |
| T-34 to SU-122 | 110% | 40% |
| KV-1 to SU-152 | 143% | 44% |
| M4 to M36 | 113% | 39% |
| M3 Stuart to M8 | 98% | 34% |
| Crusader to casemate | 109% | 36% |
| Panther to Jagdpanther | 97% | 38% |

7.2 Case: 1940 medium, Light HV cannon in a turret, refit to casemate plus Medium HV cannon. A new tank destroyer costs 31.4 IC. The refit costs 11.0 (35%). The fee left is 5.8 and the gun is 5.1. A bare design costs 23.0 new and 10.8 to refit.
7.3 Printing. Worst margin over every chassis, with no company bonus: −0.70 IC at upgrade level 20/20 (light 1934). A negative margin means no printing. New-build prices of the 13 samples do not change.
7.4 An empty shell (cheapest parts, no upgrades) converted into a fully kitted 20/20 variant costs 25% to 33% more than building the variant new.

## 8. Remaining risks
| Risk | Effect | Handling |
|---|---|---|
| A design company changes the cost percentage of one design but not the other | Light tanks only: FCM +10% prints +0.10 IC on 1 chassis; +22% on 4 chassis up to +1.06; old-tank −8% on 2 chassis +0.34; old-tank −13% on 5 chassis +1.12 | Accepted. Report it. |
| A conversion-speed bonus appears | None found in the mod. +0.10 still does not print at 50%. | Add no tank conversion speed. |
| Cheap low-resource shell, then convert | Saves tungsten and chromium for about 15% to 40% more IC (worked out) | Accepted (D10) |
| Variant to variant refit stays near a new build | Bigger-gun variant refits are not worth it | Accepted (2.2.2) |
| Chassis that no technology unlocks (light 0 to 3, medium 0 to 3, heavy 0, 2, 3) | Their fee is smaller than the discount; a refit could be free if one is ever unlocked | Leave untouched; the check confirms none is reachable. |
| Land cruiser chassis (`lc_`) | Their gun entries already undercut price differences | Add no clone category to them. |
| Gun swaps | Stay as they are (D8) | None |

## 9. Verification
9.1 Step 0, before any other work. Add one line to `tank_medium_casemate_turret_early`:
`can_convert_from = { module_category = tank_medium_turret_type convert_cost_ic = -19.5 }`
Restart the game. In the tank designer, take a 1940 medium turreted tank (Pz III H layout, Light HV cannon, three-man turret) and derive the casemate version with the same gun. The conversion preview shall show about 5.9 IC. Without the line it shows about 28.4. If the preview shows 28.4, a huge number, or 0, stop: the negative price does not work.
9.1.1 Adam runs every live check. The plan stops after 9.1 and waits for his report. No generator or clone work starts before 9.1 passes, because a failed test would discard it. (my call)
9.1.2 If 9.1 fails, the builder returns to Adam. The only fallback found is the global conversion defines, which planes share. Using it needs Adam's decision on plane conversion (D1).
9.1.3 The test line goes into MFU-Updated only (D12). Adam's launcher list (`dlc_load.json`, last saved 2026-11-28, read 2026-12-01) loads Hearts of Oak 2 - Updated, not MFU. So Adam enables MFU-Updated in the launcher for every live check. The plan never writes `dlc_load.json`. (measured)
9.2 Static checks (a script in `tools/tank_conversion/`):
- Each tech-unlocked chassis block that can mount a housing part offers exactly one clone of it, and its d matches 6.2.2. The check lists unreachable chassis separately (6.1.8).
- Every module named in a technology, a design or the AI exists and is legal on its chassis.
- Every clone has a category, two sprites, a name, a description and a category title.
- The study calculator (9.2.1) finds no pair with a positive margin, at share 0.5, with no bonus.
- `git diff --name-only` shows only files from 6.6.1.
- No new-build price of the 13 samples changes, with one exception.
  - The exception is the Crusader to casemate target: D5 bans its heavy machine gun secondary turret (`secondary_turret_hmg`).
  - Its price drops from 31.1535 to 28.896 IC (measured, Task 10).
  - The drop is that turret's +7.5% on the target's 30.1 IC base (worked out). No price rule changed, and its share stays 36%.
- On the 1934 and 1936 light hulls the light casemate and open-top variants read `tungsten = -2`, and no other clone's resources differ from its original (D19).
- The tick offset holds (D20, 13.9.5). Every tank chassis that lists upgrades lists both tank upgrades. No tank part or chassis has an averaged build price. The two upgrades keep the 13.9.2 values.
9.2.1 The study calculator today sits in the session scratchpad, which can be wiped. The first task is to copy it into `tools/tank_conversion/calc/` (my call). Its parts, with their scratchpad names:
- The dataset builder (`conv\build_dataset.py`) reads the mod files and writes the chassis, module, upgrade and design dataset (`conv\data\tank_dataset.json`).
- The conversion engine (`conv\turdisc\eng.py`) holds the exact formula (4.1 to 4.5).
- The pair search is `conv\turdisc\search.py`. The 13 samples are in `conv\calc\samples.py`.
- Search space: for every tech-unlocked chassis, every legal source design with role plain or anti-air, and every legal target design with role tank destroyer, artillery, rocket, anti-air or flame, where the turret swap goes from a turreted turret to a casemate or open-top. Upgrade levels 20/20 and 0/0 on both tanks. Margin = new(target) − new(source) − conversion.
- The engine matched a second formula of mine on 43,798 random pairs to within 4e-14 (worked out). Both are my code from the same reading of the exe, so this does not prove the game agrees.
- The builder regenerates the dataset from the changed files and reruns the search. Chapter 11 defines the 13 samples.
9.3 Live checklist after one restart and a new game: `error.log` shows nothing new; the designer lists one casemate and one open-top per chassis; a tank destroyer design cannot take a secondary turret or the amphibious drive; the conversion preview and the line cost match the study numbers; an own old design needs the obsolete mark to appear as a source.
9.4 Static numbers do not prove game behaviour. Every claim marked worked out (static) stays open until 9.1 and 9.3 pass.

## 10. Left to the builder and open for Adam
### 10.1 Left to the builder
10.1.1 Clone names, the generator layout, the exact edit method for chassis blocks and technology lists.
10.1.2 How to keep `tank_chassis.txt` edits safe with other people's edits in parallel (record file hashes, as the tank parent copies pipeline did).
### 10.2 Open for Adam
10.2.1 Decided (D12): MFU-Updated only. Hearts of Oak 2 stays untouched.
10.2.2 Commit when? No commit without Adam's word.
10.2.3 Does the AI open tank conversion lines at all? Not determined. The design does not depend on it.
10.2.4 Decided (D13): unreachable chassis (6.1.8) stay as they are. No clones for them.

## 11. The 13 sample refits
11.1 Each sample takes a shipped design from the technology files (the first non-AI design with that type and name; all 13 donors, measured in the final review of 2026-12-03) as the old tank, then builds the variant on the same chassis with the stated role, turret and gun, keeping every other part and the upgrade levels. Parts that the role forbids are dropped.

| Sample | Chassis | Old design | Role | New turret | New gun |
|---|---|---|---|---|---|
| Pz III H to StuG HV2 | `medium_tank_chassis_1940` | Panzer III Ausf.H | tank destroyer | `tank_medium_casemate_turret_early` | `tank_high_velocity_cannon_2` |
| Pz III H to StuG HV3 | `medium_tank_chassis_1940` | Panzer III Ausf.H | tank destroyer | `tank_medium_casemate_turret_early` | `tank_high_velocity_cannon_3` |
| Pz III H to StuH | `medium_tank_chassis_1940` | Panzer III Ausf.H | artillery | `tank_medium_casemate_turret_early` | `tank_medium_howitzer_2` |
| Pz IV to Jagdpanzer | `medium_tank_chassis_1946` | Panzer IV | tank destroyer | `tank_medium_casemate_turret` | `tank_heavy_cannon` |
| Pz 38(t) to Marder | `light_tank_chassis_1940` | Panzer 38(t) | tank destroyer | `tank_light_opentop_turret` | `tank_high_velocity_cannon_2` |
| T-34 to SU-85 | `medium_tank_chassis_1941` | T-34 | tank destroyer | `tank_medium_casemate_turret` | `tank_heavy_cannon` |
| T-34 to SU-100 | `medium_tank_chassis_1941` | T-34 | tank destroyer | `tank_medium_casemate_turret` | `tank_heavy_cannon_2` |
| T-34 to SU-122 | `medium_tank_chassis_1941` | T-34 | artillery | `tank_medium_casemate_turret` | `tank_heavy_howitzer` |
| KV-1 to SU-152 | `heavy_tank_chassis_1940` | KV-1 | artillery | `tank_heavy_casemate_turret` | `tank_heavy_howitzer` |
| M4 to M36 | `medium_tank_chassis_1942_b` | M4 Sherman | tank destroyer | `tank_medium_opentop_turret` | `tank_heavy_cannon` |
| M3 Stuart to M8 | `light_tank_chassis_1939` | M3 Stuart | artillery | `tank_light_opentop_turret` | `tank_medium_howitzer` |
| Crusader to casemate | `medium_tank_chassis_1940` | Cruiser Mk.V Crusader | tank destroyer | `tank_medium_casemate_turret_early` | `tank_high_velocity_cannon_2` |
| Panther to Jagdpanther | `medium_tank_chassis_1943` | Panzer V Panther | tank destroyer | `tank_medium_casemate_turret_late` | `tank_very_heavy_cannon` |

## 12. Amendments found by the builder check after approval (2026-12-01)
Seven read-only readers re-measured the design against the files. These points correct or sharpen the approved text. Items marked (my call) are mine; Adam may overrule them. Every number below is measured unless it says otherwise.
12.1 Inherited slot lists (corrects 6.1.3). Ten chassis blocks carry `module_slots = inherit` and no category text. Four of them are tech-unlocked and sit above the cheapest price band: `heavy_tank_chassis_1936` (20.0), `heavy_tank_chassis_1939` and `_1939_b` (23.5), `super_heavy_tank_chassis_1934` (31.0). A text replace never reaches them. Each gets an explicit `module_slots` block, copied from its archetype with the clone categories swapped. (my call) The three inherit blocks in the cheapest band (`light_1934`, `medium_1934`, `heavy_1934`) keep the original.
12.2 Blocks to skip (sharpens 6.1.3). The archetype blocks (`medium_tank_chassis`, `light_tank_chassis`, `heavy_tank_chassis`, `super_heavy_tank_chassis`, `amphibious_tank_chassis`), the 15 legacy chassis and `amphibious_tank_chassis_1` keep their text. The early casemate category sits in 10 lines, but only 8 explicit in-scope blocks take a clone swap (`_1936`, `_1938`, `_1938_b`, `_1939`, `_1940`, `_1940_b`, `_1940_c`, `_1940_d`). `amphibious_tank_chassis_1` is excluded because its type is plain `armor`, which every housing part forbids by exact match, not because of the amphibious role.
12.3 Discount arithmetic (sharpens 6.2.2). Use integer tenths: d in tenths is (17 × price in tenths) // 10. Plain floats give 22.0 instead of 22.1 for C = 13.0.
12.4 Technology unlocks (sharpens 6.1.5). A technology unlocks a module for a country, not for a chassis. Every technology that unlocks an original housing part therefore also unlocks all of its clones. A clone appears only on the chassis whose slot list names its category. (my call)
12.5 Designs inside technologies (corrects 6.1.6, 6.1.9 and 6.3.3). Six `create_equipment_variant` designs in technology files name a housing part: NSB_USA_armor.txt (M3 Lee), NSB_CAN_armor.txt, NSB_POL_armor.txt and NSB_UK_armor.txt (A39 Tortoise), NSB_ITA_armor.txt (M11/39), NSB_ROM_armor.txt (Maresal). Only the M3 Lee is valid today. It sits on a 11.5 chassis and carries two secondary turrets on an anti-tank chassis, which D5 bans. The build renames its casemate to the 11.5 clone and removes the two secondary lines. This is forced by D5 and changes that one design's price. (my call) The other five are already invalid today and stay untouched.
12.6 History and AI sites (corrects 6.1.6). The ITA, POL, SOV and Spain light-casemate sites sit on `light_tank_chassis_1934` (4.0, the cheapest band) and keep the original name. `common/ai_equipment/USA_tank.txt` (two sites) is already invalid today (plain chassis, forbidden by exact match) and stays untouched. (my call)
- 12.6.1 Superseded for the four light-casemate sites by 13.8.6 (D19). The 4.0 band is now the clone `tank_light_casemate_turret_p40`, so 6.1.6 applies again: each site names that clone. Found by the Task 7 review on 2026-12-02 (measured: invalid designs went from 35 to 39 without it). The `USA_tank.txt` half of 12.6 stands.
12.7 Naming (sharpens 6.1.7). The real name of the fourth medium open-top part is `tank_medium_special_opentop_turret`. A clone module is `<part>_p<price in tenths>` (for example `tank_medium_casemate_turret_early_p115`). Its category is the original category with `_type` replaced by `_p<tenths>_type`. Every clone category keeps `turret` and `casemate` or `opentop` in its name, because the calculator finds housing categories by those words.
12.8 Descriptions (sharpens 6.1.4). `tank_light_casemate_turret_late` and `tank_light_opentop_turret_late` have no `_desc` key. Their clones get none either.
12.9 Calculator (corrects 9.2.1). The 13 samples are in `conv\turdisc\samples.py`, not `conv\calc\samples.py`. The package model sits in `q3\pkg.py`, `q3\threat.py`, `q3\gapscan.py` and `q3\tiers.py`, with `conv\pdx.py`. The search rebuilds prices from a formula and never reads the changed files, so the build adds a from-files mode and rebuilds the dataset from the live files (the old dataset predates the drive fix). The 5 MB dataset lives outside the repo. (my call)
12.10 Tests (sharpens 9.2). `pytest` is not installed and installing needs Adam's yes. The tool uses stdlib `unittest` and runs with `python -B` (the `-I` flag breaks sibling imports). Checks compare against a baseline taken before the change, because the mod has invalid designs today (35 designs with problems).
12.11 Branch `ai-rework` (unmerged, 17 ahead of main) adds eight casemate sites in four AI files. If it is merged later, port the clone names to them.
12.12 Convert button (new request by Adam, 2026-12-01, after approval). Adam: "adding back the icon to convert equipment as my mod removed the button completely from production lines. only add it back for tanks if possible". Findings from two read-only readers:
- The button is not deleted. `interface/countryproductionlineview.gui` holds two `convert` buttons (one in `production_military_line_entry`, one in `..._collapsed`) at `x=-100`, off the left edge. Adam's commit 9c0b6334b (2022-06-10) put them there. The game engine looks the `convert` element up as required, so never delete it; only move it. (measured; engine part worked out, static)
- Tanks only is not possible. Tank, aircraft, infantry and artillery lines share one window pair. The GUI language has no condition on equipment type (0 hits in 133 files). The engine shows the button by one rule with no land-versus-air test. (measured and worked out, static)
- (Superseded by 13.4: the played planes are old-style and cannot convert, so the three bullets about planes below no longer apply, and Task 12 is dropped.) Effect on aircraft: plane conversion already exists in the data. The mod does not override vanilla `00_plane_modules.txt`, and planes use the same land constants as tanks. A worked-out estimate puts an engine-upgrade-only plane refit at about 70% to 90% of a new plane on twin and four-engine airframes, and 109% to 114% on single-engine ones (assumes the airframe price is the fee base). Restoring the button makes those refits reachable. Nothing in this plan changes plane prices.
- Infantry and artillery lines will also show the button, greyed unless older stock exists. (worked out, static)
- The only route to stop plane conversion without touching tanks is `is_convertable = no` in the four air equipment files (17 lines). Whether the engine honours it for the button is not traced. The plan holds it as the conditional Task 12, which needs Adam's yes and a live test.
- Placement (worked out from file geometry; Adam's in-game look decides): expanded `x=324 y=3`, collapsed `x=7 y=30`.
- Where the cost shows (corrects the wording of 9.1): the conversion price shows in the production line's "Convert from Stockpile" popup ("Order of conversion: N of VARIANT with cost: X"). That popup needs the button, a line for the new variant and older stock to convert from. So the Step 0 test needs the button first.
12.13 D14 (Adam, 2026-12-01): restore the convert button in MFU-Updated. Open for Adam: whether to also block plane conversion (Task 12). Files that may now change in addition to 6.6.1: `interface/countryproductionlineview.gui`, and with Adam's yes `common/units/equipment/plane_airframes.txt`, `single_engine_airframe.txt`, `twin_engine_airframe.txt`, `quad_engine_airframe.txt`.

## 13. Amendments of 2026-12-02 (Adam's decisions D15 to D20)
Adam asked for gun swaps to be worth it too, settled the resource factor and corrected the plane question. Labels as in the opening: worked out (static) means my calculator or the exe, measured means read from a file. Nothing has run in the game.

### 13.1 What Adam decided
13.1.1 D15: gun swaps on plain turreted tanks cost about a third of a new tank, through exact gun copies ("option E").
13.1.2 D15b: "one each". A plain turreted design is offered only the copy of a gun. A variant design is offered only the original.
13.1.3 D16: the resource factor stays 1. D17: planes need nothing. D18: howitzer copies come last.

### 13.2 Gun copies (D15, D15b)
13.2.1 Why. A same-family gun swap pays the full fee B (2.2 × chassis price) today. A Pz III H gun swap costs 29.9 IC, which is 92% of a new tank (worked out).
13.2.2 Rule. A gun is swappable when its `can_convert_from` holds a `module_category` entry equal to its own category, it is not an `lc_` part, and it sits in `main_armament_slot`. The mod has 25 swappable guns. 17 of them can sit on a plain turreted tank (measured with the study calculator). The other 8 are howitzers, anti-air cannons and the rocket mortar (D18 covers howitzers).
- For each of the 17 guns and each chassis price C, make one copy named `<gun>_p<tenths>`. Its category is the gun's family category with `_p<tenths>` added, in the style of 12.7.
- The copy equals the original in stats, build price, resources, allowed categories and text. One exception (ruling of 2026-12-03, Task 8B review): when the original names a `parent`, the copy names the parent gun's copy at the same price. The designer's "Upgrade All Modules" then stays inside one copy category. Its only `can_convert_from` entry is `module_category = <copy category>` with `convert_cost_ic = K − d`. K is the original's same-family swap price. d is the 12.3 discount for C: `(17 × price10) // 10` in tenths.
- A copy's family is the original's family. Swaps between guns of one copy category get the discount. Swaps across families match no entry and pay the new gun's full price, as today.
13.2.3 Exactness limit. A chassis lists the gun families it takes in its `main_armament_slot`. Where the family is in that list, the chassis offers its own exact copy. Where a chassis gets the family only through its turret, every chassis that mounts that turret shares one copy. The shared copy takes the cheapest price among those chassis, which keeps it safe. The dearer chassis keeps a smaller discount: 1.7 × the price gap in IC. (measured chassis blocks, worked out)

| Gun family | Chassis that share one copy | Prices | Extra cost on the dearest |
|---|---|---|---|
| Medium guns | medium 1938 and 1940 (improved three-man turret) | 9.1, 11.5 | 4.1 IC |
| Heavy guns | heavy 1934 to 1940 (four-man turret) | 19.0 to 24.4 | 9.2 IC |
| Heavy guns | medium 1941 and 1942 (advanced three-man turret) | 12.7, 13.6 | 1.5 IC |
| Very heavy guns | heavy 1934 to 1942 and super heavy 1934 (four-man turret) | 19.0 to 31.0 | 20.4 IC |

Small guns are exact everywhere. A chassis that lists a family and also mounts a turret that grants a shared copy of it sees both copies. Both are safe. The static check lists these chassis.
13.2.4 The two bars (D15b). The mod already bars parts on one design type with `forbid_equipment_type_exact_match = armor` (24 housing parts, measured, `00_tank_modules.txt` line 595 and others).
- Each original swappable gun gets `forbid_equipment_type_exact_match = armor`. It is then offered on variant roles only.
- Each copy gets `forbid_equipment_type = { <every chassis type other than armor> }`. The builder reads that list from the dataset. Expected: `anti_tank artillery rocket anti_air flame amphibious`. It is then offered on plain turreted designs only.
- One block each. Several single lines keep only the last one (6.3.2).
- Every reachable chassis whose type is plain `armor` shall offer at least one gun for each of its turret options, with copies only. This includes `amphibious_tank_chassis_1`. The check fails otherwise.
13.2.5 Stack ban. A variant cannot carry a copy. A turreted tank with a copy gun that is refitted into a casemate or open-top must take the original gun. It pays the original's full price, so the housing discount and a gun discount never add. Worked example, 1940 medium chassis, improved three-man turret, HV cannon 3, new target 32.4 IC (worked out):

| Refit | Price | Share of new |
|---|---|---|
| Turreted with the original gun to a casemate with the same gun (no copy) | 5.9 IC | 18% |
| Turreted with the copy gun to a casemate with the original gun | 12.0 IC | 37% |

A gun-only swap copy to copy, medium cannon to HV cannon 3 on the same chassis, costs 12.0 IC against 35.5 IC new (34%). Today it costs 31.9 IC (90%). A copy shared with the 1938 chassis costs 16.2 IC (46%).
13.2.6 A light gun to a medium gun in a bigger turret changes two slots, so no same-family copy matches. It pays full price: 37.5 IC, 106% of new, with or without copies. It cannot print.
13.2.7 Printing. The calculator search keeps the classes GUNONLY, STACK and HOUSING. With the bars, the STACK class still exists, but no pair in it earns both a gun discount and a housing discount (worst −1.67 IC, a light 1934 refit discounted only by its housing entry; measured in the final review of 2026-12-03). The static check reruns them from the changed files (9.2).
13.2.8 Renames and unlocks. Every technology that unlocks an original swappable gun also unlocks all its copies (as 12.4). Every design on a plain chassis that names an original swappable gun is renamed to the copy that its chassis and turret offer. The search found 335 name references to the 21 guns in 52 files outside the module file: technology designs 219, country history 59, AI designs 44, national focuses 9, other 4 (measured). Designs on variant roles keep the original. A script renames. A static check fails on any plain design that still names an original. A new game is needed, as for the housing clones.
13.2.9 D18 order. Howitzer copies sit in a later task. The four howitzers never sit on a turreted turret, so their copies need no bar. They come through the housing clones' own gun grants. SPG gun swap on the 1940 medium chassis: 112% today, 88% with one shared discount, 43% with exact copies (worked out).
13.2.10 Side effects Adam accepted by choosing one each: a copy-armed tank pays the original's full gun price when it is refitted into a variant (+6.1 IC in the example). A player who picks no copy cannot, because plain designs offer none. The designer lists a gun once per design type, except the amphibious role, which lists originals only (my call: amphibious tanks get no gun discount).
13.2.11 Measured by Task 8A (ruling of 2026-12-03, pristine dataset). The exactness rule of 13.2.3 gives 332 exact and 18 shared copies, 350 in all (13.2.12 lowers this to 319 and 15). The 11.5 chassis (medium 1940 to 1940_d) list no medium family of their own, so they offer only the copy shared with the 1938 chassis at 9.1. The 13.2.5 example therefore applies at 16.2 IC (46% of new), not 12.0 IC. A fifth shared group exists: heavy guns through the heavy advanced three-man turret on heavy 1940, 1940_b and 1940_c at 24.4, with no extra cost on any chassis. Where a chassis and turret offer both an exact and a shared copy, a renamed design takes the exact copy. Four plain designs that are already illegal on their gun or turret keep their original gun. The amphibious role copies keep the originals; the plain `amphibious_tank_chassis_1` gets five exact small copies at 9.4.
13.2.12 Ruling of 2026-12-03 (Task 8A review). `heavy_smoothbore_cannon` is unlocked only by the special project `sp_land_smoothbore`, in a file the tool may not change. Its copies could never be unlocked, and the bar would take the gun away from plain tanks. So it gets no copy and no bar; it keeps today's behaviour, and its swaps pay the full fee. The gun layer then covers 16 guns, with 319 exact and 15 shared copies. A gun with any unlock outside the technology files the tool edits is treated the same way. Adding the special-project file as an unlock site is open for Adam.
13.2.13 Side effects found by the Task 8B review (2026-12-03), not yet shown to Adam:
- Six main guns outside the gun layer stay legal on plain tanks next to the copies: `tank_auto_cannon`, `tank_auto_cannon_2`, `tank_super_heavy_cannon`, `light_smoothbore_cannon`, `medium_smoothbore_cannon` and `heavy_smoothbore_cannon` (measured on the rebuilt after dataset).
- On a plain design, a refit between a copy and one of those six, or the MIO guns `oak_vickers_6pdr`, `oak_vickers_75mm` and `oak_alkett_stuh42`, can lose the family entry match it has today. Measured 2026-12-03 (side measurement wf_fe1d4466-93e, frozen eng.py, conversion speed 0, no bonus; two skeptics re-derived it): of 26,654 legal gun-only pairs on the 328 in-scope options, 6,245 lose a match; 5,107 get cheaper (down to -4.0 IC), 21,296 stay equal, 251 get dearer. An unmatched swap pays the new gun's build IC instead of K, and K is above the build IC for most guns. The dearer pairs are only light or medium smoothbore into a medium close-support gun copy: +0.5 IC on a bare design, up to about +1.1 IC on a full design (scaled by 1 + the design's cost multipliers), at most 2.6% of the target's new price on a legal design. No pair prints today, after the build, or with the fix below (worst margin +8.9 IC on a legal design). The 10 premade designs that carry one of these guns (all auto cannons: AMR 35, Panzer II Ausf.a ×4, Type 92, Toldi I, L6/40, T-60, Panzer II in china_nationalist) get no dearer refit. A fix was priced, not applied: 460 cross entries (each of the nine guns' family entry also lists every copy category, each copy also accepts its original family) restore today's price on every pair exactly. Ruling of 2026-12-03: accept the side effect, no fix — cost if wrong: add the 460 entries later.
- `medium_smoothbore_cannon` and `heavy_smoothbore_cannon` name a parent that plain tanks can no longer mount. On plain designs, "Upgrade All Modules" loses those two links (worked out from the vanilla designer text).
- Twin copies in the gun picker (Task 8D review, measured on the snapshot, 3 of 3 skeptics held): on 22 chassis and turret options the same heavy or very heavy gun is offered twice, as the chassis' exact copy and as the turret's shared copy (96 chassis, turret and gun repeats; 37 chassis and family pairs in `GunPlan.duplicates`). Both carry the same name, icon, description and category title, so the player cannot tell which gives the bigger later discount. Example: heavy 1941 with the four-man turret offers Heavy Cannon at both 190 and 257. Renamed designs take the exact copy. A refit between the two twins matches no entry and pays the new gun's build price. Both twins are safe against printing. So 13.2.10's "lists a gun once" does not hold on these 22 options. Open for Adam: accept, or give shared copies a different name text.
- Research tooltips (Task 8C review, measured on the snapshot): 49 technologies gain gun copies in their unlock lists, most 6 to 37 each (`small_gun2` goes from 1 to 37 module names, `support_gun2` from 2 to 39). Copies carry the original's name (Task 8D), so the "Enables ..." tooltip may list one gun name many times. Whether the game merges equal names is unknown until the Task 11 live look; gameplay and unlock timing are not affected.
- The four-man turret grant makes the p190 shared copies legal on four out-of-scope chassis priced under 19.0: `heavy_tank_chassis_0`, `_2`, `_3` and `modern_tank_chassis_1` (final review count, 2026-12-03; earlier text said five). No technology in the mod unlocks them and no design sits on them, so nothing prints (measured; the vanilla install and other playset mods were not searched). Check 9 guards only the three heavy hulls. After the final fix wave, check 13 fails if any of the four becomes unlocked or carries a design. Plan Task 11 Step 1 confirms no loaded mod unlocks them.

### 13.3 Resource factor (D16)
13.3.1 The factor stays 1. I tested the rule "a shell exploit must pay at least double the extra factory time for each percent of resources saved". Over 13 sample pairs with a cheap and a lean shell, only factor 1 passes (0 breaking cases of 52 per shell kind). Factor 0.9 breaks 2, factor 0.75 breaks 5 and 4, factor 0.5 breaks 21 and 31. (worked out)
13.3.2 A deliberately resource-free shell breaks the rule at every factor, factor 1 included (3,159 breaking cases among 228,656 random legal shells; the worst saves 60 points of chromium for 18.7 points of extra time). The rare metals then flow only during the short conversion. No floor factor repairs that, and the difference rule leaks too. Accepted. (worked out)

### 13.4 Planes and the button (D17, corrects 12.12)
13.4.1 Every plane the player can unlock or start with in MFU-Updated and in Hearts of Oak 2 - Updated is an old-style type (82 models, 14 archetypes, no `module_slots`). The modular airframes in `plane_airframes.txt` are dormant: the vanilla tech file that unlocks them is shadowed by an empty file. (measured)
13.4.2 The exe shows a production line's convert button only when the line's type can convert. Old-style planes and non-modular land gear cannot, so no button shows on those lines. Only tank lines get it. (worked out, static) Task 12 is dropped.
13.4.3 Open: ships share the button. A ship line of a modular hull can show it, and ship refits come back with it. I have not studied ship conversion. The live check looks at one ship line.

### 13.5 How conversion runs (corrects 4.6 and 12.12)
13.5.1 On land, conversion is a switch on an ordinary production line of the new design. The line keeps its own efficiency. A mature line stays mature, and a fresh line starts at the start value, as any new build does. At equal efficiency a refit takes about 35% of a new build's factory-days. (worked out, static)
13.5.2 Eligibility needs a design lineage or a conversion list. Your own old design is a source only when marked obsolete. A design cloned from another country's design uses the type's conversion list only. (worked out, static)
13.5.3 The mod's `CONVERSION_SPEED_BONUS` of −2.2 must not slow a tank line. Static reading says modular types skip it. The live check reads the line's speed tooltip for a conversion speed entry.

### 13.6 Live checks added to Task 2 and 9.3
13.6.1 Step 0b: a gun carrying `forbid_equipment_type = { <non-plain types> }` is refused on a variant design of a role that the gun is tagged for, and accepted on a plain design. A gun carrying `forbid_equipment_type_exact_match = armor` is accepted on a variant design of its tagged role and refused on a plain turreted design. The role tag is the gun's `allow_equipment_type` (13.6.4). This decides whether the gun layer can be built.
13.6.2 Convert switch on a mature line of the new design, with an obsolete old design in stock: the efficiency bar does not move and the speed tooltip shows no conversion speed entry.
13.6.3 Fighter line: no convert icon. Infantry line: no convert icon. One ship line: note what shows.
13.6.4 First live run (Adam, 2026-12-02), measured. The designer offers a gun on a variant design only when the design's role matches the gun's `allow_equipment_type` tag. A plain design sees every gun. By tag, the main guns split into `anti_tank` (15: the high-velocity, medium cannon 2, heavy, very heavy and smoothbore cannons), `rocket` (10: heavy machine gun, auto cannons, small cannons, close support guns, rocket mortar), `artillery` (5, the howitzers) and `anti_air` (3). Shipped designs follow the same split (measured, dataset): tank destroyers use only `anti_tank` guns and assault guns only `rocket` guns. The test pair Small Cannon (X) and Close Support Gun (Y) both carry the `rocket` tag, so neither shows on a tank destroyer and the tank destroyer test could not decide (d) or (e). Retest on the assault gun design (rocket role). The calculator's legality function ignores the tag, so it lists more gun and role pairs than the game offers. That errs towards finding printing, not away from it.
13.6.5 Same run, measured in `error.log`: with Y's exact-match bar in the file, seven history designs that put the Close Support Gun on a plain chassis failed to load with "The equipment category is not allowed" (T-28, T-35A, 2C, Type 89 I-Go three times, Type 91). The game enforces the exact-match bar on plain designs. This is the case that the rename step (Task 8C) and check 14 exist for. The errors disappear when the test line is removed. Other results: both buttons work, the line's efficiency tooltip shows no conversion entry, and the line's efficiency kept growing while it converted. Fighter and other lines show no button.

### 13.7 Files that may change (adds to 6.6.1)
13.7.1 The design files that the rename plan names, under `history/countries`, `common/ai_equipment`, `common/national_focus`, `common/special_projects` and `common/decisions`. The rename plan lists each path. Every other file stays off limits, `common/defines` included.

### 13.8 Light-hull tungsten (D19)
13.8.1 Adam's words (2026-12-02): "make it so 1918 and 1936 light tank casemate and opentop only reduces tungsten cost by 2 (-2)". He answered "1 A" to the question which hulls, and "2 A" to the question which reading.
13.8.2 Hulls (1 A): `light_tank_chassis_1934` (price 4.0) and `light_tank_chassis_1936` (price 4.5), with their role copies. The vanilla hulls `light_tank_chassis_0` to `_3` are not meant. They stay untouched (D13).
13.8.3 Reading (2 A): the tungsten cut becomes 2 instead of 3. The steel and tank production cuts stay as the original.
13.8.4 Today (measured, dataset and `00_tank_modules.txt` lines 272 and 360): the light casemate cuts steel 2, tungsten 3 and tank production 2. The light open-top cuts steel 3, tungsten 3 and tank production 2. Each of the two hulls costs tungsten 2 itself.
13.8.5 Rule. The clones of `tank_light_casemate_turret` and of `tank_light_opentop_turret` for prices 4.0 and 4.5 carry `tungsten = -2`. No other chassis that can mount those parts costs 4.0 or 4.5 (measured), so the two clones serve only these two hulls.
13.8.6 Consequence for the clone plan. The 4.0 band can no longer keep the original name, so it gets a clone (`_p40`). Each of the two parts then has eight clones, and the plan has 59 clones and 17 originals. The originals keep serving the legacy hulls and `amphibious_tank_chassis_1`, which stay untouched. `light_tank_chassis_1934` says `module_slots = inherit`, so it needs an explicit block (five such blocks, not four).
13.8.7 Effect (worked out, static): no refit price changes, because only resources move. Chassis tungsten 2 and housing −2 cancel exactly. The third tungsten point no longer offsets another part's tungsten. Whether the game sums every part's tungsten before it floors the total at 0 is assumed (nobody checked). Adam's view of the resource list of a tank destroyer on the 1934 hull decides.

### 13.9 Tick offset (D20)
13.9.1 Adam's words (2026-12-02): added armor and engine ticks shall cost more in a refit than in a new tank. He was "willing to change anything". He chose "F=2" to test it. After the live test he wrote "seems like total victory". Then he asked "can we make it 3 times more expensive ?", so the factor F is 3.
13.9.2 The edit. Claude applied it by hand in `land_upgrades.txt` on 2026-12-02, not committed (measured, git diff). The original bytes, the F=2 bytes and an undo note sit in `hoi4-mod-backups/tank_conversion/tick_offset_test/`. F=3 file sha256: `25bee5fd64530c94a5451cb02f0a9dc097e701030b60d6f70a3538739557407a`.

| Upgrade | `add_stats` `build_cost_ic` per level | New `add_average_stats` `build_cost_ic` per level |
|---|---|---|
| `tank_nsb_engine_upgrade` | 0.1 → 0.3 | −0.4 |
| `tank_nsb_armor_upgrade` | 0.25 → 0.75 | −1.0 |

13.9.3 How it works (worked out, static; three reviewers found no break). A design's price adds the flat part and the averaged sum divided by a count. The count is the number of upgrades in the design's list that carry an averaged price. Every tank design lists both upgrades, so the count is 2. A new build therefore pays 0.3 − 0.4/2 = 0.1 per engine level and 0.75 − 1.0/2 = 0.25 per armor level, as before. A refit reads only the flat part. An added level therefore costs 0.3 or 0.75, three times the new-build price. The general rule: for factor F and new-build level price p, the flat part is F·p and the averaged part is −2(F−1)·p.
13.9.4 Live result of the F=2 test (Adam, 2026-12-02, MFU-Updated, measured from his screenshots). F=2 used 0.2 / −0.2 and 0.5 / −0.5. The F=3 values are not yet tested live.
- The designer adds 0.1 per engine level and 0.25 per armor level.
- The level tooltip reads "Production Cost: 0.20, -0.20 (averaged)".
- Panzer III Ausf.H to Jagdpanzer III with the Step 0 line: the line shows 9.99 IC. The formula gives 10.00.
- Panzer II Ausf.a to a Marder at equal levels: conversion 15.90, new 15.80. The formula gives the same two numbers. This is the first live match of the refit formula.
- A Marder refit with added levels showed 23.00. The old level price cannot reach that. Adam's levels differed from the planned +10/+10.

13.9.5 Conditions. The static check guards all three:
- Every tank chassis upgrade list holds both upgrades.
- No tank part, chassis or other tank upgrade gets an averaged build price.
- The values stay exact to five decimals.

13.9.6 Effects (worked out, static):
- The new-build price of every design stays.
- Printing can only fall, because refit prices only rise.
- Lowering levels stays free.
- Moving levels from engine to armor in one refit pays three times for the raised side.
- The designer tooltip shows two price lines per level.

13.9.7 Tools. The dataset builder adds the averaged part to each design's price. The calculator keeps the new-build level price (0.1 and 0.25). It uses the flat part for levels added in a refit (0.3 and 0.75). Both read the file, so a snapshot taken before D20 still gives the old numbers.
13.9.8 MFU-Updated only (D12). Hearts of Oak 2 - Updated stays untouched.

## Appendix A. Definitions (alphabetical)
- **Assault gun**: a tank on a rocket-role chassis in this mod. It mounts a casemate.
- **Casemate**: a fixed gun housing on a tank chassis. Tank destroyers and assault guns use it.
- **Clone**: a copy of a housing part with its own category and discount.
- **Conversion**: turning a stockpiled tank into another design of the same chassis.
- **Fee**: B in 4.1, 2.2 × the chassis price.
- **Gun copy**: a copy of a swappable gun with its own category and a negative swap price, offered on plain turreted designs only (13.2).
- **One each**: plain turreted designs list only the copy of a gun, and variant designs list only the original (D15b).
- **Shared copy**: a gun copy that serves several chassis with different prices, set to the cheapest price (13.2.3).
- **Housing part**: a casemate or open-top part, or the archer mount.
- **IC**: industry cost, the production price of equipment.
- **Kept share**: the part of the fee still paid after the discount, as a fraction of the chassis price.
- **Margin**: the new variant's price minus the shell's price minus the conversion price. Positive means printing.
- **Open-top**: an open fixed gun housing, used by tank destroyers and SPAA.
- **Override clone**: a housing clone whose resource line differs from the original (D19, 13.8).
- **Role**: the variant type of a chassis: plain, tank destroyer, artillery, rocket, anti-air, flame, amphibious.
- **Shell**: a cheap tank built only to be converted.
- **Tank printing**: building a shell and converting it so that the total costs less than a new build.
- **Tick offset**: the D20 edit that triples the refit price of added upgrade levels and keeps new-build prices (13.9).
- **Upgrade level (tick)**: one armor or engine step in the tank designer.

## Appendix B. Acronyms
- **AI**: artificial intelligence.
- **CRLF**: carriage return and line feed, the Windows line ending.
- **FCM**: Forges et Chantiers de la Méditerranée, the French design company in the mod.
- **HV**: high velocity.
- **IC**: industry cost.
- **SPAA**: self-propelled anti-aircraft gun.
- **SPG**: self-propelled gun.
- **TD**: tank destroyer.
