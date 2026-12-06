# Tank special-part fee layer: build plan

**Purpose.** This plan builds the special-part fee layer: 100 IC fees on 17 parts, 1.0 fees on 8 parts, and a filled special slot on every tank.
**Applies to.** The MFU-Updated mod only. Claude builds; Adam approves, tests and commits.
**Relies on.**
- The fee design (`docs/superpowers/specs/2026-12-02-tank-special-module-fees-design.md`), chapters 1, 2, 6, 7, 8 (8.2 to 8.4 only), 9, 12, 13, 14 and 15. Chapter 15 wins over every earlier line it differs from.
- The route build plan (`docs/superpowers/plans/2026-12-04-tank-refit-setting-route-build.md`). Its Task 6 placeholder is replaced by this plan.
- The build ledger (`.superpowers/sdd/2026-12-01-tank-conversion-discount/progress.md`), entries of 2026-12-05.
**Status.** Version 3, 2026-12-05 evening. Two rounds of read-only reviewers attacked the plan (13 reviewers in round 1; 7 lenses and 63 helpers in round 2). Every confirmed finding is applied. Adam answered decisions 5.5 (None visible) and 5.6 (accept the leftover) on 2026-12-05. Tasks 1 and 2 touch tools only; Task 3 is the apply.

## 1. What the build does

1.1 Goal: a refit that adds or removes one of 17 named parts costs 100 IC. An old tank with empty special slots stops being worth a refit.
1.1.1 Limit (worked out and measured by reviewers, 2026-12-05): the layer cannot stop all printing. Two designs with identical parts and different companies still print for Spain and the Soviet Union. No part fee reaches that case.
1.1.2 The layer removes only the special-slot part of the leak. Task 1 measures the rest (the "floor") per country pair and hull class. Adam accepted the floor (decision 5.6). The gate checks that no special-slot swap beats it.
1.2 Architecture: one layer tool with undo; a calculator model that prices the layer before anything is written; one live gate.
1.3 Tech stack: Python 3 standard library and `unittest`, as in `route_apply.py`. Game text is read and written with the repo helpers `tc_text.read_text` and `tc_text.write_text` (UTF-8 with surrogate escapes, byte for byte). Latin-1 is wrong: 21 of the 50 design and AI files start with a BOM, and the helpers expect it as one character.
1.4 The layer has five parts:
- the stand-in part None (`tank_special_none`), a block inside `00_tank_modules.txt`;
- removal fees and refit entries on 25 parts;
- `required = yes` on every special slot of the tank hulls;
- None in every empty special slot of every premade design;
- the 21 AI tank templates, with radios moved and None named.
1.5 Why None sits in `00_tank_modules.txt`: the dataset builder reads only three fixed module files (`build_dataset.py:42`). A new module file would never be read. Every design holding None would then read as "unknown module", and `eng.new_ic` would raise `KeyError`. A test in Task 2 guards this.
1.6 Ruling (Claude): the gate runs after the full apply, not before the generator. This reverses spec 13.1; Adam may overrule. Reason: the gate then tests the real layer. Cost if wrong: one undo plus a rewrite of the None fills.
1.6.1 A reviewer asked for a hand-made test first (Task 0). Adam did not choose it (decision 5.5); the gate answers the same questions after the apply.
1.7 Ruling (Claude): the armored car layer stays on. The old placeholder (T6.14) said to lift it. The fee layer reads live text, so no lift is needed.
1.8 Ruling (Claude): earlier layers' live checks are still owed (spec 12.1 wanted them first). The gate therefore starts with a baseline point, G0, so a failure can be traced to its layer.
1.9 Engine finding (worked out, static reading of the game program, not run live): a premade design that holds None unlocks it for its country. The designer picker then offers None. The AI picker reads the same unlock list, so the AI may name None exactly when players see it.
1.9.1 This breaks Adam's earlier ruling that players never see None (spec 15.1.1). On 2026-12-05 Adam chose branch V (decision 5.5). The fee numbers, entries, required flags and AI fixes would stay the same under either branch.
1.9.2 Branch V (None visible, chosen): premade designs and AI templates hold None. Price-neutral. Part to None costs the removal fee; None to part costs the add fee. Printing through None is closed. A player may also pick None as a free empty slot; taking a real part out still pays the fee.
1.9.3 Branch H (None hidden, not chosen): no design holds None. Premade designs and AI templates would get a real 0 IC part in every empty slot, chosen by unlock date. Their stats would change. If gate point G1 fails, Adam may still pick it (T4.6).
1.9.4 The calculator runs the printing search with None allowed in targets (switch `none_in_targets`). That run is the superset and decides the gate.

## 2. Global constraints (copied from the design)

