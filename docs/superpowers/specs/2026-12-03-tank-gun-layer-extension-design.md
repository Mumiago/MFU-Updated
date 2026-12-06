# Tank gun-layer extension: six-gun copies and four-man turret copies — design

**Purpose.** This design removes the repeated gun-group titles that a plain tank's main-gun picker shows today.
It does so by Adam's decisions A ("with project") and B ("turret copies") of 2026-12-03.
**Applies to.** The person who builds the change in the MFU-Updated mod, and Adam, who approves it and runs the live checks.
Hearts of Oak 2 - Updated stays untouched (conversion D12).
**Relies on.** The conversion design ([2026-12-01-tank-conversion-discount-design.md](2026-12-01-tank-conversion-discount-design.md)), chapter 13.2 above all.
It also relies on the fee design ([2026-12-02-tank-special-module-fees-design.md](2026-12-02-tank-special-module-fees-design.md)) and the core-fee design ([2026-12-03-tank-refit-core-fees-spaa-design.md](2026-12-03-tank-refit-core-fees-spaa-design.md)).
Its numbers come from the extension model of 2026-12-03 and its four checked lanes (model, printing, headers, build).
The model sits in the session scratch folder `q41/ext/model/` (`EXT.md`, `ext.json`), which a cleanup can wipe.

**Status.** Draft for Adam's approval. Nothing in it is built.

Fact labels: **measured** means a script or a file showed it. **Worked out** means code reading or the calculator, with no game run. **Assumed** means nobody checked.
No number in this document comes from the game, except Adam's own live sighting in 1.1.
Every price is worked out with the calculator at country bonus 0, unless the row says otherwise.
Choices marked "(my call)" are the designer's. Adam may overrule each one.

## 1. Intent and why

1.1 Adam's live sighting (2026-12-03): on a plain Tiger hull with the four-man turret, the main-gun picker repeated its titles.
- "Small Armaments" showed twice, "Medium Armaments" twice and "Heavy Armaments" three times.
- The Tiger hull is `heavy_tank_chassis_1942`; the four-man turret is `tank_heavy_four_man_tank_turret`.
1.2 A group is one part category in the picker, shown under its category title.
1.3 Two causes give the repeats (worked out on the installed dataset `after.json`).
1.3.1 Cause 1: six main guns stayed outside the gun layer (conversion spec 13.2.12 and 13.2.13).
- They are both auto cannons, the super heavy cannon and the three smoothbores.
- They stay legal on plain tanks, so their original family group stays listed and non-empty.
- That group sits next to the copy group of the same family, under the same title.
1.3.2 Cause 2: the four-man turret grants one shared gun copy per family, priced for 19.0 IC hulls (`_p190`).
- On 22 hulls that also list the family, this adds a third group of that family.
1.4 Counts today, plain designs on the 74 reachable hulls (worked out, `after.json`, if empty groups hide):

| Groups of one family per hull, turret and family | Count |
|---|---|
| One group | 55 |
| Two groups | 777 |
| Three groups | 37 |
| Total combinations | 869 |

1.5 Adam's decision, verbatim: "A with project, B turret copies".
1.5.1 A, "with project": all six guns get copies and plain bars, as the 16 gun-layer guns have.
1.5.2 The smoothbore copies join the special project's unlock list (`sp_land_smoothbore`).
1.5.3 B, "turret copies": one copy of the four-man turret per hull price.
1.5.4 Each turret copy grants only its own hull's exact gun copies.

## 2. Goals, non-goals, anti-goals

### 2.1 Goals
2.1.1 A plain tank's main-gun picker shall show each gun family once, if the designer hides groups with no usable gun.
2.1.2 If the designer shows such groups, a text fallback shall make a family's two groups read differently (5.3).
2.1.3 A swap away from one of the six guns shall get the target copy's discount, as gun-layer guns do.
2.1.4 Every four-man hull shall get its own exact gun discount, not the smaller shared one.
2.1.5 No refit route shall print at country bonus 0.
2.1.6 The M3 Lee hand edit shall move into the build tool, so the package check shows every row green.

### 2.2 Non-goals
2.2.1 Swaps into five of the six guns stay at full price. They hold no same-family entry (conversion spec 13.2.2).
2.2.2 Variant pickers (tank destroyer and the others) may keep an empty copy group per family, if groups show.
2.2.3 Three design-company gun categories share the titles "Small Armaments" and "Medium Armaments" (7.1.4). That repeat predates the package.
2.2.4 Howitzer copies stay a later task (conversion D18).
2.2.5 Cross-family gun swaps stay undiscounted (D7).
2.2.6 Old saves need not work. A new game is needed, as for the gun layer.

### 2.3 Anti-goals
2.3.1 Any change to a new tank's build price or resources.
2.3.2 Any premade design or AI tank template that becomes invalid.
2.3.3 Any plain hull and turret pair left with no gun.
2.3.4 Any variant role that loses a gun.
2.3.5 Any new printing route.
2.3.6 Any edit to `land_projects.txt` outside the smoothbore project's unlock block.

## 3. Decisions by Adam

3.1 This design builds on these decisions:

| # | Decision | Adam's words | Date |
|---|---|---|---|
| A | Copies for all six guns; the smoothbore copies join the `sp_land_smoothbore` unlock list | "A with project" | 2026-12-03 |
| B | One four-man turret copy per hull price, each granting its hull's exact gun copies | "B turret copies" | 2026-12-03 |
| D15, D15b | Gun copies on plain turreted tanks, "one each" | "option E", "one each" | 2026-12-02 |
| D1 | Removal fee 100 IC on the 32 core parts | "flat100" | 2026-12-03 |
| D2 | The same fee on every housing part and housing clone | "variant fee" | 2026-12-03 |
| D3 | Option A with A-ext: anti-air-only copies of each plain turret per price band | "A" | 2026-12-03 |
| D4 | Country bonuses cover variants | "everything already applies to variants as well" | 2026-12-03 |
| D5 | The `SOV_tankograd` spirit stays unused | "no it shouldnt its just some unsused legacy code" | 2026-12-03 |
| D6 | A "do not refit" warning line on core parts | "yes" | 2026-12-03 |
| D7 | Cross-family gun swaps stay undiscounted | "leave" | 2026-12-03 |

3.2 Adam's standing rules for every refit layer:
- 3.2.1 New-build prices and resources never change.
- 3.2.2 Every premade design and every AI template stays valid.
- 3.2.3 "forced removals pay".
- 3.2.4 An SPAA going back to a tank with the same turret pays no turret fee.
3.3 Decision A lifts the ban on `land_projects.txt` (conversion spec 13.2.12) for one edit only.
3.3.1 That edit is the smoothbore project's unlock block. Every other byte of the file stays.
3.4 D1 to D7 are designed but not built. Chapter 6.3 says how B fits them.

## 4. Engine facts and the open live fact

