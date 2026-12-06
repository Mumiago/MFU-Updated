# Tank Special-Part Refit Fees: Design

**Purpose.** This design sets how a refit charges extra for 17 chosen tank parts. It also sets how a stand-in "None" part fills empty special slots.
**Applies to.** The engineer who plans and builds this change, in the MFU-Updated mod only. Hearts of Oak 2 - Updated stays untouched.
**Relies on.** The tank conversion discount design ([2026-12-01-tank-conversion-discount-design.md](2026-12-01-tank-conversion-discount-design.md)) and its plan. It also relies on the read-only recon of 2026-12-02 (workflow wf_fcb3a6a7-657).

**Status.** Approved by Adam on 2026-12-02 ("yes to the fee design"). The builder check ran; its questions are answered here.

Fact labels: **measured** (a script or file showed it), **worked out** (code reading or the calculator), **assumed** (nobody checked).

## 1. What Adam wants and why

1.1 Adam wants some tank parts to be "super expensive to be swapped into or even added into empty slot".
1.2 His words: "ideally straight up impossible but thats not possible I can imagine so it just has to be very not worth it to do".
1.3 Removing such a part in a refit "must at least cost its whole price to dissaseble".
1.4 The game charges nothing extra to fill an empty slot in a refit. So no slot may stay empty.
1.5 Adam asked for "new module that will look exactly as empty slot", for special slots only.
1.6 His words: "radios can stay empty and all other module slots including sloped already have to be filled".
1.7 Adam ruled "forced removals pay". A refit whose target role bans a listed part pays its removal fee.
1.8 Adam asked for "a tiny tooltip saying it should not be reffited" on each listed part.

## 2. Goals, non-goals and anti-goals

2.1 Goals:
- 2.1.1 Adding a listed part in a refit will cost at least about twice its price.
- 2.1.2 Removing a listed part in a refit will cost its full price.
- 2.1.3 New-build prices of every tank will stay exactly as today.
- 2.1.4 Every premade design and every AI tank template will stay valid.
- 2.1.5 The stand-in part will look like an empty slot.
2.2 Non-goals:
- 2.2.1 Radio slots, land cruisers and plane special slots stay as they are.
- 2.2.2 Amphibious Drive is not listed. Adam: converting into an amphibious tank "should be impossible" anyway.
- 2.2.3 Old saves need not work. A new game is assumed.
2.3 Anti-goals (a failure even if the fees work):
- 2.3.1 Any country that cannot finish a tank design.
- 2.3.2 Any AI that stops designing tanks.
- 2.3.3 Any change to a new tank's build price or resources.

## 3. The 17 listed parts and their fees

3.1 Adam named the list. It includes Additional Machineguns: "additional machine guns, cannon, hull mounted all three of htese".
3.2 Percent-priced parts get a fixed price on a reference tank: light 20 IC, medium 40 IC, heavy 56.6 IC.
3.3 Adam set light 20 and medium 40 ("use median of 20 ic for light, 40 ic for medium"). Heavy 56.6 is my call (the median heavy premade design, measured).
3.4 Secondary-turret sizes follow the hull (measured): small on light, normal on medium, big on heavy and super-heavy.
3.5 Improved Ergonomics, Front Mounted Engine and Compact Design use the medium reference on every hull (my call).
3.6 Easy Maintenance, War Austerity Transmission and Additional Machineguns cost nothing today. Each gets a flat 2.0 removal fee (my call).
3.7 The add fee is twice the removal fee, as Adam chose setup C (section 5).
3.7.1 Compact Design is the exception: its add fee is 8.0 (Adam, "yes", 2026-12-02).
3.7.2 Reason: its -5% also cuts the refit's chassis fee. At 4.0, adding it on super-heavies cost -0.07 to 0.73 IC.
3.7.3 At 8.0, every hull pays at least 4.0 to add it (worked out, calculator, setup C).