2.1 Listed parts (17): removal 100 IC, add 100 IC (15.2).
2.1.1 A swap between two fee parts is one exact entry that holds add + removal. The whole entry scales by (1 + target design percent). At −13% the swap Coaxial to Supercharger reads 174.0; at −35% it reads 130.0 (worked out, two reviewers).
2.1.2 A removal pays the unscaled removal fee only when the new part has no entry: into an empty slot, into None, or into an unlisted part. This differs from spec 15.2.3 and 9.7 for swaps. Adam shall be told (decision 5.7).
2.2 Audit parts (8): removal 1.0 and add 1.0 (15.3). Unlisted priced parts keep add = build price and removal 0 (15.3.2).
2.3 Listed keys: `secondary_turret_hmg_small`, `secondary_turret_small_cannon_small`, `secondary_cannon_support_cannon_small`, `secondary_turret_hmg`, `secondary_turret_small_cannon`, `secondary_cannon_support_cannon`, `secondary_turret_hmg_big`, `secondary_turret_small_cannon_big`, `secondary_cannon_support_cannon_big`, `basket`, `coaxial_autocannon`, `mechanical_charging`, `frontal_engine`, `compact_design`, `easy_maintenance`, `austerity_powertrain`, `additional_machine_guns`.
2.4 Audit keys: `external_fuel_tank`, `improved_hatches`, `rubber_padded_track_assembly`, `smoke_launchers`, `squeezebore_adaptor`, `wet_ammo_storage`, `auto_loader`, `auto_loader2`.
2.5 Drive keys: `amphibious_drive_light` 3, `_medium` 6, `_heavy` 8.5, `_super_heavy` 8.5 IC. The tool reads these prices from the module text. Each fee part gets an exact entry per drive: add fee + drive price. A drive as the new part has no entry; the refit pays the old part's removal plus the drive's build price.
2.5.1 Shared categories (the 9 of spec 9.3.2, a constant): `tank_special_module`, `tank_cupola_module`, `tank_flamethrower`, `tank_rocket_module`, `tank_secondary_turret_small`, `tank_secondary_turret`, `tank_secondary_turret_big`, `tank_semiautoloader_module`, `tank_autoloader_module`. The category `tank_radio_module` is not shared; only the unreachable vanilla modern tank allows it in a special slot.
2.5.2 Entries per fee part: 9 categories + 24 exact + 4 drives = 37. The tool writes exactly 925 (25 parts × 37). Some exact entries, such as those between different secondary-turret sizes, can never meet in one slot; they stay (measured by Task 2: 925 written).
2.6 None block: `abbreviation = "none"`, `category = tank_special_module`, `sfx = sfx_ui_sd_module_turret`, an empty `add_stats` block, `xp_cost = 0`. Every module of the game carries the first four keys. None has no price, resources, entries, removal fee or role lists. It sits inside the `equipment_modules = { }` wrapper, before that wrapper's closing brace, with the neighbouring blocks' indent and the file's line ending.
2.7 Adam, 2026-12-05: no added tooltips (15.7). The layer adds no description, warning line or name suffix. The only new text is None's name.
2.7.1 Loc format: BOM, CRLF line ends, header `l_english:`, one line ` tank_special_none:0 "None"`. Two light turrets already lack a `_desc` key. Adam may hover them once; if a raw key shows, add an empty `tank_special_none_desc`.
2.8 Radio slots stay optional. Forced removals pay (spec 1.7).
2.9 New-build price and resources of every premade design stay identical (spec 13.2.10). Line ends, BOM and all bytes outside the edits stay.
2.10 Claude shall not commit, shall stage by explicit path only, shall not use `cd`, and shall write each Python script to a file.
2.11 Any helper prompt shall name `.env` and `.credentials.json` as off-limits and ban `cd`.
2.12 Spec lines not built, because chapter 15 replaced them: 1.8, 2.1.1, 2.1.2, F7, 8.1, 8.5 to 8.7, 12.5 (value only), 12.6, 13.1.4, 13.1.5, 13.1.7, 13.2.5, 13.2.6, 13.2.9, 13.3.4, 14.2, 14.4, F9.
2.12.1 Spec 12.7 is built in part: `calc/samples.py` puts None into each special slot it empties (Task 1). The other sample tools stay as they are.
2.12.2 The counts 196/380/45, 382 and 26 in spec 7.7, 7.8 and 7.11 mix premade designs with AI templates. Read them as the split in section 3.
2.13 Ruling (Claude): a captured or licensed tank pays the same fees, because the fees sit on parts, not on a tank's origin (worked out). Spec 13.3.7 has no gate point. Cost if wrong: a fee gap for licensed tanks that Adam's play would show.

## 3. Starting state (measured 2026-12-05 by the reviewers unless marked)