### 4.1 Known facts
4.1.1 A variant design sees a gun only when the role matches the gun's tag (measured live, conversion spec 13.6.4).
4.1.2 A plain design sees every gun that its hull and turret allow (measured live, same run).
4.1.3 The game enforces `forbid_equipment_type_exact_match = armor` on plain designs (measured, `error.log`, conversion spec 13.6.5).
4.1.4 A category that the hull lists and the turret also grants shows as one group (worked out from Adam's count).
- The Tiger hull lists `tank_heavy_main_armament` and `_p268` (measured, `tank_chassis.txt` lines 8113 to 8122).
- The four-man turret grants `tank_heavy_main_armament` and `_p190` (measured, `00_tank_modules.txt` lines 2636 to 2650).
- That gives three heavy categories. Adam counted three "Heavy Armaments" groups. Without merging he would have seen four.
- This rests on one sighting, so it stays a working reading, not a proof.
4.1.5 The refit price follows conversion spec 4.1 to 4.5 (worked out, static).
4.1.6 A refit price depends only on the source and the target design.
4.1.7 So a refit chain's margin is the sum of its steps' margins (worked out).

### 4.2 The open live fact
4.2.1 Nobody knows whether the designer hides a group whose parts are all unusable for the design.
4.2.2 Hide reading: such a group is hidden. Show reading: every listed group shows.
4.2.3 The design reaches goal 2.1.1 under the hide reading.
4.2.4 Under the show reading, chapter 5.3 gives the fallback.

### 4.3 The check Adam runs
4.3.1 Both looks work in Adam's current game. No build is needed.
4.3.2 Look 1 (Adam's plan): design a tank destroyer on the Tiger hull and open its main-gun picker.
- Today that hull lists the original heavy family and its `_p268` copy category.
- Copies forbid tank destroyers, so the copy group holds no usable gun (worked out).
- One "Heavy Armaments" title: groups barred by a `forbid_equipment_type` block hide. Two titles: they show.
- Expect "Small Armaments" to be absent (hide) or to show twice (show). Small guns carry the rocket tag (worked out).
4.3.3 Look 2 (headers lane advice): open the turret picker of a plain tank on the Tiger hull.
- That hull lists the groups "Improved Casemate" and "Improved Open Top Superstructure" (measured, loc lines 182 and 186).
- Every part in them carries the exact-match bar on plain tanks (worked out, all 74 hulls).
- If those groups do not show, exact-match-barred groups hide. The build puts that same bar on the six originals.
- Adam should look at a hull whose casemate he has researched.
- For Germany the Tiger hull qualifies: German start technologies unlock its housing parts (measured, headers skeptic, `after.json`).
4.3.4 Look 2 tests the plain case directly. Look 1 tests the bar on copies, which matters for variant pickers.
4.3.5 Assumed (nobody checked): the gun picker hides or shows groups the same way the turret picker does.
4.3.6 One question needs no look: had Adam finished the smoothbore project when he saw the repeats?
- On the Tiger hull the original Medium and Heavy groups hold only the smoothbores (worked out, `after.json`).
- If the project was not done, a group with only locked parts still showed.
- That answer would not settle barred groups, which differ from locked ones.
4.3.7 What each outcome means:

| Look 1: "Heavy Armaments" on the tank destroyer | Look 2: casemate groups on a plain tank | Meaning | Action |
|---|---|---|---|
| Once | Absent | Both bars hide | Build as designed. Plain pickers show each family once. |
| Twice | Present | Both bars show | Build, then apply the text fallback (5.3). |
| Once | Present | The exact-match bar shows | Plain pickers keep two groups per family. Apply the text fallback. |
| Twice | Absent | The exact-match bar hides | Plain pickers are fine. Variant pickers keep today's empty copy groups. The fallback is optional. |

## 5. Approaches considered

5.1 The six guns:

| Approach | Result | Picked |
|---|---|---|
| Copies, with the special-project edit | Every doubled group goes, except the four-man turret's | **Yes (A)** |
| Copies, without the project | The smoothbore groups return doubled once the project is done | No |
| A different title only | Text only; the repeats stay but read differently | No |
| Accept | No change | No |

5.2 The four-man turret:

| Approach | Result | Picked |
|---|---|---|
| Turret copies per hull price | Exact discounts and one group per family; the bigger build; needs a printing check | **Yes (B)** |
| Title only, for example "Heavy Armaments (four-man turret)" | Text only; three groups stay on 22 hulls | No |
| Accept | No change | No |

5.3 Fallback if the designer shows empty groups (4.3.7). All text fallbacks change no price, because titles are not in the formula (worked out).

| Fallback | What it does | Cost | Verdict |
|---|---|---|---|
| F-t2: retitle the 5 original family titles, for example "Heavy Armaments (variants)" | Plain tanks see the usable copy group under the familiar title | 5 text keys; 4 in `tank_modules_l_english.yml`, 1 in `equipment_l_english.yml` line 7575 | Recommended (my call); wording is Adam's |
| F-t: retitle the 92 copy-category titles, for example "Heavy Armaments (refit)" | Plain tanks see the usable group under the odd title | 92 text keys, all in the tool's text file | Second choice |
| F-c: a category bar (`forbid_equipment_type_exact_match_for_category`) on the 29 plain turrets | Changes no legality; may hide the original groups | The key exists in vanilla (measured by the headers lane, vanilla `00_tank_modules.txt` lines 374 to 378); the tools do not read it | Only after its own live look |
| F-s: drop the original families from hull lists and let housing parts grant them | Fixes only plain pickers | Flame and amphibious designs lose guns: 324 rows each lose one, 255 keep none; the premade OT-26 breaks | No |
| Flame and amphibious turret copies per band | Lets plain turrets stop granting originals | About 150 more parts with fees and twin entries | No |
| Accept | Two groups per family on plain pickers | None | Adam's call |

5.3.1 The original family titles sit in `tank_modules_l_english.yml` lines 20, 57, 79 and 83 (measured).
5.3.2 The very heavy title ("Very Heavy Armament") sits in `equipment_l_english.yml` line 7575 (measured).
5.3.3 That file is outside the tool's allowed paths. F-t2 needs Adam's yes for that one key.
5.3.4 No original family keeps a plain-legal gun after A and B (worked out, `ext.json`).
5.3.5 So F-t2's "(variants)" label never sits on a group that plain tanks use.

## 6. Design

### 6.1 Part A: copies of the six guns

6.1.1 The six guns (worked out, `ext.json`):

| Gun | Family (category) | Why the gun layer left it out | Copies | Unlocked by |
|---|---|---|---|---|
| Auto cannon (`tank_auto_cannon`) | `tank_small_main_armament` | No same-family entry | 36 | Technologies |
| Auto cannon 2 (`tank_auto_cannon_2`) | `tank_small_main_armament` | No same-family entry | 36 | Technologies |
| Super heavy cannon (`tank_super_heavy_cannon`) | `tank_very_heavy_main_armament` | No entry at all | 14 | Technologies |
| Light smoothbore (`light_smoothbore_cannon`) | `tank_medium_main_armament_mid` | Its entry names the heavy family | 3 | Special project |
| Medium smoothbore (`medium_smoothbore_cannon`) | `tank_medium_main_armament` | Its entry names the heavy family | 21 | Special project |
| Heavy smoothbore (`heavy_smoothbore_cannon`) | `tank_heavy_main_armament` | Special-project unlock (13.2.12) | 18 | Special project |

6.1.2 The copy rule in `tc_guns.py` replaces "swappable" for the copy plan. A gun gets copies when all five points hold:
- It can sit in `main_armament_slot` of a plain turreted design.
- Its name does not start with `lc_`.
- It is legal on a plain tank today.
- It is defined in `00_tank_modules.txt`.
- It unlocks through the tool's technology files, the allowlisted project, or both.
6.1.3 The definition-file point keeps out the three design-company guns (`oak_vickers_6pdr`, `oak_vickers_75mm`, `oak_alkett_stuh42`).
- Without it, the build lane's prototype failed on them (measured, build lane).
6.1.4 `swappable_guns` stays as it is, for the tests.
6.1.5 Each copy follows conversion spec 13.2.2:
- Name `<gun>_p<price in tenths>`, category `<family>_p<price in tenths>`.
- Stats, build price, resources, grants and text equal the original.
- One forbid block bars every non-plain type: `forbid_equipment_type = { amphibious anti_air anti_tank artillery flame rocket }`.
- The builder reads that type list from the dataset.
6.1.6 Parents. A copy's parent is the parent gun's copy at the same price.
- Auto cannon 2 and the medium and heavy smoothbores have parents.
- This restores "Upgrade All Modules" for the two smoothbores (conversion spec 13.2.13).
6.1.7 Bars. Each of the six originals gets `forbid_equipment_type_exact_match = armor`, one line.
6.1.8 Entry rule E1 (model lane's call; open for Adam in 10.2). A copy mirrors its original's entries this way:
- An entry of the gun's own family becomes `module_category = <copy category>` at K − d.
- An entry of another family that has copies stays. It also goes to that family's copy categories offered next to the copy.
- Such a mirrored entry keeps the original price (D7).
- An entry of a family without copies stays as it is.

| Gun | Original entries | What a copy gets |
|---|---|---|
| Auto cannon, auto cannon 2 | Anti-air family at 2 | The same entry; no anti-air gun copies exist |
| Super heavy cannon | None | None |
| Light smoothbore | Heavy family at 9 | The same entry; no heavy copy sits next to it |
| Medium smoothbore | Heavy family at 9 | The same entry, plus the heavy copy category at 9 where offered: 40 entries, 19 of them mirrored |
| Heavy smoothbore | Heavy family at 9 | Copy category at 9 − d, for example −12.5 at 12.7 and −36.5 at 26.8 |

6.1.9 E0, the alternative, adds no mirrored entries. Chapter 7.4 prices the difference.
6.1.10 Exactness follows conversion spec 13.2.3.
- A hull that lists the family gets an exact copy.
- A family that a four-man turret copy grants counts as exact too (6.2).
- A hull that gets the family only through another turret shares one copy at the cheapest price.
6.1.11 Technology unlocks. Every technology that unlocks an original also unlocks all its copies (conversion spec 12.4).
- Sites: `Tank_modules.txt` lines 149, 181 and 801, and `NSB_GER_armor.txt` line 413 (measured).
6.1.12 Special-project unlocks ("with project"):
- The 42 smoothbore copies join the `enable_equipment_modules` block of `sp_land_smoothbore`.
- The project starts at `land_projects.txt` line 236; the three original names sit on lines 278 to 280 (measured).
- No other block of that file changes.
6.1.13 The new tool function edits only that block. The reason: `tc_techs.add_unlocks` refuses braces inside a block.
- Other blocks in the file hold `limit = {` sub-blocks, at lines 41 and 1012 (measured, build lane).
6.1.14 The allowlist lives in `tc_paths.py`:
- `SPECIAL_PROJECT_FILE = common/special_projects/projects/land_projects.txt`.
- `SPECIAL_PROJECT_UNLOCKS = {sp_land_smoothbore: (light, medium, heavy smoothbore)}`.
- The file joins `ALLOWED_PATHS`. The manifest then backs it up and reverts it, with no new revert code.
6.1.15 Every copy takes its original's availability per country.
6.1.16 Design renames for A: 10 gun slots move to the copy that their hull and turret offer.
- Auto cannon: AMR 35, Panzer II Ausf.a (German history, both Spanish histories, Spanish focus), Type 92, Toldi I, L6/40.
- Auto cannon 2: T-60, and the Panzer II in the Chinese Nationalist focus.
6.1.17 Four already-illegal designs keep their originals, as in the gun layer.
- They are M11/39, M24 Chaffee, Maresal and the USA AI basic medium improved template.

### 6.2 Part B: copies of the four-man turret

6.2.1 The four-man turret sits on 29 plain hulls at 14 prices (worked out):

| Band (hull price, IC) | Hulls |
|---|---|
| 19.0 | heavy 1934 |
| 20.0 | heavy 1936 |
| 23.5 | heavy 1939, 1939_b |
| 24.4 | heavy 1940, 1940_b, 1940_c |
| 25.7 | heavy 1941 |
| 26.8 | heavy 1942, 1942_b to 1942_e |
| 27.8 | heavy 1943, 1943_b |
| 29.0 | heavy 1944, 1944_b, 1944_c |
| 30.0 | heavy 1945, 1945_b to 1945_d |
| 31.0 | super heavy 1934 |
| 34.8 | super heavy 1940 |
| 36.6 | super heavy 1941 |
| 37.7 | super heavy 1942, 1942_b |
| 39.8 | super heavy 1944, 1944_b |

6.2.2 Each band gets one turret copy, `tank_heavy_four_man_tank_turret_p<band>`.
6.2.3 Each copy sits in its own category, `tank_heavy_four_man_turret_p<band>_type`.
6.2.4 The category title is "Four Man Turret", the part's own name (loc line 262, measured). Open for Adam (10.2).
- The reason: the turret picker then shows no second "Heavy Turret Type" group.
6.2.5 A copy equals the original in stats, price, resources and non-gun grants. It differs in four ways:
- Its gun grant is its band's very heavy and heavy copy categories only.
- One forbid block bars every non-plain type.
- It holds a twin entry `module = tank_heavy_four_man_tank_turret` at 0.
- It gets the D1 fee and a rule-(e) entry only when the joint layer is built (6.3).
6.2.6 Hull lists. Each of the 29 hull blocks adds its band's category to `turret_type_slot`. Role copies follow.
- A hull block that inherits its slots gets an explicit block through `tc_chassis.explicit_slots`.
- In the pristine files, 5 of the 29 hulls inherit (worked out, build lane).
6.2.7 The original turret changes in three ways:
- It gets `forbid_equipment_type_exact_match = armor`.
- Its gun grant drops `tank_very_heavy_main_armament_p190` and `tank_heavy_main_armament_p190`.
- It gains 14 twin entries, `module = <copy>` at 0.
6.2.8 The original keeps its grant of the two original families. Flame and amphibious designs still use it.
6.2.9 Why twin entries: flame and amphibious designs must use the original turret.
- Without them, a flame tank going back to plain would pay the turret's price, and later its 100 IC fee.
6.2.10 Housing entries. Each housing part that fits a four-man hull gains one entry:
- `module_category = <four-man copy category>` at the part's own −d.
- That is 28 entries, 2 per band. A four-man tank so keeps its tank-destroyer discount.
- The reason: the old housing entries name `tank_heavy_turret_type`, which the copies leave.
6.2.11 Part B needs 18 more copies of gun-layer guns, in 8 new categories:
- Heavy family: bands 20.0 and 23.5.
- Very heavy family: bands 20.0, 23.5, 24.4, 25.7, 26.8 and 31.0.
6.2.12 The p244 overlap. At 24.4, the four-man copy and the heavy advanced three-man turret grant the same heavy category.
- Its four guns are the heavy smoothbore, heavy cannon, heavy cannon 2 and heavy close support gun.
- The tool's clash check shall allow a key that is both four-man-granted and shared.
- It shall still refuse a key that is both hull-exact and shared.
6.2.13 Leak guard (build skeptic finding). A four-man-granted copy category shall never enter a hull's main-gun list.
- Today `tc_gunmods.transform_gun_chassis` writes every non-shared copy category into the lists of its hulls (measured, code).
- If four-man keys entered `c.chassis`, 21 categories would leak into hull lists.
- That would open 66 new plain pairs with 219 gun offers (worked out, build skeptic).
- Example: heavy guns in a two-man turret.
- The printing search never priced those offers, and `ext.json` holds none of them.
- So `_targets` or `transform_gun_chassis` shall skip four-man-granted keys, and a check row shall guard it (9.3).
6.2.14 Design renames for B: 7 turret slots move to their band's copy.
- ARL 44 (26.8); FCM F1 and Panzer VII Löwe (37.7); E-100 (39.8); KV-5 (36.6); M29 Heavy and the USA AI heavy template (29.0).
6.2.15 The USA AI template also names the turret in its allowed-parts list (`USA_tank.txt` line 226, measured).
- That token shall become `tank_heavy_four_man_tank_turret_p290` with the template.
6.2.16 Every technology that unlocks the original also unlocks the 14 copies.
- Seven country files do: BUL, GER, HUN, ITA, ROM, SLO and USA (worked out, build lane).
- Other countries get no four-man turret, as today.
6.2.17 Each copy and band category gets a sprite, copied from the original's and from `GFX_EMI_tank_heavy_turret_type`.

### 6.3 Fit with the joint layer (D1 to D3)
6.3.1 Build order (my call): this extension goes into the package tool first. The joint layer comes after it.
- The reason: the joint layer is not built yet. Built first, it would have to be reverted to change the package.
- This matches core-fee spec 5.10.3 ("whichever design is built second shall add them").
- It changes the order in core-fee spec 5.1.4, which listed this extension as a later layer.
6.3.2 The joint layer, built second, shall add these links:

| Link | What the joint layer does |
|---|---|
| J1 | The D1 list grows by the 14 turret copies: 32 to 46 core parts, each with `dismantle_cost_ic = 100` |
| J2 | The anti-air copies of the four-man turret drop the twin entries and keep one exact-match bar |
| J3 | Each anti-air copy gains `module = <its band's four-man copy>` at −d |
| J4 | Each four-man copy gains `module = <its band's anti-air copy>` at 0 (rule (e)) |
| J5 | The anti-air copies' grants follow the original's new grant |
| J6 | Unlocks of the two layers stay independent |
| J7 | The D6 warning lines go on the 14 copy descriptions |

6.3.3 The original four-man turret keeps its own D1 fee and its rule-(e) entries.
6.3.4 A-ext needs no change. It names the anti-air band categories, which hold the four-man anti-air copies.
6.3.5 D2 needs no change. The 28 new housing entries absorb no housing removal.
6.3.6 Interim state: between the two builds, the turret copies carry no fee, like the original today.
- That state is the package plus A and B. Chapter 9.4 searches it before apply.

### 6.4 The M3 Lee fold-in
6.4.1 Today `tc_techs.patch_designs` makes the M3 Lee a casemate tank destroyer (measured, code).
6.4.2 Adam's layout sits on top as a hand edit (`m3lee_plain.py`, backup folder `m3lee_plain_2026-12-03`).
6.4.3 The live block (measured, `NSB_USA_armor.txt` lines 688 to 705) differs from the pristine block in five values:

| Value | Pristine | Live |
|---|---|---|
| `type` | `medium_tank_destroyer_chassis_1940` | `medium_tank_chassis_1940` |
| `main_armament_slot` | `tank_medium_cannon_2` | `tank_small_cannon_p115` |
| `turret_type_slot` | `tank_medium_casemate_turret_early` | `tank_medium_three_man_tank_turret` |
| `special_type_slot_1` | `secondary_turret_small_cannon` | `secondary_cannon_support_cannon` |
| `special_type_slot_2` | `secondary_turret_hmg` | `additional_machine_guns` |

6.4.4 `patch_designs` shall write these five values. The output shall equal the live block byte for byte.
6.4.5 The gun comes from the plan: `gplan.copy_for('tank_small_cannon', 'medium_tank_chassis_1940', 'tank_medium_three_man_tank_turret')`.
- Under `--no-guns` it falls back to the original gun.
6.4.6 A new constant `M3_KEY_MOVE` records the move, so the check row "design keys" accepts it.
6.4.7 After the fold-in, `tc_check.py` shall show every row green.
6.4.8 Today it shows 21 of 23 (measured on the first edit version; core-fee spec 5.9.7).
6.4.9 The datasets `after.json`, `joint.json` and `ext.json` still hold `secondary_turret_hmg` in slot 2 (measured, two lanes).
- So any price that uses the M3 Lee needs a dataset rebuilt from the built files.
6.4.10 This fold-in also meets core-fee spec 5.9.10. The joint build then needs no M3 Lee step.

### 6.5 Tool changes
6.5.1 Eight existing modules change, one module is new, and the check changes (build lane inventory):

| Module | Change |
|---|---|
| `tc_paths.py` | Special-project allowlist (6.1.14) |
| `tc_guns.py` | New copy rule (6.1.2); `GunCopy.k10` optional; new fields `entries` (E1) and `granted_by` (turret copy); `build_gun_plan(ds, housing, tplan)`; p244 overlap allowed; `Rename` gains a turret field |
| `tc_gunmods.py` | `_entry` writes every E1 entry; `_targets` skips turret copies and four-man keys (6.2.13); the gun stage runs before the turret stage |
| `tc_turrets.py` (new) | `TurretCopy`, `TurretPlan`, `build_turret_plan(ds)`, `transform_turret_modules`, `transform_turret_chassis`, unlocks and sources for the model |
| `tc_model.py` | `build_plan(ds, extra_sources)` adds each band's four-man category to the sources of the 28 housing variants |
| `tc_techs.py` | `patch_designs(rel, text, plan, gplan)` with the M3 Lee values (6.4); `M3_KEY_MOVE`; `transform_project_unlocks` for one project block |
| `tc_designs.py` | Renames turret slots (7 designs) and the AI allowed-parts token |
| `tc_assets.py` | `transform_turret_gfx`, `transform_turret_loc` |
| `tc_apply.py` | Plan order: turret plan, housing plan, gun plan. File order in 6.7. New stat keys. Reports AI leftovers naming the original turret |
| `tc_check.py` | Changed and new rows (9.3) |

6.5.2 The gun stage shall run before the turret stage. Otherwise `refuse_present` sees the turret copies' names and stops.
6.5.3 The calculator needs no change for A or B (worked out, build lane).
- `calc/eng.py` already reads `module` entries (line 50).
- `build_dataset.py` already reads special projects (lines 266 to 277).

### 6.6 Files that may change
6.6.1 This adds to conversion spec 6.6.1 and 13.7.1:
- `common/special_projects/projects/land_projects.txt`, the `sp_land_smoothbore` unlock block only.
- Two new design paths: `common/national_focus/china_nationalist.txt` and `history/countries/SPN - Republicans.txt`.
6.6.2 The package manifest grows from 57 to 60 files (57 measured in `apply/original`; build skeptic count).
- The build lane wrote 56 to 59. That count was one short.
6.6.3 None of the three new paths has uncommitted changes, and each matches the pristine snapshot (measured, build skeptic).
6.6.4 F-t2 (5.3) would add `localisation/english/equipment_l_english.yml`, one key, only on Adam's yes.

### 6.7 Apply order
6.7.1 Steps, in order:
1. Undo the M3 Lee hand edit: `python -B C:/Users/adamg/Documents/hoi4-mod-backups/tank_conversion/m3lee_plain_2026-12-03/m3lee_plain.py undo`.
2. Revert the package: `tc_apply.py revert`.
3. Build the tool changes and tests, and show a passing run.
4. Plan: `tc_apply.py plan`.
5. Run the printing search on the dataset rebuilt from the planned files, without fees (9.4).
6. Apply.
7. Run `tc_check.py`; every row shall pass.
8. Adam runs the live checks (9.5).
9. Build the joint layer with links J1 to J7, as its own layer with its own snapshot and manifest.
6.7.2 Step 1 comes first. Revert restores only files whose hash equals the manifest's after-hash.
- `NSB_USA_armor.txt` fails that test until the hand edit is undone (measured, build skeptic).
6.7.3 The builder shall run steps 1, 2 and 6 only after Adam says no MFU-Updated game is open (my call).
- The reason: these steps rewrite files that a running game has loaded.
6.7.4 File order inside apply: modules, guns, turrets; chassis, gun chassis, turret chassis; technologies, light sites, special project, assets, designs; then the checks.

## 7. Expected results (worked out, calculator, `ext.json`)

### 7.1 Group counts
7.1.1 Plain designs, groups of one family per hull, turret and family (869 combinations on 328 hull and turret pairs):

| Reading | Today (`after.json`) | Joint (`joint.json`) | After A and B (`ext.json`) |
|---|---|---|---|
| Hide: 1 / 2 / 3 groups | 55 / 777 / 37 | 55 / 777 / 37 | 869 / 0 / 0 |
| Show: 1 / 2 / 3 groups | 55 / 777 / 37 | 55 / 777 / 37 | 76 / 793 / 0 |

7.1.2 So A and B reach one group per family only if empty groups hide.
- The headers lane's headline said "whether the designer hides empty groups or shows them". The skeptic proved that clause false.
- Example under the show reading: the Tiger hull with the 26.8 turret copy shows Small, Medium and Heavy twice each.
7.1.3 Counted by the title the player reads, three design-company categories still repeat a title:

| Reading | Today: 1 / 2 / 3 | After A and B: 1 / 2 / 3 |
|---|---|---|
| Hide, per hull, turret and title | 16 / 738 / 76 | 791 / 39 / 0 |
| Show, per hull, turret and title | not counted | 37 / 754 / 39 |

7.1.4 All 39 doubles under the hide reading come from those three categories (worked out, two lanes):

| Category | Title | Rows | Hulls |
|---|---|---|---|
| `oak_vickers_small_main_armament` | Small Armaments | 20 | medium 1936, 1946, 1946_b, 1946_c |
| `oak_vickers_medium_main_armament` | Medium Armaments | 15 | medium 1946, 1946_b, 1946_c |
| `oak_alkett_stuh_armament` | Medium Armaments | 4 | medium 1940 to 1940_d |

7.1.5 Their titles sit at `tank_modules_l_english.yml` lines 1402, 1403 and 1409 (measured).
7.1.6 They show only for countries that hold those guns (assumed: a group with no unlocked part hides).
7.1.7 They had three groups each today. A and B lower them to two.
7.1.8 Part B adds one turret group, "Four Man Turret", on the 29 four-man hulls.

### 7.2 Legality

| Check | Result | Label |
|---|---|---|
| Plain hull and turret pairs with no gun | 0 of 328 | worked out |
| Variant hull and role pairs that lose a gun | 0 of 438 | worked out |
| Plain guns offered today but not after | 0 | worked out |
| Designs illegal by the lanes' rules: today / joint / ext | 35 / 15 / 15; 0 new | worked out |
| Renamed design slots legal on `ext.json` | 17 of 17 | worked out |
| Designs that still name one of the 7 barred originals | 0 | worked out |
| Four-man hulls offering exactly their own band's copy | 29 of 29 | worked out |
| AI allowed-parts lists with an unusable entry | 4: 1 new (USA M29 token, fixed by 6.2.15), 3 older | worked out |
| Mod files naming the six guns or the four-man turret | 40 hits in 20 files | measured, grep |
| Of those hits, sites outside the plan | 0 | worked out, two lanes |

7.2.1 Part B also clears an old side effect (conversion spec 13.2.13).
- The original turret no longer grants p190 copies to the unreachable hulls priced under 19.0.
- Joint had 40 such cases on `heavy_tank_chassis_0`, `_2` and `_3`; ext has 0 (worked out, printing skeptic).

### 7.3 New-build prices and samples
7.3.1 New-build price: all 252 designs unchanged; the largest change is 0.000000000000 IC.
7.3.2 Resources: changed on 0 designs.
7.3.3 The 13 conversion samples: all unchanged, the largest change 0.000000 IC. Crusader stays at 46.26% (joint).

### 7.4 Refit prices that change, joint to ext (IC)

| Donor | Refit | Joint | Ext | Why |
|---|---|---|---|---|
| Panzer II Ausf.a | To SPAA, open-top or own turret | 5.80 | 4.80 | Its auto cannon is now a copy, so the anti-air gun's 3.5 entry no longer matches |
| Panzer II Ausf.a | To SPAA, another turret's copy | 118.40 | 117.40 | Same cause |
| Panzer II Ausf.a | To flame, and back | 10.40, 9.90 | 11.40, 10.90 | The flame tank needs the original gun (13.2.10 kind) |
| E-100 | Flame back to plain | 158.637 | 156.980 | Twin swap: the turret leaves the surcharge base |
| KV-5 | Flame back to plain | 127.283 | 126.008 | Same cause |
| M29 Heavy | Flame back to plain | 86.040 | 85.861 | Same cause |

7.4.1 Gun swaps on bare plain designs, same hull and turret, upgrade levels 0 (IC):

| Hull, turret | Swap | Joint | Ext |
|---|---|---|---|
| light 1936, one-man | auto cannon to small cannon 2 | 11.904 | 5.088 |
| light 1942, three-man | light smoothbore to medium cannon 2 | 23.328 | 9.120 |
| medium 1943, three-man | medium smoothbore to HV cannon 3 | 33.427 | 12.115 |
| heavy 1942, four-man | heavy smoothbore to heavy cannon | 62.842 | 20.602 |
| heavy 1942, four-man | heavy cannon to medium smoothbore | 61.402 | 65.242 |
| super heavy 1944, four-man | super heavy to very heavy 2 | 94.618 | 32.602 |
| super heavy 1944, four-man | very heavy to super heavy | 96.538 | 96.538 |
| super heavy 1934, four-man | very heavy to very heavy 2 | 47.904 | 28.320 |

7.4.2 Three refits get dearer under E1, by 1.0 to 3.8 IC.
- The largest is heavy cannon to medium smoothbore on heavy 1942: +3.84 IC.
- The medium smoothbore's own entry names the heavy family at 9 IC, above its 5 IC price.
- E1 carries that entry to the heavy copy category, so the swap now matches it. E0 keeps 61.402.
7.4.3 Every four-man round trip through a casemate or open-top tank costs 2.0 IC more on ext.
- Example: heavy 1934, 159.80 to 161.80 IC. It is never a shortcut.
- Likely cause: the six originals are now barred on plain tanks, so the gun is swapped both ways (assumed).

### 7.5 Decision B: the four-man discount per hull
7.5.1 The discount d is `(17 × price in tenths) // 10`, in tenths of IC (conversion spec 12.3).
7.5.2 Hulls that reach a family only through the turret rise from the shared 32.3 to their own d:

| Hull | Price | Very heavy family, d rise | Heavy family, d rise |
|---|---|---|---|
| heavy 1934 | 19.0 | 0 | 0 |
| heavy 1936 | 20.0 | +1.7 | +1.7 |
| heavy 1939 | 23.5 | +7.6 | +7.6 |
| heavy 1940 | 24.4 | +9.1 | +9.1 |
| heavy 1941 | 25.7 | +11.3 | exact already |
| heavy 1942 | 26.8 | +13.2 | exact already |
| super heavy 1934 | 31.0 | +20.4 | exact already |

7.5.3 The 22 hulls that list the family keep their best discount. Only the shared p190 group goes.
7.5.4 The dearest hull, super heavy 1934, very heavy family:
- d rises from 32.3 to 52.7 IC (+20.4).
- The fee left after the discount falls from 35.9 to 15.5 IC, which is half the hull price (conversion D3).
- The best same-family swap on a bare tank falls from 47.90 to 27.50 IC.
7.5.5 Printing check of the larger discount, gun-only swap on a plain four-man tank, highest bound U (IC):

| Hull | Very heavy, joint | Very heavy, ext | Heavy, joint | Heavy, ext |
|---|---|---|---|---|
| super heavy 1934 | −44.04 | −25.48 | unchanged | unchanged |
| heavy 1942 | −35.64 | −23.62 | unchanged | unchanged |
| heavy 1941 | −33.43 | −23.15 | unchanged | unchanged |
| heavy 1940 | −30.83 | −22.55 | −25.83 | −17.54 |
| heavy 1939 | −29.03 | −22.11 | −24.02 | −17.11 |
| heavy 1936 | −22.02 | −20.48 | −17.02 | −15.26 |
| heavy 1934 | −20.02 | −20.02 | unchanged | unchanged |

7.5.6 The printing skeptic re-derived the super heavy 1934, heavy 1942, heavy 1940 and heavy 1934 rows exactly.

### 7.6 Printing search
7.6.1 Highest bound U per class, all 36 hull signatures, every role pair, upgrade caps 20 and 0 (worked out):

| Class | Joint, max U (its exact margin) | Ext, max U (its exact margin) |
|---|---|---|
| Worst (turreted to variant) | −0.971 (−7.397), light 1934 | −0.971 (−7.397), same pair |
| GUNONLY | −2.131 (−10.611) | −1.676 (−10.156) |
| STACK | −1.932 (−4.972) | −2.091 (−5.291) |
| HOUSING | −0.971 (−7.397) | −0.971 (−7.397) |
| AACLONE | −1.378 | −1.378 |
| SIXGUN (either gun one of the six) | −0.976 (−7.402) | −1.130 (−4.330) |
| SIX_GL (six-gun part and gun-layer copy) | −1.932 (−4.972) | −1.676 (−10.156) |
| FOURMAN (any four-man part) | −7.813 (−11.013), heavy 1934 | −7.813 (−11.013) |
| ALL (every single-step refit on the hull) | −0.971 (−7.397) | −0.971 (−7.397) |
| Routes above 0 | 0 | 0 |

7.6.2 Four-man copy steps on ext, highest U (all at heavy 1934):

| Step | Max U (IC) |
|---|---|
| Copy to housing | −13.366 |
| Housing to copy | −142.588 |
| Copy to its anti-air copy | −8.573 |
| Anti-air copy to copy | −39.858 |
| Copy to original, either way (twin) | −38.948 |
| Copy to another turreted turret | −114.301 |

7.6.3 GUNONLY moves 0.455 IC closer to zero on all 36 signatures.
- The cause is the auto cannon 2 copy, now a cheap source in the small family's copy category.
- It stays 1.676 IC below zero.
7.6.4 The search's own value U bounds the exact margin from above (core-fee spec 6.8.1).
7.6.5 Correction from the printing skeptic: the search's "lean" rule is a restriction, not a superset.
- Lean rule: a special part on the source design alone is tried only when it lowers the cost percent.
- It did no harm on the 12 hulls checked without it: 0 gaps.
- Those hulls are light 1934 to 1946, amphibious 1 and medium 1934.
- A bound covers the heavy hulls. The only free percent parts are the two autoloaders (+5%, no fee).
- A source-only autoloader adds at most about 2.4 IC on the dearest hull. Every heavy hull's ALL U is −7.77 or lower.
- The other medium hulls have no stated bound yet. Chapter 9.4 closes that gap.
7.6.6 An independent hill climb never beat the lane's U on the hulls it covered (worked out, printing skeptic).
- Light 1934: −1.365. Super heavy 1934: −14.105. Heavy 1934: −8.142. Amphibious 1: −5.260.

### 7.7 Refit chains
7.7.1 A chain's margin is the sum of its steps (4.1.7). ALL max U is below zero on all 36 signatures.
7.7.2 So no chain of any length prints on one hull, at country bonus 0 (worked out, both datasets).
7.7.3 An explicit 2- and 3-step search never beat the best single step on any signature.
- Closest: −1.500 IC on light 1934. Four-man hulls: −10.00 (heavy 1934) to −20.46 (super heavy 1944).
7.7.4 Shortcut pairs (a chain cheaper than the direct refit) rise in count, for example 576 to 732 on heavy 1942.
- The largest saving per hull is the same as on joint.
- On heavy hulls, other plain turret to four-man copy to its anti-air copy is such a shortcut.
- It still pays the 100 IC turret fee; margins −126 to −151 IC. Joint has the same route through the original.

### 7.8 What the build adds (worked out, build lane on `pristine.json`, matched with `ext.json`)

| Item | Count |
|---|---|
| New gun copies | 146: auto cannons 36 + 36, super heavy 14, smoothbores 3 / 21 / 18, gun-layer guns 18 |
| Gun copy keys in all | 480, 334 of them kept unchanged |
| Keys per set (sets overlap) | 434 hull-exact, 98 four-man-granted, 13 shared; 4 both four-man-granted and shared (p244) |
| Four-man turret copies | 14 |
| New categories | 22 (8 gun, 14 four-man) |
| New plain bars | 7 (the six guns and the four-man turret) |
| New entries on the four-man family, this build | 14 twin on the original, 14 twin on the copies, 28 housing |
| New entries on the four-man family, joint build | 14 on the anti-air copies (J3), 14 rule (e) on the copies (J4) |
| Design slot renames | 17 (10 gun, 7 turret), plus 1 AI allowed-parts token |
| Technology unlock tokens | 250: `Tank_modules.txt` 104, GER 50, SLO 20, ROM 18, ITA 16, BUL 14, HUN 14, USA 14 |
| Special-project unlock lines | 42 |
| Lines added to `00_tank_modules.txt` | about 4,124 |
| Turret-slot lines in `tank_chassis.txt` | 29 |
| New text keys | 298 (160 names, 116 descriptions, 8 gun titles, 14 turret titles) |
| New sprites | 182 (160 parts, 22 categories) |
| Manifest files | 57 to 60 |

7.8.1 Four originals have no description key: the three smoothbores and `tank_heavy_close_support_gun` (measured). Their 44 copies get names only.

## 8. Risks

| Risk | Effect | Handling |
|---|---|---|
| The designer shows empty groups | Plain pickers show two groups per family | Adam's looks (4.3); text fallback (5.3) |
| A category both listed and granted shows twice | 22 hulls keep a doubled group | Rests on one sighting (4.1.4); live check 9.5.3 |
| The three design-company titles | 39 rows still repeat "Small" or "Medium Armaments" | Older than the package; retitle on Adam's yes (10.2) |
| A zero-priced exact `module =` entry on a turret is not honoured | Flame refits of four-man tanks cost more | Assumed; live check 9.5.6 |
| A turret copy in its own new category misbehaves | Four-man hulls lose the turret | Assumed; live check 9.5.4 |
| The project does not unlock parts added to its list | Smoothbore copies stay locked | Assumed; live check 9.5.5 |
| Four-man keys leak into hull lists | Unpriced heavy-gun offers on small turrets | Leak guard (6.2.13) and check row 9.3.2 |
| The interim state (no fees) | Not searched yet | Search in apply step 5 (9.4) |
| Country cost percent | U is no bound off bonus 0; light 1934 reaches −0.185 IC at −42.5%, same as joint | Bonus run before apply (9.4) |
| E1 makes 3 refits dearer | +1.0 to +3.8 IC | Adam picks E1 or E0 (10.2) |
| Panzer II flame refits | +1.0 IC each way | The 13.2.10 side effect Adam accepted |
| Four-man round trips via a housing | +2.0 IC | Accepted kind (13.2.10); never a shortcut |
| More shortcut pairs | Counts rise; largest saving unchanged | Not traced one by one; all still pay fees |
| Joint layer built without J1 | Four-man copies skip the D1 fee | Joint build checks J1 to J7 (9.3.4) |
| Research tooltips grow | More copy names per technology | Text only (conversion spec 13.2.13) |
| Stale M3 Lee in the datasets | Old prices for that design | Rebuild the dataset from built files |
| Older AI list faults | ENG heavy 1942_b names a category its hull lacks; USA basic medium improved stays invalid | Not caused here; left as they are |
| Revert or apply during a game | A loaded game reads changed files | Run only when Adam says no game is open (6.7.3) |

## 9. Verification

### 9.1 Live looks before the build
9.1.1 Adam runs Look 1 and Look 2 and answers the smoothbore question (4.3).
9.1.2 The result picks the row of table 4.3.7. No build step waits for it, except the fallback text.

### 9.2 Tests
9.2.1 Tests use stdlib `unittest` and run with `python -B` (conversion spec 12.10).
9.2.2 New file `tests/test_turrets.py` covers the turret plan, copies, twins, bars, hull lines and renames.
9.2.3 A fixture test: a gun unlocked only by a project outside the allowlist gets no copy.
9.2.4 These asserts change with the new counts (build lane list):
- `test_apply` 248, 302, 303, 313, 315, 333, 1010, 1012.
- `test_assets` 470-471, 688, 759-764; `test_check` 529, 614; `test_designs` 533, 631-632.
- `test_gunmods` 421, 485, 542, 549, 618.
- `test_guns` 32, 146, 154, 159-190, 201, 216, 354, 380-381; `test_techs` 143-157 and 403-490.
9.2.5 `test_dataset` 137 ("25 swappable") stays true.
9.2.6 The builder shall show a passing run before it says "done".

### 9.3 Static checks (`tc_check.py`)
9.3.1 Changed rows:
- "design keys" accepts `M3_KEY_MOVE`.
- Row 1 adds the four-man categories to the housing sources.
- Rows 2 and 15 also cover the special-project words and unlocks.
- Row 13 checks the E1 entries.
- Row 16 (twin copies in the picker) shall count 0 and fail otherwise.
- Row 17 also covers the four-man assets.
9.3.2 New rows:
- (a) `land_projects.txt` differs only by the 42 inserted lines, all inside the smoothbore block.
- (b) The 14 four-man copies are well formed: structure, twin entries, bar.
- (c) Each four-man hull offers only its own band's copy, and every design names that copy.
- (d) One group per family under the hide reading; the show-reading count and the title count print as information.
- (e) The M3 Lee block equals the live block byte for byte.
- (f) No plain design names a barred original of the six guns or the four-man turret.
- (g) Offer check: the plain gun names per hull and turret equal the before set, copies counted as originals.
9.3.3 Row (g) is the leak guard of 6.2.13. Row (d) cannot catch a leak.
9.3.4 The joint build's own checks shall confirm J1 to J7 (6.3.2).

### 9.4 Printing and price runs
9.4.1 Run on a dataset rebuilt from the planned files, not on `ext.json`.
9.4.2 Search the interim state: the package plus A and B, without fees.
- Use every class of table 7.6.1 and the four-man step classes of 7.6.2.
9.4.3 Cover the medium hulls above medium 1934 in one of two ways.
- Run the search without the lean rule, or print the autoloader bound per hull.
9.4.4 Run one uniform country bonus of −42.5% on the four-man and six-gun hulls (my call).
- The reason: −42.5% is Adam's Soviet stack (D5). The search value is no bound there, and light 1934 came within 0.19 IC.
- Cost: about 25 minutes of one idle-priority process (printing lane estimate).
9.4.5 Calibrate: all 252 new-build prices and resources unchanged; the 13 samples as in 7.3.
9.4.6 Repeat 9.4.2 to 9.4.5 on the joint layer once it is built.

### 9.5 In-game checks (Adam, new game, after apply)
9.5.1 `error.log` has no "equipment category is not allowed" lines and no missing part, sprite or text lines.
9.5.2 A plain heavy tank's gun picker shows one group per family (or two, if Look 2 showed groups).
9.5.3 The Tiger hull with its turret copy shows one "Heavy Armaments" group under the hide reading.
9.5.4 The turret picker of a four-man hull shows "Four Man Turret" with one copy.
9.5.5 The smoothbore project unlocks the smoothbore copies.
9.5.6 A flame tank back to plain with the same four-man turret pays no turret price.
9.5.7 A four-man tank refitted to a casemate keeps its discount.
9.5.8 The premade M3 Lee loads as a plain tank.
9.5.9 E-100 and KV-5 new-build prices are unchanged.
9.5.10 Research tooltips list the copy names as before.
9.5.11 Static numbers do not prove game behaviour. Every worked-out claim stays open until these checks pass.

## 10. Left to the builder and open for Adam

### 10.1 Left to the builder
10.1.1 Test names, the task split and the exact edit method, within chapter 6.
10.1.2 Copy and category names follow 6.1.5 and 6.2.2. The model's names are a proposal.
10.1.3 The model sits in a session scratch folder that a cleanup can wipe.
- The builder shall copy any model code it needs into `tools/tank_conversion/` before relying on it (my call).
10.1.4 No commit without Adam's word.

### 10.2 Open for Adam
10.2.1 Each question has a recommendation.
10.2.2 Approving this design approves the recommendations for Q3, Q4 and Q5.
10.2.3 Q2, Q6 and Q7 each need their own yes before the builder acts.

| # | Question | Recommendation | Why |
|---|---|---|---|
| Q1 | Look 1, Look 2 and the smoothbore question (4.3) | Run both looks in the current game | They decide whether a fallback is needed |
| Q2 | If groups show: F-t2, F-t or accept? | F-t2 (5 keys) | The usable plain group keeps its familiar title. It needs a yes for one key in `equipment_l_english.yml` |
| Q3 | Entry rule E1 or E0 for the medium smoothbore copies? | E1 | It repeats the mod's own 9 IC entry. It costs +3.84 IC on one swap kind |
| Q4 | Should swaps into five of the six guns get a discount? | No, leave full price | They hold no same-family entry (13.2.2) |
| Q5 | Title of the 14 four-man categories | "Four Man Turret" | The part's own name; no second "Heavy Turret Type" group |
| Q6 | Retitle the 3 design-company gun categories? | Yes: "Small Armaments (Vickers)", "Medium Armaments (Vickers)", "Medium Armaments (Alkett)" | Text only; removes the last 39 repeats |
| Q7 | Add the 36 oscillating anti-air copies to `sp_land_oscilating_turret` (core-fee spec 7.3.1)? | Yes, in the joint build | Same kind of edit as A; without it no SPAA can use an oscillating turret |

10.2.4 Q7 belongs to the joint layer. It sits here because it lifts the same file ban (lines 156 to 158).

## Appendix A. Definitions (alphabetical)
- **A-ext**: entries that let casemate and open-top housings accept the anti-air turret copies at the housing discount.
- **Anti-air copy**: an anti-air-only copy of a plain turret for one price band (core-fee spec 4.2).
- **Band**: one hull price, written in tenths of IC; `p268` means 26.8 IC.
- **Bound (U)**: the printing search's own value; it is at or above every exact margin at country bonus 0.
- **Copy**: a part that equals an original except its name, category, bars, entries and parent.
- **d**: the discount for a hull price, `(17 × price in tenths) // 10` in tenths of IC.
- **E1**: the entry rule of 6.1.8. **E0**: the same without mirrored entries.
- **Entry**: one `can_convert_from` line on a part; it sets the refit price from a matching old part.
- **Exact copy**: a gun copy at the hull's own price.
- **Family**: a gun category such as `tank_heavy_main_armament`, without the `_p` price suffix.
- **Group**: one category block in the designer's part picker, shown under its title.
- **Hide reading**: the reading that the designer hides a group with no usable part.
- **Housing part**: a casemate or open-top part, one of its clones, or the archer mount.
- **K**: an original's same-family swap price in its entry.
- **Leak guard**: the rule that four-man-granted gun categories never enter a hull's main-gun list (6.2.13).
- **Margin**: the target's new price minus the source's new price minus the refit price. Above 0 prints.
- **Plain design**: a tank of type `armor` only, with a turret.
- **Printing**: building a tank only to refit it, so that both together cost less than a new build.
- **Rule (e)**: the 0-priced entry on a plain turret from its own anti-air copy.
- **Shared copy**: a gun copy at the cheapest price among hulls that get the family only through a turret.
- **Show reading**: the reading that the designer shows every listed group.
- **Signature**: a set of hulls with identical slots, limits, price, type and roles; the search runs once per signature.
- **Twin entry**: a 0-priced exact entry between the four-man original and one of its copies.
- **Variant**: a design of a role other than plain, such as tank destroyer or SPAA.

## Appendix B. Acronyms
- **AI**: artificial intelligence (the computer players).
- **HV**: high velocity.
- **IC**: industry cost, the game's production price unit.
- **SPAA**: self-propelled anti-aircraft gun.