| Part (key) | Price today (measured) | Removal fee | Add fee |
|---|---|---|---|
| Small MG turret (secondary_turret_hmg_small) | 1 IC + 7.5% | 2.5 | 5.0 |
| Small cannon turret, small (secondary_turret_small_cannon_small) | 1.5 IC + 12.5% | 4.0 | 8.0 |
| Small support gun (secondary_cannon_support_cannon_small) | 2 IC + 15% | 5.0 | 10.0 |
| MG turret (secondary_turret_hmg) | 7.5% | 3.0 | 6.0 |
| Small cannon turret (secondary_turret_small_cannon) | 12.5% | 5.0 | 10.0 |
| Hull support gun (secondary_cannon_support_cannon) | 17.5% | 7.0 | 14.0 |
| Big MG turret (secondary_turret_hmg_big) | 7.5% | 4.2 | 8.4 |
| Big small-cannon turret (secondary_turret_small_cannon_big) | 12.5% | 7.1 | 14.2 |
| Big support gun (secondary_cannon_support_cannon_big) | 17.5% | 9.9 | 19.8 |
| Improved Ergonomics (basket) | 1.5 IC + 2% | 2.3 | 4.6 |
| Coaxial Autocannon (coaxial_autocannon) | 3.5 IC | 3.5 | 7.0 |
| Supercharger (mechanical_charging) | 2 IC | 2.0 | 4.0 |
| Front Mounted Engine (frontal_engine) | 4% | 1.6 | 3.2 |
| Compact Design (compact_design) | -5% | 2.0 | 8.0 |
| Easy Maintenance (easy_maintenance) | none | 2.0 | 4.0 |
| War Austerity Transmission (austerity_powertrain) | none | 2.0 | 4.0 |
| Additional Machineguns (additional_machine_guns) | none | 2.0 | 4.0 |

3.8 Compact Design's 2.0 replaces the conversion build's 1.5 (conversion decision D6). Riveted armour keeps 1.5.

## 4. Approaches considered

4.1 **Where the change lives.**
- 4.1.1 Chosen: a separate layer, applied after the conversion build's Task 11, with its own snapshot, apply and live check.
- 4.1.2 Rejected: folding it into the conversion build. That would delay the conversion and mix two layers' errors.
4.2 **Which category the stand-in uses.**
- 4.2.1 Chosen: the existing special-part category (tank_special_module).
- 4.2.2 It is the only category every special slot allows (2472 of 2472 slot entries, measured). So no slot list changes.
- 4.2.3 Rejected: a new category. It would add a line to all 284 special-slot lists, plus a title and an icon.
4.3 **How percent-priced parts are charged (Adam chose C).**
- 4.3.1 Setup A (1× entry) let tricks cut adds to 1.1× (worked out, calculator).
- 4.3.2 Setup B (1× plus the flat part) still let tricks cut adds to 1.2×.
- 4.3.3 Setup C (2× entry) gives at least 1.9× everywhere, with no trick found.
- 4.3.4 Setup C's cost: same-hull refits reach 7.5× for turrets and 9× for the front engine.

## 5. Decisions

| # | Decision | Source |
|---|---|---|
| F1 | A stand-in part fills empty special slots; radios stay optional. | Adam: "no this new empty module only for special slots" |
| F2 | Listed parts cost 2× to add and 1× to remove in a refit. | Adam, 2026-12-02 |
| F3 | Reference prices light 20, medium 40, heavy 56.6 IC. | Adam (light, medium); my call (heavy) |
| F4 | Forced removals pay. | Adam: "forced removals pay" |
| F5 | Every fee entry is 2× the part's price, on top of the game's own percent charge. | Adam: "C" |
| F6 | AI templates move radios from special slot 1 to the radio slot. | Adam: "Move", "you can fix the AI tank radio design its whatever" |
| F7 | Each listed part's description gets a short refit warning. | Adam, 2026-12-02 |
| F8 | The stand-in uses category tank_special_module. | my call (4.2) |
| F9 | Every tech that enables a tank chassis unlocks the stand-in. | my call (8.1) |
| F10 | The fees ship as a separate layer after the conversion build. | my call (4.1) |
| F11 | Already-invalid premade designs also get stand-in fills. | my call (7.4) |
| F12 | Compact Design's add fee is 8.0, not 4.0. | Adam: "yes" |
| F13 | Additional Machineguns is a listed part (17 in all). | Adam: "additional machine guns, cannon, hull mounted all three of htese" |