| Item | Value |
|---|---|
| Special slot blocks in `tank_chassis.txt` | 284, all `required = no`; 10 hulls say `module_slots = inherit`, 9 of them with special slots |
| `vanilla_chassis.txt` | 4 special blocks, stay untouched |
| Premade designs with an empty special slot | 182 designs, 357 slots, 41 files (13 tech, 8 focus, 1 decision, 19 history) |
| Of those, on inherit hulls or role copies | 42 designs (34 on inherit hulls, 5 on role copies of inherit hulls, 3 on role copies of block hulls) |
| AI templates | 21 in 4 files (ENG 6, GER 5, SOV 5, USA 5). All 21 name a radio in special slot 1. 14 leave 23 slots unnamed. After the radio move, 44 slots need None |
| Old combined figure | 196 designs, 380 slots, 45 files = 182/357/41 premade + 14/23/4 AI. Do not use it as one count |
| One illegal AI part | ENG `improved_heavy_tank_default`: slot 3 names `secondary_cannon_support_cannon`; the hull allows only the big size |
| Legal-problem list of the dataset | 32 designs now (21 AI radio lines, 11 premade); expect 12 designs and 18 lines after the layer |
| The 25 parts | no entries; 24 have no removal line; compact design has 1.5 |
| Parts with their own cost percent | 14 of 25 (nine secondary turrets, basket, frontal engine, compact design, two autoloaders). 11 have percent 0 |
| Fill feasibility (measured by Task 1 on fresh live data, 2026-12-06) | 0 short in 456 country-tree rows, 512 hull-role rows, 1154 per-country rows and 28 generic rows. The tool prints 2308 and 56 for the last two, because it counts each row with and without the hidden unlock tech |
| Printing at fee 1.0 before the layer | SPR light 1934 +6.84, SOV +1.60; the other four countries do not print |
| Printing after the layer, the floor (measured by Task 1 and two reviewers, 2026-12-06; floor = best margin with identical special parts over every role pair) | SPR light 1934 +5.584; SOV light 1934 +0.7984 (plain to plain +0.5344). SPR medium 1934 +7.2076 (amphibious to amphibious; plain to plain +6.4926), SOV medium 1934 +1.2683. Positive floors: Spain on 24 of 36 hull shapes, the Soviet Union on 4. All other countries are negative everywhere |
| Break-even old company at fee 1.0 (measured by Task 1) | −16.39% for Spain and −23.48% for the Soviet Union (both medium 1934); base fee 2.0 gives −0.17 and −4.89 on those shapes. Only light and medium 1934 were swept |

3.1 Other sessions' layers sit on the same files: hull_research (4 tools), bonus_cut, turret_cap, smoothbore, and commit 90fa2a904. Only text-level undos work today.
3.2 Today the whole-file undos of `armour_tune`, `sloping_fee`, `amph_flat` and `route_apply` refuse. The fee layer did not cause this.
3.3 Since 17:14 the undo of `light_split` merges its edits out of the two shared files, and a dry run passes.
3.4 Undo order, newest first: this layer, `light_split`, `armour_tune`, `sloping_fee`, `ac_tech_moves`, `amph_flat`, `route_apply`. Today only this layer, `light_split`, `ac_tech_moves` and `csb.py` can run.
3.5 Commit 90fa2a904 already staged part of `00_tank_modules.txt`. Adam shall ask the other session not to `git add` the 47 files the fee layer edits.

## 4. Review focus (failures the design implies; each has a test)

4.1 Another session edits the same files, and the undo then destroys its work. Test: `test_undo_keeps_other_edits` (Task 2).
4.2 Two designs share a name in one file, and one gets the other's fills. Test: `test_duplicate_names_filled_by_position`.
4.3 One part pair has no entry, so a swap costs less than add plus removal. Test: `test_entry_matrix_exact` (Task 1).
4.4 `required = yes` lands on a radio, turret or vanilla slot. Test: `test_required_only_special`.
4.5 A hull that inherits its slots, or a role copy, gets no fill. Test: `test_inherit_and_role_copies_filled` (42 designs).
4.6 A ship or plane block in the same file gets a tank fill. Test: `test_non_tank_blocks_untouched`.
4.7 A half-written apply leaves an undo that refuses. Test: `test_undo_after_partial_apply`.
4.8 The search says "no printing" while a design pair prints. Test: `test_search_bound_covers_margin` (Task 1).
4.9 After the layer, the sample tools stop on a required empty slot. Test: `test_samples_after_layer` (Task 1).

## Task 1 — Calculator learns None, the fees and required slots

**Files:** create `tools/tank_conversion/calc/special.py`, `calc/feasibility.py` and `tests/test_calc_special.py`. Edit `calc/samples.py` (`variant_of`). Promote `search_dis.py`, `split_lib.py` and `route_split.py` from `hoi4-mod-backups/tank_conversion/route_build_2026-12-04/tools/q40/` into `calc/`. Leave `calc/search.py` and `calc/build_dataset.py` alone. Copy each existing file to `special_fees_2026-12-05/task1_before/` before editing.
**Interfaces (produced):**
- `special.NONE: str`, `special.LISTED` (17 keys), `special.AUDIT` (8 keys), `special.DRIVE_KEYS` (4 keys), `special.SHARED_CATS` (the 9 of 2.5.1).
- `special.add_fee(key: str) -> float` and `special.remove_fee(key: str, mods: dict) -> float`: 100.0 for listed parts, 1.0 for audit parts, the drive price for a drive.
- `special.entries_for(key: str, mods: dict) -> list[tuple]`, each `(module, category, cost)` as in `eng.base_mods()['ent']`.
- `special.model(mods: dict) -> dict`: a copy of `mods` with None added (only if absent) and the 25 parts' `dis` and `ent` set.
- `special.require_special(E) -> None`: sets `required = True` on the special slots of chassis entries whose file is `tank_chassis.txt`; skips `vanilla_chassis.txt`.
- `special.fill(E, mods: dict, design: dict, side: str) -> dict`: for side `source`, each empty special slot becomes None; for side `target`, each empty slot gets a legal unlisted real part with percent 0 (checked with `E.limit_ok`), unless the switch below is on.
- `search_dis.Prep(..., none_in_targets: bool)`: a required argument. The target rule applies only when `special.NONE` is in `mods`. With no None in `mods`, both settings give the promoted search's own results.

T1.1 Each test reads one named input:

| Tests | Input |
|---|---|
| T1.2 to T1.5 | the pristine dataset (`helpers.pristine_ds_path()`), with the four drive records added inside the probe body as `test_calc_fee.py:21` does (category `tank_amph_drive_<class>`, price 3, 6, 8.5, 8.5, removal = price, no percent) |
| chassis, design, count and AI tests | the pristine dataset |
| T1.8 golden check | the dataset of that run (`post_light_live.json`), found by the builder; if its hash differs from the golden's, say so |
| T1.9 to T1.12 | a fresh live dataset built from the mod before the layer |

A price test reads a difference: the refit with the change, minus the same refit with the slot unchanged. The base design is `tank_welded_armor`, `tank_gasoline_engine`, `tank_bogie_suspension`, no bonus: design percent exactly 0.
T1.2 Test `test_price_table` on `medium_tank_chassis_1940`, fee 1.0, parts with cost percent 0 only (basket reads 199.77, not 200, so no row uses it):

| Old part | New part | Difference (IC) |
|---|---|---|
| None | `coaxial_autocannon` | 100.0 |
| `mechanical_charging` | `coaxial_autocannon` | 200.0 |
| `coaxial_autocannon` | `smoke_launchers` | 101.0 |
| `smoke_launchers` | `improved_hatches` | 2.0 |
| None | `smoke_launchers` | 1.0 |
| `cupola` (unlisted, removal 0) | `coaxial_autocannon` | 100.0 |
| `coaxial_autocannon` | `cupola` (build 1.5) | 101.5 |

T1.3 Test `test_entry_matrix_exact`: for new in the 25 parts, and old in the 25 parts, the 4 drives and None (same-part pairs skipped), `eng.match(mods, new, old)` equals add(new) + remove(old). For each drive as new part, `eng.match` returns no entry. It fails on the first pair that differs.
T1.4 Test `test_price_matrix_zero_percent`: the price-difference form on the 11 zero-percent parts as new part, and the 25 parts, the 4 drives and None as old part, without same-part pairs. A drive as new part reads removal(old) + drive price.
T1.5 Test `test_percent_sweep`: design percent −35 to +34. At −35, −13, 0, +22 and +34 the readings are exact; the others use a stated tolerance.

| Change | Reading |
|---|---|
| None to listed part | (1 + p) × 100 |
| Listed part to None | 100 exactly |
| Listed to listed (zero-percent parts) | (1 + p) × 200; −13% reads 174.0, −35% reads 130.0 |
| Listed to audit part | (1 + p) × 101 |
| Listed part to unlisted priced part | 100 + (1 + p) × its price; cupola at −13% reads 101.305 |