## 6. The stand-in part ("None")

6.1 Key: `tank_special_none` (my call). The name holds none of the words the tools search for (turret, casemate, opentop, secondary, main_armament).
6.2 Category: tank_special_module.
6.3 The block shall carry no stats, no build cost, no resources and no average stats.
6.4 Reason: a zero-valued average-stats entry would still dilute stat averages (worked out, game code).
6.5 The block shall carry no `can_convert_from`, no `dismantle_cost_ic`, no allow list and no forbid list.
6.6 Reason: a forbid or allow list would bar it from some role chassis (worked out).
6.7 It shall set `xp_cost = 0`, as the refit experience defines are all 0 (measured, 00_defines.lua:854-857).
6.8 It shall have no count limit, so every special slot can hold one.
6.9 The calculator shows it is price-neutral (worked out):
- 6.9.1 Empty to None costs 0.
- 6.9.2 None to None costs 0.
- 6.9.3 Part X to None costs X's removal fee.
- 6.9.4 New-build prices of all 252 premade designs stay identical (largest change 0.000000000000 IC).

## 7. Required special slots and fills

7.1 All 284 special-slot definitions in tank_chassis.txt shall switch from `required = no` to `required = yes` (measured count).
7.2 These include 15 lines in the five archetype blocks: light 2, medium 2, amphibious 2, heavy 4, super heavy 5.
7.3 This amends conversion decision D13 for the fee layer only: the archetypes change in their required lines and nowhere else.
7.4 Role copies (tank destroyer, artillery and so on) copy their base chassis slots, so they need no edit (worked out).
7.5 vanilla_chassis.txt (4 special slots, modern tank) stays untouched: no tech unlocks those chassis (measured).
7.6 Radio slots, land-cruiser slots and every other slot keep their flag.
7.7 Premade designs: 196 designs leave 380 special slots empty today, in 45 files (measured).
7.8 After the conversion, the M3 Lee leaves all 3 slots empty, so the fill becomes 382 slots (worked out).
7.9 Each empty special slot shall get one line `special_type_slot_N = tank_special_none` inside the design's module block.
7.10 No design writes `special_type_slot_N = empty` today, so fills only insert lines (measured).
7.11 26 of the 196 designs are already invalid for other reasons. They get fills too (F11); their other faults stay.
7.12 Four design names occur twice in one file (E-50, Covenanter, Matilda II, Carro Veloce L3). The fill tool shall find blocks by position, never by name.
7.13 Chassis default modules stay unchanged (my call).
7.14 Reason: they already leave the required main-gun slot empty, so default variants are invalid today (worked out).

## 8. Unlocks, AI templates, icon and text

8.1 **Unlock.** The designer offers only unlocked parts (worked out, game code).
- 8.1.1 Every one of the 184 techs that enable a tank chassis shall unlock `tank_special_none` (measured count).
- 8.1.2 82 of them already have a working unlock block. 2 have an empty block. 100 need a new block (measured).
- 8.1.3 The 184 techs sit in NSB_armor.txt, hidden.txt and the 13 country NSB files.
- 8.1.4 Reason: 35 of 59 countries never get the hidden unlock_modules tech (measured).
8.2 **AI templates** (21, in ENG, GER, SOV and USA _tank.txt; the other tags have none, measured).
- 8.2.1 All 21 put a radio in special slot 1, which no slot allows (measured). The game drops it today (worked out).
- 8.2.2 Each radio line shall move to `radio_slot` (F6). AI tanks then gain radios.
- 8.2.3 Each special slot a template leaves unnamed shall name `tank_special_none`.
- 8.2.4 Reason: the AI drops a template that leaves a required slot empty (worked out, game code).
- 8.2.5 Any template part that is illegal in a special slot shall get the nearest legal part. Example: the ENG Churchill IV support gun becomes the big size.
- 8.2.5.1 Template faults outside special and radio slots stay as the conversion left them.
- 8.2.6 Each allowed_modules list shall also gain `tank_special_none`.
- 8.2.7 Three templates lose the chance to add smoke launchers or a stabilizer in an open slot (GER, SOV, USA). Accepted (my call).
8.3 **Icon.** A sprite `GFX_EMI_tank_special_none` shall point at the game's empty-slot picture, gfx/interface/equipmentdesigner/module_slot_icon_empty.dds.
- 8.3.1 That file exists in the game install (measured). Whether it looks right is assumed; the live gate checks it.
8.4 **Name.** The part's name shall read "None", so the hover reads "Installed Module: None", as for an empty slot.
8.5 **Refit warning (F7).** Each listed part's description shall end with a short warning. Proposed text, for Coaxial Autocannon:
- `§RDo not refit this part.§!`
- `In a refit, removing it costs 3.5 IC and adding it about 7.0 IC.`
8.6 16 descriptions sit in tank_modules_l_english.yml. Coaxial Autocannon's sits in research_l_english.yml:181 (measured).
8.7 That the designer hover shows descriptions is assumed; the live gate checks it.

## 9. How a refit prices each slot