T1.6 Test `test_new_build_unchanged`: for the 231 premade non-AI designs, `eng.new_ic` and `E.resources` are equal between `(M, d)` and `(special.model(M) with require_special, special.fill(d, 'source'))`. Test `test_required_flag_model`: an unfilled design reports an empty required slot; the filled design reports none.
T1.7 Test `test_search_neutral_without_none`: with no None in `mods`, the promoted search gives the same results as `task1_before` on at least six hull-and-role pairs, for both settings of the switch. Test `test_search_fills_slots`: with the switch off and None in `mods`, no target has an empty special slot.
T1.8 Promote the three search files unchanged first. Prove the copy reproduces the recorded margins of `route_light_live_fee1.0.json` to 1e-6. Then add the rule. Note: `route_split.job` needs a code path that runs on `special.model`.
T1.8.1 Add the add-fee term inside the promoted `search_dis`. A target-only special part pays its entry or add fee, in the scaled bucket. A None source slot pays the None-to-part entry. Do not copy `dis_lo` or `addpen` from `search_layer.py` as they stand.
T1.8.2 The search stays an upper bound. Test `test_search_bound_covers_margin`: for two hulls, every role pair and the six company pairs, the bound is at least `eng.margin` of the rebuilt pair. Report the runs where bound exceeds margin by more than 1e-6. A run with such a mismatch is "unresolved", never "no printing".
T1.9 Run the printing search at fee 1.0 on the six real pairs, ten light shapes and every hull class, with the switch off and on. Run it in the background at idle priority; it takes about 35 minutes (measured earlier: 2111 s on two workers for 108 jobs). Report both tables.
T1.9.1 Floor run, before the table above: run the search with every special slot forced identical in A and T, and again with the 25 fees at 1,000,000. Both shall agree to 1e-6. The result is the floor per country pair and hull class.
T1.9.2 Report SPR and SOV on light 1934, medium 1934, amphibious and heavy 1934. Two reviewers disagree on the medium 1934 number.
T1.10 Run the fill feasibility (`calc/feasibility.py`, from `t6_feasibility_lib.py` and `t6_feasibility2.py` in the `route_build_2026-12-04/tools/q40` folder) on a fresh live dataset. Skip parts that no tech unlocks (`external_fuel_tank`). A short row stops the build.
T1.11 Edit `calc/samples.py`: `variant_of` puts `special.NONE` into each special slot it empties, when None is in the model. With no None it keeps today's behaviour. Test `test_samples_after_layer`: on after-layer data, `E.problems` is empty for all 13 variants; on pre-layer data the 13 shares equal `baseline.json`. Test `test_shared_cats_match_chassis`: `SHARED_CATS` equals the categories shared on reachable hulls, drive categories excluded.
T1.12 Build the live dataset before the layer and save it as `hoi4-mod-backups/tank_conversion/special_fees_2026-12-05/pre_dataset.json`, with its SHA-256. A tentative copy from 17:38 exists; Task 3 rebuilds it right before the apply.
T1.13 Gate, two parts:
- Part A: for each country pair and hull class, the best exact margin over design pairs where some special slot changes shall not exceed that pair's floor + 1e-6. Run with the switch on; it is the superset.
- Part B: print the floors. Claude records them in the ledger and shows them to Adam in the report.
A change in the fee numbers or the scope goes to Adam; Claude shall not change them. The task also stops if Part A fails.
T1.14 Check: all new tests and `tests/test_calc_fee.py` pass. Claude runs only the test files it needs; the whole suite takes about 45 minutes.
T1.15 Undo: none for the mod; tools only.

## Task 2 — The layer tool, preview only

**Files:** create `tools/tank_conversion/special_apply.py` and `tests/test_special_apply.py`. Edits only `00_tank_modules.txt`, `tank_chassis.txt`, design files and AI files, plus two new files: `localisation/english/zz_special_none_l_english.yml` and `interface/zz_special_none.gfx`.
**Interfaces (produced), same shape as `route_apply.py`:**
- `transform_modules(rel: str, text: str) -> tuple[str, dict]`: inserts the None block before the closing brace of the `equipment_modules` wrapper; sets each fee part's `dismantle_cost_ic` (replace the value if the line exists, else insert one line after `xp_cost`; never a second line); appends the entries of `special.entries_for`.
- `transform_chassis(rel: str, text: str) -> tuple[str, dict]`: flips `required = no` to `yes` inside `special_type_slot_N` blocks only.
- `slots_from_ds(ds: dict) -> dict[str, tuple[int, ...]]`: a pure function. Each hull type to its special slot numbers, resolving `module_slots = inherit` to the parent hull, and giving a role copy its base hull's slots.
- `slots_by_type(root: Path, ds: dict | None = None) -> dict`: runs `tc_dataset.build` in a subprocess only when `ds` is None (about 2 s on the live tree, measured by Task 2), then calls `slots_from_ds`. The four amphibious drive parts must exist in the modules file before the layer runs: the pristine snapshot lacks them, the tests add them, and the tool refuses a modules file without them.
- `transform_design(rel: str, text: str, slots: dict) -> tuple[str, dict]`: inserts `special_type_slot_N = tank_special_none` in each tank `create_equipment_variant` block that leaves slot N empty. A type missing from `slots` is skipped.
- `transform_ai(rel: str, text: str, slots: dict, fixes: dict) -> tuple[str, dict]`: renames the radio line of special slot 1 in place to `radio_slot` (the line does not move), names None at the end of the modules block in each unnamed special slot, adds `tank_special_none` to every `allowed_modules` block of the template, and applies `fixes` keyed by `(template name, slot)`.
- `AI_FIXES = {("improved_heavy_tank_default", "special_type_slot_3"): "secondary_cannon_support_cannon_big"}`.
- `none_loc() -> bytes`, `none_gfx() -> bytes`.
- `build(root: Path, slots: dict | None = None)`, `preview(root, out)`, `apply(root, record_dir)`, `undo(root, record_dir)`, `status(root, record_dir)`, and `main(argv)` with `status | preview DIR | apply | undo`. `build` calls `slots_by_type` only when `slots` is None; apply and preview compute slots once and reuse them in the rebuild loop.
- Record and backups: `hoi4-mod-backups/tank_conversion/special_fees_2026-12-05/` (`record.json`, `before/`).
- Private helpers in `special_apply.py`: `exact_entry_lines(indent, module, cost)` returns the four-line `can_convert_from` block; `set_dismantle(text, blk, value)`. Import `tc_designs._variant_blocks`, `_assignments`, `_children` and `_ai_sites` by name, as `tc_check.py` does. Do not edit `tc_text.py`, `tc_designs.py` or `tc_check.py`.