9.1 The game prices a refit slot by slot, over the new design's slots (worked out, game code):
- 9.1.1 Same part in both designs: free.
- 9.1.2 Old part removed, slot empty: the old part's removal fee (`dismantle_cost_ic`).
- 9.1.3 Old part replaced, and the new part has a matching entry: the entry's price replaces removal and build.
- 9.1.4 Old part replaced, no matching entry: removal fee plus the new part's build price.
9.2 A matching entry is found this way: an entry naming the exact old part wins first. Otherwise the last entry naming its category wins.
9.3 Each listed part X therefore gets these `can_convert_from` entries:
- 9.3.1 One category entry, priced at X's add fee, for every category that can share a special slot with X.
- 9.3.2 Those categories are the special part, cupola, flamethrower, rocket, the secondary-turret sizes and the two autoloader categories.
- 9.3.3 One exact entry `module = Y` for every listed part Y that can share a slot with X.
- 9.3.4 Each such entry costs add(X) plus remove(Y).
9.4 The category entry for tank_special_module covers None and every unlisted special part.
9.5 Each listed part also gets `dismantle_cost_ic` equal to its removal fee.
9.6 The game multiplies an entry by (1 + the target design's cost percent). A -13% design company cuts a 7.0 add to about 6.1.
9.7 A removal fee is never scaled or absorbed (worked out).

## 10. Expected prices (worked out, calculator, setup C)

| Refit | Price |
|---|---|
| Add Coaxial Autocannon or Supercharger | 2.0× its price |
| Add Compact Design | 4.0 to 10.5 IC, by hull and refit kind |
| Add any listed part, variant refit | at least 2.0× |
| Add any listed part, same-hull refit | at least 1.9×; turrets up to 7.5×, front engine up to 9× |
| Remove any listed part | exactly its removal fee |
| Move a listed part to another special slot | removal fee plus add fee |
| Crusader to casemate tank destroyer (MG turret must go) | 13.37 IC, 46% of a new tank (was 36%) |
| The other 12 conversion samples | unchanged |
| New build of any of the 252 premade designs | unchanged |

## 11. Known gaps, accepted

11.1 **Slot moves.** Moving a part to another slot pays both fees. The game prices per slot; no mod line changes that.
11.2 **Netting on same-hull refits.** Swapping a listed percent part for an autoloader costs 0.24 to 0.82× its fee (worked out). No entry setup closes it. Same-hull refits already pay the full chassis fee.
11.3 **High conversion bonus.** Above a 0.5 conversion-speed bonus, the package discount can absorb part of an add fee (worked out).
- 11.3.1 France's spirit gives 0.5 (measured, ideas/france.txt:1118). Whether it counts here is not known.
11.4 **Scale.** Fees are fixed at the reference tanks. A big support gun on the E-100 is worth 13.7 IC but its fee is 9.9 (worked out).
11.5 **Fewer slots.** A part in a slot the target chassis lacks leaves for free (worked out, game code).
- 11.5.1 No role copy lacks a slot of its base (0 of 558, measured). Whether any other allowed refit pair loses a slot is unchecked.

## 12. Fit with the conversion build

12.1 The fee layer runs after conversion Task 11 and Adam's live check of it.
12.2 It shall take its own snapshot into its own folder, with a switch for the snapshot's housing guard.
- 12.2.1 Reason: the conversion snapshot refuses a tree whose housing parts carry entries (measured, tc_dataset.py:105-107).
12.3 It shall keep its own manifest and backups. Revert order: fee layer first, then the conversion, then the hull-research layer.
12.4 Its apply shall refuse any file that changed since its snapshot, like the conversion's hash guard.
12.5 It shall change compact_design's removal fee from 1.5 to 2.0 by replacing the value, never by adding a second line.
12.6 After the fee layer, two conversion expectations change on purpose: the Crusader sample (36% to 46%) and the compact fee.
12.7 The calculator's sample and baseline tools shall put None into special slots a role empties.
- 12.7.1 Reason: today they stop on an empty required slot (measured, samples.py:71, baseline.py:33-36).
12.8 If the howitzer copies (conversion Task 8E) come later, they become a third layer.

## 13. Checks

13.1 **Live gate first.** Before the generator runs, a hand-made test in the live mod shall prove these points. Adam runs it in a new game.
- 13.1.1 None shows the empty-slot picture and the "None" name.
- 13.1.2 The designer refuses to save a tank with an empty special slot.
- 13.1.3 A radio slot can still stay empty.
- 13.1.4 Refit None to Coaxial Autocannon shows about 7.0 IC more than the same refit without it.
- 13.1.5 Refit Coaxial Autocannon to None shows 3.5 IC more.
- 13.1.6 An exact `module =` entry wins over a category entry.
- 13.1.7 The warning line shows in the part's hover.
- 13.1.8 If any gate point fails, the build shall stop and return to Adam.
13.2 **Static checks** after the generator:
- 13.2.1 None exists once, with exactly the keys in chapter 6.
- 13.2.2 Every special slot of every reachable chassis reads required = yes; every other slot keeps its flag.
- 13.2.3 No premade design has an empty special slot; the fill count matches the plan.
- 13.2.4 Every AI template names every special slot and has no radio in a special slot.
- 13.2.5 Every country that can research a tank chassis gets None from that same tech.
- 13.2.6 Every listed part has the entries of 9.3 and one removal fee from the table.
- 13.2.7 Unlisted parts, Amphibious Drive, the secondary-turret ban and the tick offset are unchanged.
- 13.2.8 An exact calculator check runs per listed part, per hull and per cost percent from -13% to +22%.
- 13.2.9 In that check, adds cost at least 1.9× and removals exactly 1×. The check's terms:
  - An add's cost is the refit price with the part minus the same refit with None in that slot.
  - A removal's cost is the refit price to None minus the same refit that keeps the part.
  - It tests single-part refits only. The gaps in chapter 11 are reported, never failed.
  - Four parts have no positive price: Compact Design, Easy Maintenance, War Austerity and Additional Machineguns.
  - They pass when an add costs at least 1.9× their removal fee in IC.
  - The calculator scripts of the recon are saved at hoi4-mod-backups/tank_conversion/research_2026-12-02/fee_recon/. The fee plan's first task shall copy what it needs into tools/.
- 13.2.10 New-build IC and resources of all 252 premade designs are unchanged.
- 13.2.11 The printing search on the changed data finds no positive margin.
- 13.2.12 Line ends, BOM state and every byte outside the edits are kept.
13.3 **In-game checks** (Adam, new game):
- 13.3.1 error.log has no new missing-part, required-part, category or text lines.
- 13.3.2 Premade designs show None in their formerly empty special slots, on every hull and role.
- 13.3.3 A premade design's production cost is unchanged.
- 13.3.4 The Crusader to casemate tank destroyer refit shows about 13.4 IC.
- 13.3.5 England, Germany, the Soviet Union and the USA still produce tanks after about a year.
- 13.3.6 Starting divisions are equipped.
- 13.3.7 A refit of a captured or licensed tank still pays the fees (unchecked loophole from the recon).

## 14. Left to the builder

14.1 The tool layout, test names and task split.
14.2 The exact unlock-block placement inside each tech.
14.3 The nearest legal part for each illegal AI template entry (8.2.5); list each change.
14.4 The exact warning text per part, within two short lines, following 8.5.
14.5 Whether the stand-in needs an `sfx` line.

## 15. Amendments (Adam, 2026-12-05)

These amendments replace every earlier line they differ from, in chapters 3, 5, 8, 10 and 13 (15.8 lists the later changes of 2026-12-05 evening). Nothing is built yet.

15.1 **None is never unlocked (replaces 8.1 and F9).**
- 15.1.1 No tech unlocks `tank_special_none`. The player never sees it in the designer and never adds it.
- 15.1.2 The player gets it only on premade tanks. He may swap it out for a real part, and cannot put it back.
- 15.1.3 Consequence (worked out): a new design must name a real part in every special slot, because the slot is required.
- 15.1.4 Open check: every hull must have a free real part in each special slot at the earliest date it can be built.
- 15.1.5 Open check: the AI needs None for its 21 templates (8.2). Whether the AI may use a part its country has not unlocked is unknown (assumed, nobody checked). The live gate shall test it.
15.2 **The 17 listed parts cost 100 IC each way (replaces the fees in chapter 3 and F2, F3, F5, F12).**
- 15.2.1 Adding a listed part costs 100 IC. Removing a listed part costs 100 IC.
- 15.2.2 The 17 are the parts of the chapter 3 table, including Compact Design. Adam confirmed this reading on 2026-12-05 ("the modules I named" = the 17 listed parts, 100 IC each way).
- 15.2.3 A removal is never scaled. The add entry is scaled by the target design percent (a -35% company cuts 100 to 65).
- 15.2.4 Moving a listed part to another special slot pays both fees.
15.3 **Every other 0 IC special part costs 1.0 to remove and 1.0 to add (2.0 together).**
- 15.3.1 This covers the eight parts of the 2026-12-05 audit: external fuel tank, improved hatches, rubber-padded tracks, smoke launchers, squeezebore adaptor, wet ammo storage, auto loader and auto loader 2.
- 15.3.2 Unlisted parts with a build price keep today's rule: removal 0, add = build price.
15.4 **Armour type and armour sloping cost 100 IC to change.**
- 15.4.1 Armour type has done so since the route build (removal fee 100 on the three parts).
- 15.4.2 Armour sloping got it on 2026-12-05 by its own layer (removal fee 100 on the four sloping parts, red warning line). A sloping swap costs 100 plus the new part's price.
15.5 **Refit fee level 1.0 (Adam, 2026-12-05).**
- 15.5.1 The define `CONVERSION_SPEED_BONUS` is -1.0. With `BASE_LAND_EQUIPMENT_CONVERSION_IC_COST_FACTOR` at 0 the fee is 1.0 x the hull price. Applied by its own layer (csb_fee).
15.6 **Light-tank price split (Adam, 2026-12-05).**
- 15.6.1 Every light hull costs 2 IC more. Every light turret, open-top and casemate part costs 0.5 IC less, in place.
- 15.6.2 Four engine copies cost 1 IC less and four suspension copies cost 0.5 IC less. Only light hulls can use the copies. The standard parts stay for all other hulls.
- 15.6.3 A light tank therefore costs the same as before: +2 -0.5 -1 -0.5 = 0 (worked out, 248 of 249 premade designs checked).
- 15.6.4 The three medium 1944 hulls no longer take light turrets. The amphibious hull still does, so the T-37A costs 0.48 IC less (Adam accepts this).
- 15.6.5 Copies carry the original name and the original description, with no suffix and no added sentence (Adam, 2026-12-05: "dont spam the games with random tooltip"). Applied by its own layer (light_split), 94 files edited and 2 created.
15.7 **No added tooltips (Adam, 2026-12-05).**
- 15.7.1 Task 6 shall add no description text, no warning line and no name suffix to any part, on any hull class.
- 15.7.2 This replaces the warning lines of 8.5 and 14.4. The only new text is the name of the stand-in None, because the designer needs a name to show.
- 15.7.3 The prices and the Conversion Cost line already tell the player what a refit costs.
15.8 **Amendments of 2026-12-05 evening, after two plan-review rounds (Adam answered the first two points the same evening).**
- 15.8.1 None is visible (replaces 15.1.1 and 15.1.2). A premade design that holds None unlocks it for its country, so the designer lists it (worked out from the game program, not run live). Adam chose to accept this ("Yes, visible"). The AI reads the same unlock list, so its templates may name None (replaces the open check 15.1.5). Gate points G2 and G3 report what the game really does.
- 15.8.2 The leftover printing stays (Adam: "Accept it"). Two designs with identical parts and different companies still print for Spain and the Soviet Union: on light 1934, Spain saves 5.58 IC (was 6.84) and the Soviet Union 0.53 IC (was 1.60) (worked out). The check in 13.2.11 reads: no design pair that changes a special slot beats the floor of identical-parts pairs. The floor is measured per country pair and hull class.
- 15.8.3 Scaling of a swap (replaces 15.2.3 and 9.7 for swaps). A swap between two fee parts is one exact entry that holds add + removal. The whole entry scales by (1 + target design percent): −13% reads 174, −35% reads 130, +22% reads 244 for a 200 IC swap. A removal pays the unscaled removal fee only when the new part has no entry: into an empty slot, into None, or into an unlisted part.
- 15.8.4 Counts. The figures 196/380/45, 382 and 26 in 7.7, 7.8 and 7.11 mix premade designs with AI templates. Read them as: premade 182 designs, 357 slots, 41 files; AI 21 templates, of which 14 had 23 unnamed slots in 4 files; after the radio move 44 slots need None.
- 15.8.5 The None block sits inside `00_tank_modules.txt` (not a new file), because the dataset builder reads only three fixed module files. It carries `abbreviation`, `category`, `sfx`, an empty `add_stats` block and `xp_cost = 0`.
- 15.8.6 Captured or licensed tanks (13.3.7) pay the same fees, because the fees sit on parts (worked out). The gate has no point for it.

## Appendix A. Definitions (alphabetical)

- **Add fee**: what a refit charges to put a listed part where the old design had another part or None.
- **Archetype**: the base chassis block that other chassis copy their slots from.
- **Entry**: a `can_convert_from` block on a part, which sets a refit price from a named part or category.
- **Listed part**: one of the 17 parts in chapter 3.
- **None (stand-in)**: the zero-cost part `tank_special_none` that fills an empty special slot.
- **Removal fee**: what a refit charges to take a listed part out (`dismantle_cost_ic`).
- **Same-hull refit**: a refit between two designs of the same chassis and role, which pays the full chassis fee.
- **Special slot**: one of special_type_slot_1 to 6 on a tank chassis.
- **Variant refit**: a refit from a turreted tank to a casemate or open-top role, priced by the conversion package.

## Appendix B. Acronyms

- **AI**: artificial intelligence (the computer players).
- **BOM**: byte order mark, an invisible marker at the start of a text file.
- **IC**: industrial capacity, the game's production cost unit.
- **MG**: machine gun.