T2.1 Block finding is structural and by position, never by design name (spec 7.12). Scan roots: `history`, `common/national_focus`, `common/decisions`, `common/technologies` (`events` holds none). Insert text only; another session edits the NSB tech files.
T2.2 A design fill goes before the closing brace of the `modules` block, after its last non-blank line. It takes the indent of the last slot line and the file's line ending. A block with no special line gets the same rule.
T2.3 The sprite `GFX_EMI_tank_special_none` points at `gfx/interface/equipmentdesigner/module_slot_icon_empty.dds` and carries `legacy_lazy_load = no` (main-session ruling 2026-12-06: 132 of 133 vanilla tank module sprites and both sibling layer sprite files have it).
T2.4 Apply works file by file. Build everything in memory and check every hash first; on a change, rebuild up to three times, writing nothing.
T2.4.1 Then write the record (state `writing`) and the backups. Per file: re-hash, write a temp file, `os.replace`, read back. Order: loc and gfx, `00_tank_modules.txt`, `tank_chassis.txt`, design files, AI files.
T2.4.2 On a mid-run failure, roll back only files that hold this run's bytes, and print the result. A rerun resumes: it skips a file that already holds its edits.
T2.4.3 `special_apply` shall not copy the clean-file hash pin of `route_apply.py`.
T2.5 Undo works on text for every edited file, never on whole-file hashes (a whole-file restore is allowed only when the hash equals the record's `after`, and the result shall equal the backup).
- Modules: record each fee line as added or replaced, with the old value (1.5 for compact design, none for the other 24), and each entry by its key. Remove the None block and the entries by key.
- Chassis: record hull block name plus slot name; flip back only those.
- Design files: delete each line `special_type_slot_N = tank_special_none`; refuse if fewer than the record, report if more.
- AI files: record each edit as (file, template name, slot, old line text). A design name is unique only within one file (six names repeat across the four AI files); a fix matches the design name, the slot and the part it replaces (`AI_FIX_FROM`), and the build checks that each fix applied exactly once overall.
- Undo accepts an edit that is absent when the record state is `writing`. It deletes the two new files when their hash matches the record.
- Status for every edited file reads by text, never by whole-file hash. Chassis: every recorded (hull, slot) reads `required = yes`. Design files: the count of None lines per file equals the record. AI files: each recorded template and slot shows its moved radio and None line.
T2.6 Preview prints counts per root and the AI table: each template, each radio moved, each None named, each fix. The only illegal part expected is the ENG one of section 3; any other stops the build.
T2.7 Tests (names and assertions):
- `test_undo_keeps_other_edits`: a foreign line, a moved block and a changed value in both shared files, and in one design file and one AI file, after apply; undo removes only this layer's edits. First test to write.
- `test_apply_undo_byte_equal`: apply then undo on a temp tree returns the exact bytes when no foreign edit exists.
- `test_undo_after_partial_apply`: stop apply after three files; undo restores them and refuses nothing.
- `test_status_after_foreign_edit`: a foreign edit in a design or AI file leaves status "applied".
- `test_duplicate_names_filled_by_position`: two designs named "Matilda II" in one temp file each get their own fills.
- `test_inherit_and_role_copies_filled`: 42 premade designs on inherit hulls and role copies are filled on the live tree (43 on the pristine snapshot, where the M3 Lee in `NSB_USA_armor.txt` is a role copy; the opt-in live test asserts 42).
- `test_fill_only_existing_slots`: no fill names a slot the hull lacks; a design on a hull without special slots stays byte-equal; a design that names slots 2 and 3 only gets 1, 4 and 5.
- `test_non_tank_blocks_untouched`: ship and plane blocks in a mixed file stay byte-equal.
- `test_required_only_special`: `required` flips in exactly the 284 special blocks; radio, turret and other slots and `vanilla_chassis.txt` stay byte-equal.
- `test_invalid_designs_still_filled`: designs that are invalid for other reasons get fills and keep their other faults (12 on pristine).
- `test_counts`: `transform_design` fills 182 designs, 357 slots, 41 files. `transform_ai`: 21 templates, 21 radios moved, 44 None lines, 1 fix, 4 files. Entries exactly 925. Both figures are re-derived from the dataset in the test on the pristine tree. The live part is opt-in (`TC_TEST_LIVE=1`); Task 3 shall run it and record the result.
- `test_undo_restores_a_replaced_removal_value` (added in review round 2): `compact_design` holds `dismantle_cost_ic = 1.5` as in the live file; apply replaces it by 100; undo refuses a value changed to 77; undo gives 1.5 back; a second apply equals the first. Undo re-hashes each file before writing it.
- `test_modules_text`: on a small hand-made file where `compact_design` holds `dismantle_cost_ic = 1.5`, the value is replaced and no second line appears; a part with no line gets one; the None block sits inside the wrapper.
- `test_after_layer_dataset_builds`: apply to a temp tree, build the dataset; `modules['tank_special_none']` exists with category `tank_special_module`, and no design reports "unknown module tank_special_none".
- `test_none_loc_bytes`: BOM, CRLF, header, one line.
- `test_bytes_outside_edits`: line ends, BOM and all other bytes stay.
Slow test: one run of `slots_by_type` on the pristine snapshot. Other tests pass a hand-made slots dict.
T2.8 Run preview into the scratch folder. Check: tests pass; the mod is unchanged.
T2.9 Undo: none for the mod.

## Task 3 — Apply, static checks and records

T3.0 Claude shall start Task 3 only after Tasks 1 and 2 have passed their reviews with no open blocker or important finding. Adam's answers to 5.5 and 5.6 are in.
T3.1 Before apply, rebuild `pre_dataset.json` and save `pre_status.txt` in the work folder: the status of `ac_tech_moves` (in `hoi4-mod-backups/armored_car_terrain_2026-12-04/`), `light_split`, `amph_flat`, `route_apply`, `sloping_fee`, `armour_tune` and `csb`. Save the SHA-256 of every file the layer will edit.
T3.2 Expected after apply: `light_split` changed files 18 → 41; the four foreign layers change as their files change. Claude lists the expected deltas in the ledger first.
T3.3 Run `special_apply.py apply`, then `status`. Every file shall read "applied".
T3.4 Build a live dataset from the live mod after the apply. Then run these checks with the calculator:
- Every cell of Task 1's entry matrix reads as the model says.
- `eng.new_ic` of all premade designs equals `pre_dataset.json` (0 differences, to 1e-9).
- No premade design has an empty special slot.
- No AI template has a radio in a special slot, and each names every special slot.
- The legal-problem list is a subset of today's list minus the 21 radio lines and the ENG line (12 designs, 18 lines), and has no "required slot empty" line.
- The printing search on the live dataset passes Task 1's gate (Part A) in both switch settings.
- `calc/feasibility.py` reports no short row.
T3.5 Static checks: None exists once with the keys of 2.6. The `required = yes` count inside special blocks equals the preview count. A diff of `00_tank_modules.txt` against `before/` touches only the 25 parts and None. The defines file hash is unchanged. Line ends and BOM match on live files.
T3.6 Write the ledger entry, a memory note (`special-part-fee-layer-2026-12-05.md`) and the index line. Add the undo order of 3.4 to `tank-conversion-build-2026-12-02.md`.
T3.7 Undo: `special_apply.py undo`, first in the order of 3.4.

## Task 4 — Adam's live gate and checklist

T4.1 Before Adam starts, Claude lists, for each point below, the country, the part, the tech that unlocks it and the console line that grants it. `external_fuel_tank` has no tech; `mechanical_charging` is a 1938 tech; `smoke_launchers` sits in 11 techs. A 1936 USA start owns Smoke Launchers and 12 listed parts through its techs (the nine secondary turrets, Additional Machine Guns, Compact Design, Frontal Engine). Adam restarts the game (new files need a restart). Points G0 to G10 use the USA; G11 uses Germany or the Soviet Union.
T4.2 The tank for G6 to G8 is the M3 Stuart (`light_tank_chassis_1939`, design percent 0, measured). It needs the tech `usa_1939_light_tank_chassis`. Claude gives the console line. Claude gives each expected number for the exact parts Adam uses, scaled by (1 + p), where p is the target design percent plus the new part's own percent. Claude prefers parts with percent 0.
T4.3 Each point has an expected result. A failed point stops the build, and Claude undoes the layer.

| # | What Adam does | Expected |
|---|---|---|
| G0 | Open a light and a medium premade tank in the designer | Opens with no new error; the earlier layers behave as before |
| G1 | Open one premade tank per hull class | Formerly empty special slots show the empty-slot picture; hover reads "None" |
| G2 | Open the part list of a special slot | Static analysis says None is offered. Adam reports yes or no |
| G3 | Swap None for a real part, then try to put None back | Swap works. Whether None returns follows G2 |
| G4 | Make a new design, leave one special slot empty | It will not save |
| G5 | Leave the radio slot empty | It saves |
| G6 | Refit the 0% M3 Stuart to a copy with a listed part in a None slot, and to a copy with Smoke Launchers there | The listed copy reads 99.0 IC more |
| G7 | Refit that listed copy to a copy with another listed part (also the −4% T1 Cunningham: repeat once) | M3 Stuart reads 200 IC (exact entry), not 100; the −4% tank reads 192.0 |
| G8 | Refit the listed copy to one with Smoke Launchers | Reads 101 IC more |
| G9 | Read `error.log` and `text.log` after start | No new missing-part, required-part, category, `can_convert_from`, "Invalid source module" or loc-key lines |
| G10 | Check the production cost of two named premade designs | Equal to their `new_ic` in `pre_dataset.json` |
| G11 | Start Germany or the Soviet Union and check the tank divisions | Equipped |
| G12 | Information only: duplicate a premade tank, give the copy another company, change nothing else, read the Conversion Cost | Claude computes the expected number first; a miss does not undo the layer |

T4.4 Open questions the gate answers (assumed, nobody checked): the designer shows and keeps a premade design that holds None; an unchanged design saves; the hover without `_desc` reads cleanly; the empty-slot picture looks right; a part with 37 entries loads; the exact entry beats the category entry (G7); refits into `rubber_padded_track_assembly` and `squeezebore_adaptor` may pay no rubber or tungsten, because the calculator skips a part's resources when an entry matches.
T4.5 AI check (slow, after about a year): England, Germany, the Soviet Union and the USA each have tank production. The pass line is a tank-production count at the same date as the pre-layer baseline, which Claude records before the apply. The game logs nothing for today's illegal AI radios, so "no error in the log" is no pass line. If the AI drops its templates, Claude gives each template a real part in place of None and asks Adam which part.
T4.6 If G1 fails, Adam decides: give premade designs real parts instead of None (branch H), or drop the layer. Claude shall not choose.
T4.7 Adam's other owed checks stay: the light-tank designer view, the sloping, armour and fee changes, and the Germany checklist.

## 5. Decisions of Adam, 2026-12-05

5.1 Decided: premade designs, including designs a research gives, keep None where a slot was empty before ("any premade tank design ... just keeps None module if they had nothing there before").
5.2 Decided: keep the older refit sentence on the core parts. ("no dont drop that")
5.3 Done at 17:03: the four amphibious drives read "Amphibious Drive".
5.4 Adam: "do the plan with as many helpers as you need", then (evening) "no need to hurry with the plan just do it properly". Helpers are read-only reviewers plus one builder per task. They shall not commit. The helper limit is lifted for this build only. Verification runs in full.
5.5 Decided (Adam, 2026-12-05, "Yes, visible"): None is visible in the designer, as the engine reading says (1.9). Reason given to Adam: it is the "looks like an empty slot" part he first asked for, and it changes no price. Not chosen: hidden None with real 0 IC parts (5.5.1) and a hand test first (Task 0).
5.5.1 Alternative H, not chosen: premade designs and AI templates get a real 0 IC part where they hold None. That would change their stats.
5.6 Decided (Adam, 2026-12-05, "Accept it"): the leftover printing of 1.1.1 stays. Task 1 gates on the floor. Not chosen: raise the refit fee from 1.0 to 2.0 (closes Spain and the Soviet Union on the tested shapes, doubles every refit's hull fee); narrow the company range of Spain and the Soviet Union (old-company floor to about −16.3% and −23.4%). Adam may order either later as a separate, reversible job.
5.7 For Adam to know: a swap between two fee parts scales whole, so a −35% company pays 130 IC for a swap, not 200 (2.1.1). Spec 15.2.3 and 9.7 said a removal never scales. Claude amends the spec in a new section 15.8.

## 6. Rules for the build

6.1 Claude shall not commit. Adam commits on his word.
6.2 Claude shall stop and ask Adam when any tool refuses or any check fails.
6.3 Claude shall run Python jobs at idle priority and keep other sessions' processes alone.
6.4 Claude shall not run the game's keyboard-and-mouse tools without Adam's go.
6.5 Claude shall rebuild each dataset right before it relies on it, because other sessions edit the same files.

Production security: the tools make no network calls and read no secrets. They write only to the mod and backups folders, each write guarded and undoable.

Estimate:
- Tasks: 4 (Task 4 needs Adam)
- New code: `special.py`, `feasibility.py`, promoted search copies, `samples.py` edit, `special_apply.py` and tests (size assumed, about 2,100 lines)
- Live runs by Adam: 1 gate, then the slow AI watch

## Appendix A. Definitions (alphabetical)

- **Add fee**: the price a refit pays to put a fee part into a slot.
- **AI template**: a computer-player tank design recipe in `common/ai_equipment`.
- **Audit parts**: the eight 0 IC special parts of the 2026-12-05 audit.
- **Design percent**: the cost percent of a design company and its parts; it scales entries.
- **Entry**: a `can_convert_from` block on a part. It sets a refit price from a named part or category.
- **Fee part**: one of the 25 listed and audit parts.
- **Floor**: the best printing margin of design pairs that keep every special part. No part fee changes it.
- **Gate**: a live test by Adam that decides whether the layer stays.
- **Hull**: a tank chassis, such as a light 1936 tank.
- **Layer**: one tool's set of edits, with its own undo.
- **Listed parts**: the 17 parts that cost 100 IC each way.
- **None**: the stand-in part `tank_special_none` that fills a special slot.
- **Premade design**: a tank design that a country's files create by script.
- **Printing**: a refit that costs less than a new tank minus the old tank.
- **Refit**: the upgrade of an old tank design into a new one for a price.
- **Removal fee**: the price a refit pays to take a part out (`dismantle_cost_ic`).
- **Special slot**: one of the six `special_type_slot_N` slots of a tank hull.

## Appendix B. Acronyms

- **AI**: artificial intelligence (the computer players).
- **BOM**: byte order mark, an invisible marker at the start of a text file.
- **ENG**: England (Britain).
- **GER**: Germany.
- **IC**: industrial capacity, the game's production cost unit.
- **NSB**: the tank tech file prefix of the mod.
- **SOV**: the Soviet Union.
- **SPR**: Spain.
- **USA**: the United States.
