# Tank Conversion Discount Implementation Plan

**Purpose.** This plan sets how to build the tank conversion discount in MFU-Updated, with a test for each step.
**Applies to.** The engineer who builds it, in the MFU-Updated mod only. Hearts of Oak 2 - Updated stays untouched (D12).
**Relies on.** The approved design (chapters 1 to 12 of the spec below) and the conversion study of 2026-11-29 to 2026-12-01.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A refit from a turreted tank to a casemate or open-top variant costs far less than a new build. The 13 samples come out at 35% to 44%. Nobody can print tanks without a design-company bonus. The production-line convert button works again. A same-family gun swap on a plain turreted tank costs about a third of a new tank (gun copies, D15). Plain turreted designs list only the gun copy and variants only the original gun (D15b).

**Architecture:** A stdlib Python generator in `tools/tank_conversion/` makes pure text transforms per file family. A guarded apply and revert command writes only allowed files. A static checker rebuilds the study calculator's dataset from the changed files and reruns the printing search. A live test (Task 2) gates all generator work. A gun layer (Tasks 8A to 8D) adds exact gun copies, two bars, unlock lines and design renames. Step 0b of Task 2 gates the gun layer.

**Tech Stack:** Python 3.14 standard library with `unittest`, git, HOI4 script text with CRLF line ends, and the study calculator. `pytest` is not installed.

**Spec:** [2026-12-01-tank-conversion-discount-design.md](../specs/2026-12-01-tank-conversion-discount-design.md). Chapter 12 holds the corrections found after approval. Where chapter 12 and an earlier chapter differ, chapter 12 wins.

## Global Constraints

- MFU-Updated only. Never write Hearts of Oak 2 - Updated or `dlc_load.json`. Adam's launcher loads Hearts of Oak 2 today. He enables MFU-Updated for every live check.
- Order of work: Task 1, then Task 2 (the gate), then Task 2b (D20), then Tasks 3 to 8, 8A to 8D and 9 to 11. Task 8E (howitzer copies) runs only after Adam's live check of the gun layer and his yes. Task 12 is dropped (D17). Task 1 comes first because its snapshot needs a tree without the Step 0 test lines. Chapters 12 and 13 of the spec win over earlier chapters.
- Files the tool may change: the two module files, `tank_chassis.txt`, the 16 files in `tc_paths.TECH_FILES`, the two `.gfx` files, the loc file and the design files that the gun rename plan lists (spec 13.7). Also the four light-casemate design sites in `tc_paths.LIGHT_SITE_FILES` (spec 6.1.6 and 12.6.1; ruling of 2026-12-02). It may also write `tools/tank_conversion/` and `docs/`.
- Task 2 also changes `interface/countryproductionlineview.gui`. Never touch `common/defines` (D16), a plane file, a ship module file or an upgrade file.
- Tick offset (D20, spec 13.9): Claude set it by hand in `common/units/equipment/upgrades/land_upgrades.txt` on 2026-12-02. Engine: `add_stats` `build_cost_ic = 0.3`, `add_average_stats` `build_cost_ic = -0.4`. Armor: `0.75` and `-1.0`. File sha256 `25bee5fd64530c94a5451cb02f0a9dc097e701030b60d6f70a3538739557407a`. The tools only read this file. New-build level prices stay 0.1 and 0.25. A level added in a refit costs 0.3 and 0.75.
- Every edited file keeps its CRLF line ends, its BOM state and every byte outside the edit. "CRLF only" means no bare LF and no bare CR.
- Edit with Python scripts that read and write bytes. Never use `sed`, PowerShell `Get-Content` or `Set-Content`, or any tool that normalises line ends.
- Run every Python command as `python -B ...` from absolute paths. Do not use `-I`: it breaks sibling imports. No `python -` stdin form, no `cd`, no installs, no read of `.env` or `.credentials.json`.
- Discount in integer tenths: `d10 = (17 * price10) // 10` with `price10 = round(price * 10)`. Examples: 115 gives 195, 40 gives 68, 130 gives 221. Print one decimal always (`19.5`, `22.0`).
- Kept share is 50% on every tank. The secondary-turret ban list is `anti_tank artillery rocket anti_air flame`. The removal fee is `dismantle_cost_ic = 1.5` on `tank_riveted_armor` and `compact_design`.
- Housing parts are the 16 casemate and open-top parts plus `oak_vickers_archer_mount`. The original keeps the cheapest price band, except the two light parts below.
- Light-hull tungsten (D19, spec 13.8): the clones of `tank_light_casemate_turret` and `tank_light_opentop_turret` at prices 40 and 45 (the 1934 and 1936 light hulls) carry `tungsten = -2` where the original reads `-3`. Steel and tank production stay as the original. The 40 band is therefore a clone (`_p40`), which makes 59 clones and 17 originals. `light_tank_chassis_1934` needs an explicit `module_slots` block (five inherit blocks). The legacy hulls and `amphibious_tank_chassis_1` keep the original part.
- Gun copies (D15, D15b; spec 13.2):
  - A copy is named `<gun>_p<price10>`. Its category is the family category plus `_p<price10>`. Its one entry is `module_category = <copy category>` with `convert_cost_ic = <fmt10(k10 - d10)>`. K is the original's same-family swap price, and `d10 = (17 * price10) // 10` as for housing.
  - Each copy carries one `forbid_equipment_type = { <every chassis type other than armor> }` block. The builder reads the list from the dataset. Expected `anti_tank artillery rocket anti_air flame amphibious`.
  - Each original gun that a plain turreted design can mount gets one `forbid_equipment_type_exact_match = armor` line. Variant-only guns (howitzers, anti-air cannons, the rocket mortar) and `lc_` guns get neither a copy nor a bar in Tasks 8A to 8D. Nor do the guns in `tc_guns.uncovered_guns` (today `heavy_smoothbore_cannon`, unlocked only by a special project; ruling of 2026-12-03).
  - A shared copy takes the cheapest price among the chassis that share its turret. The plan stops and reports when a count in Task 8A differs by more than 10% from its estimate.
- These keep their text (D13): the six `is_archetype = yes` blocks, `land_cruiser_chassis`, `land_cruiser_chassis_1`, `amphibious_tank_chassis_1` and the 15 legacy chassis.
  - Ruling of 2026-12-02 (Task 6 review): `amphibious_tank_chassis_1` keeps its text in the housing layer (Tasks 5 to 7) only. Spec 13.2.4 puts it in gun scope, and chapter 13 wins. So Task 8B may replace its `inherit` line with an explicit block and add gun copy lines to it.
- Data lives outside the repo in `C:/Users/adamg/Documents/hoi4-mod-backups/tank_conversion/`. Create folders with `exist_ok`.
- No commit and no push unless Adam asks. A task's checkpoint is its Files line, staged by explicit path, never `git add -A`.
- The other session's hull-research plan edits the same 15 files (`NSB_armor.txt`, the 13 country files and `Tank_modules.txt`; measured by the Task 7 review). The apply command refuses when any file changed under it.
  - Revert is all-or-nothing: one later edit to any applied file blocks it for all files (Task 9 review, measured). So the Task 11 report shall say that revert must run before that session edits those 15 files again. Recovering one file after that follows Task 11 Step 3: diff the aside copy against both `APPLY_DIR/original/<path>` and `APPLY_DIR/applied/<path>` (final-fix re-review, 2026-12-03).
- Every test file imports `tests/helpers.py`. Tests that read the mod read the pristine snapshot (Task 1), never the live tree. The suite then still passes after Task 11.
- Label every result: measured, worked out (static), or assumed (nobody checked). Say "done" or "passed" only after a command showed it.

## Review Focus

1. **Odd whitespace and line ends.** 30 unlock lines use 12 spaces. `Tank_modules.txt` line 42 has a trailing space. One Vickers tech has an inline block. Two open-top lines use 8 spaces. One medium `_late` block closes with 4 spaces. Fourteen tech files end without a final line end: the 13 `NSB_<TAG>_armor.txt` files and `Tank_modules.txt` (measured, Task 3 review).
   - Tests: `test_insert_copies_indent_and_crlf`, `test_roundtrip_without_final_eol` (Task 3), `test_unlock_inline_block` (Task 7).
2. **Float rounding of the discount.** 13.0 must give 22.1.
   - Test: `test_discount_tenths_no_float_error` (Task 4).
3. **Inheriting chassis, archetypes, legacy and land cruiser chassis.** Edits reach the first kind and never the others.
   - Tests: `test_inherit_chassis_gets_explicit_block`, `test_archetype_legacy_amphibious_untouched` (Task 6).
4. **Designs that name a housing part or a secondary turret.** The M3 Lee stays valid. The five invalid ones stay byte-identical.
   - Tests: `test_m3_lee_patched`, `test_other_design_sites_untouched` (Task 7).
5. **A changed file, a failure halfway, a second run, a revert.** Another session's edit must survive every path.
   - Tests: `test_apply_refuses_changed_file`, `test_rollback_spares_foreign_edit`, `test_second_apply_refuses`, `test_revert_restores_bytes` (Task 9).
6. **Printing that a formula would miss.** The checker reads the changed files.
   - Test: `test_from_files_matches_design_table` (Task 10).
7. **A gun slot that ends up empty, doubled or stacked.** Originals are barred on plain designs and copies on variants. Every reachable plain chassis keeps a gun for each turret option. No variant offers a copy. A refit into a variant never gets both discounts.
   - Tests: `test_plain_chassis_always_offered_a_gun`, `test_variant_roles_offer_no_copy` (Task 8A), `test_checker_fails_on_empty_gun_slot`, `test_stack_class_not_positive` (Task 10).
8. **A design that still names an original gun on a plain chassis.** It would become invalid.
   - Tests: `test_no_plain_design_names_original_gun` (Task 8C), `test_checker_fails_when_plain_design_names_original_gun` (Task 10).
9. **Light-hull tungsten reaching the wrong hull, or the wrong clone.** Only prices 40 and 45 of the two light parts carry `tungsten = -2`. The legacy hulls and `amphibious_tank_chassis_1` keep the original part.
   - Tests: `test_light_hull_overrides` (Task 4), `test_light_hull_clone_tungsten_override`, `test_other_clones_keep_original_resources` (Task 5), `test_checker_fails_on_wrong_light_tungsten` (Task 10).
10. **A design whose tick offset does not cancel.** A design that lists only one NSB upgrade, or a tank part with an averaged build price, would change new-build prices. A calculator that prices refit levels at the new-build price would hide printing.
   - Tests: `test_offset_keeps_new_build_prices`, `test_refit_added_levels_cost_three_times` (Task 2b), `test_checker_fails_on_broken_tick_offset` (Task 10).

---

## File Structure

| Path under `tools/tank_conversion/` | Responsibility |
|---|---|
| `tc_paths.py` | Constants and the MFU root guard. |
| `tc_dataset.py` | Build, load and snapshot the dataset; run calculator scripts. |
| `calc/` | The study calculator, copied and path-free. |
| `tc_text.py` | Bytes-safe text helpers and `PreconditionError`. |
| `tc_model.py` | The clone plan. |
| `tc_modules.py`, `tc_chassis.py`, `tc_techs.py`, `tc_assets.py` | One transform per file family. |
| `tc_guns.py` | The gun copy plan: copies, shared copies, offers, renames (Task 8A). |
| `tc_gunmods.py` | Gun module, chassis list and turret grant transforms (Task 8B). |
| `tc_designs.py` | Unlock lines for copies and design renames (Task 8C). |
| `tc_apply.py` | `plan`, `apply`, `revert`, `status` with the hash guard. |
| `tc_check.py` | Static checks of design chapter 9.2. |
| `tests/` | `unittest` files and `helpers.py`. |

Run all tests with `python -B -m unittest discover -s <root>/tools/tank_conversion/tests -p "test_*.py" -v`. Each test file starts with `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))`.

---

## Task 1 — Scaffold, calculator copy, snapshot, baseline

**Files:** Create `tools/tank_conversion/tc_paths.py`, `tc_dataset.py`, `calc/` (11 copied files, plus `from_files.py` in Task 10), `calc/baseline.py`, `tests/helpers.py`, `tests/test_dataset.py`.

**Copy source.** The session scratchpad `C:/Users/adamg/AppData/Local/Temp/claude/0afd38b5edfc2fa5/5215e92c-43ec-4aaf-944b-679785b5e505/scratchpad/`. The 11 files import only each other and the standard library (measured for the first 10; `gunscan.py` imports `pkg`, `concurrent.futures` and the standard library, assumed, nobody checked). Flatten them into `calc/`. Do this copy first, because the scratchpad can be wiped.
- `conv/pdx.py`, `conv/build_dataset.py`
- `conv/turdisc/eng.py`, `conv/turdisc/search.py`, `conv/turdisc/samples.py`
- `q3/threat.py`, `q3/gapscan.py`, `q3/tiers.py`, `q3/pkg.py`, `q3/pkgsamples.py`, `q3/gunscan.py` (the gun-class search of spec 13.2.7)

**Interfaces:**

`tc_paths` constants and functions:

| Name | Meaning |
|---|---|
| `MOD_ROOT: Path` | Env `TC_MOD_ROOT`, else `Path(__file__).resolve().parents[2]`. |
| `BACKUP_ROOT` | `C:/Users/adamg/Documents/hoi4-mod-backups/tank_conversion`. |
| `SNAPSHOT_ROOT`, `DATASET_DIR`, `APPLY_DIR` | `BACKUP_ROOT` subfolders `pristine`, `dataset`, `apply`. |
| `SOURCE_DIRS: tuple[str, ...]` | `common/units`, `common/technologies`, `common/special_projects`, `common/ai_equipment`, `common/scripted_effects`, `common/national_focus`, `common/decisions`, `history`, `events`. |
| `ASSET_FILES` | The two `.gfx` files and the loc file. |
| `MODULE_FILES: tuple[str, str]`, `CHASSIS_FILE`, `LOC_FILE` | The paths of design 6.6.1. |
| `GFX_FILES: dict[str, str]` | Keys `main` and `vickers`. |
| `TECH_FILES: tuple[str, ...]` | `NSB_<TAG>_armor.txt` for BUL CAN FRA GER HUN ITA JAP POL ROM SLO SOV UK USA, plus `NSB_armor.txt`, `Tank_modules.txt`, `zzz_oak_vickers_hidden_techs.txt`, all under `common/technologies/`. |
| `ALLOWED_PATHS: frozenset[str]` | Module, chassis, tech, gfx and loc files only. Not the `.gui`, not `docs/`, not `tools/`. |
| `assert_mfu_root(root: Path) -> None` | Raises `ValueError` unless `root.name == "MFU-Updated"`. |
| `ensure_dir(p: Path) -> Path` | `mkdir(parents=True, exist_ok=True)`, returns `p`. |

`tc_dataset` functions:

| Function | Meaning |
|---|---|
| `build(root: Path, out: Path) -> Path` | Runs `calc/build_dataset.py --mod <root> --out <out>` with `sys.executable -B`. Raises on a non-zero exit. |
| `load(path: Path) -> dict` | Loads the JSON. |
| `snapshot(root: Path, dest: Path = SNAPSHOT_ROOT) -> None` | Copies `SOURCE_DIRS` and `ASSET_FILES` and writes `snapshot.json` with SHA-256 hashes. Raises `ValueError` if a housing part already has a `can_convert_from` entry. |
| `run_calc(script: str, ds_path: Path) -> dict` | Runs `calc/<script>.py --ds <path> --json` in a subprocess and parses its JSON. |

- CLI: `python -B tc_dataset.py build --root R --out F` and `python -B tc_dataset.py snapshot [--root R]`.
- `tests/helpers.py` offers `crlf(text) -> str`, `pristine_root() -> Path` (raises `unittest.SkipTest` without a snapshot), `pristine_ds() -> dict` (builds `DATASET_DIR/pristine.json` from the snapshot once), `tmp_root(testcase) -> Path` (a temp folder named `MFU-Updated`, removed at cleanup) and `write_tree(root, files) -> None`.
- Calculator process rule: `eng.py` reads its dataset once at import. Every calculator entry point runs in its own subprocess with env `TC_DATASET` set. No tool code imports `eng` directly.
- `calc/baseline.py --ds PATH --out FILE [--json]` writes JSON with three keys:
  - `today_shares`: 13 pairs `[label, percent]` in chapter-11 order.
  - `invalid_designs`: sorted strings `source|file|name|type` of designs with problems.
  - `new_build_ic`: label to IC for the 13 variants.

- [ ] **Step 1: Write the failing tests** in `tests/test_dataset.py`. Expect FAIL.
  - `test_dataset_builds_from_pristine`: 17 housing modules, 656 chassis, non-empty designs.
  - `test_unreachable_chassis_are_the_15`: the 15 legacy names of spec 6.1.8 have empty `unlocked_by`.
  - `test_root_guard_refuses_other_names`.
  - `test_baseline_today_shares`: the 13 shares round to 106, 106, 106, 115, 93, 110, 110, 110, 143, 113, 98, 109, 97.
  - `test_two_datasets_two_answers`: `run_calc` on two different dataset files gives different baselines.
  - `test_dataset_has_gun_data`: every module row holds its `allowed_module_categories` per slot (the turret grants), `forbid_equipment_type`, `forbid_equipment_type_exact_match` and its `can_convert_from` entries. Every chassis row holds its `type`, its allowed categories per slot, and `module_slots = inherit` with its archetype. The 25 swappable guns of spec 13.2.2 are found.
- [ ] **Step 2: Copy and de-path the calculator.**
  - `eng.py` reads `TC_DATASET` once.
  - `build_dataset.py` takes `--mod` and `--out` instead of its hard-coded paths.
  - Every script inserts its own folder and `tools/tank_conversion` into `sys.path`.
  - Rewrite the sibling-path lines in `threat.py`, `gapscan.py` and `tiers.py` to the module's own folder.
  - Stop scripts from writing beside themselves (`threat.json`, `gapscan.json`).
  - If the dataset lacks any field named in `test_dataset_has_gun_data`, add it to `build_dataset.py`. Keep every existing field and value unchanged.
- [ ] **Step 3: Implement** `tc_paths.py`, `tc_dataset.py`, `tests/helpers.py` and `calc/baseline.py`.
- [ ] **Step 4: Snapshot.** The live tree must have no Step 0 line. Run `python -B tools/tank_conversion/tc_dataset.py snapshot`. Then run the tests of Step 1. Expect PASS.
- [ ] **Step 5: Reproduce the study.** Run `calc/pkgsamples.py` in a subprocess with `TC_DATASET` set to the pristine dataset. Expect the 13 package shares at share 0.50: 35, 37, 36, 40, 35, 39, 41, 40, 44, 39, 34, 36, 38. Record the run as measured (this PC, today).
- [ ] **Step 6: Baseline.** Run `python -B calc/baseline.py --ds <pristine.json> --out C:/Users/adamg/Documents/hoi4-mod-backups/tank_conversion/baseline.json`. Expect 35 invalid designs (measured 2026-12-01).

---

## Task 2 — Gate: convert button back, Step 0 test (Adam runs it)

**Files:** Modify `interface/countryproductionlineview.gui` (two `position` lines). Modify (temporary) `common/units/equipment/modules/00_tank_modules.txt` (the Step 0 line and the two Step 0b lines).

**Interfaces:** Produces a go or no-go from Adam. Tasks 3 to 11, including 8A to 8D, start only on a go. Items (d) and (e) gate only the gun tasks 8A to 8E.

- [ ] **Step 1: Move the two convert buttons.** Use a byte-exact Python script.
  - The `buttonType` named `convert` in `production_military_line_entry` (line 2236 today) and the one in `production_military_line_entry_collapsed` (line 2552) both read `position = { x=-100 y=30 }`. Assert that text first.
  - Change the expanded one to `position = { x=324 y=3 }` and the collapsed one to `position = { x=7 y=30 }`. These come from file geometry (worked out); Adam's in-game look decides.
  - Never delete these buttons. The engine requires them.
  - Fallbacks if a spot collides: expanded `x=6 y=52`, collapsed `x=33 y=30`.
- [ ] **Step 2: Add the Step 0 line.** In `tank_medium_casemate_turret_early`, add `can_convert_from = { module_category = tank_medium_turret_type convert_cost_ic = -19.5 }` as one line (2 tabs, CRLF) before the closing brace.
- [ ] **Step 2b: Add the two gun bar test lines** (spec 13.6.1). From the pristine dataset pick two swappable guns that carry `allow_equipment_type = rocket` and that the dataset marks legal on both the plain role and the assault gun (rocket) role of `medium_tank_chassis_1940`, with the three-man turret and the early casemate. A tank destroyer only offers `anti_tank` guns (spec 13.6.4), so it cannot test them. (Corrected after the first live run, 2026-12-02. The two guns in the tree, Small Cannon and Close Support Gun, already carry the `rocket` tag.) Neither may be the Light HV cannon `tank_high_velocity_cannon` of the Step 4 setup. Name both guns in the report to Adam.
  - Gun X gets one line `forbid_equipment_type = { anti_tank artillery rocket anti_air flame amphibious }`.
  - Gun Y gets one line `forbid_equipment_type_exact_match = armor`.
  - Each line goes after the gun block's `sfx =` line (2 tabs, CRLF). Assert first that the block has neither key.
- [ ] **Step 3: Check the edits.** Run `git -C <root> diff -U0 -- interface/countryproductionlineview.gui common/units/equipment/modules/00_tank_modules.txt`. Expect two changed lines in the `.gui`, the three test lines (Step 0 and Step 0b), and the existing drive-fix hunk.
- [ ] **Step 4: Adam tests** with MFU-Updated enabled, after one restart. The conversion price shows in the production line's "Convert from Stockpile" popup ("Order of conversion: N of VARIANT with cost: X").
  - Setup: a production line for the casemate version (tank destroyer or assault gun) of the 1940 medium chassis with the Light HV cannon. The new design stays at upgrade level 0, or no higher than the old tank's.
  - Setup: old Pz III H layout tanks (Light HV cannon, three-man turret) in stock, marked obsolete. Console: `ae <amount> <equipment name>`.
  - Report (b): the cost shows near 5.9 IC. Without the line it shows 28.4 (worked out, static).
  - Report (c): `error.log` shows no new error.
  - Report (a): the button is visible and clickable, and nothing overlaps it.
  - Report (d): gun X is offered on a plain turreted design and refused on an assault gun design (rocket role).
  - Report (e): gun Y is offered on an assault gun design and refused on a plain turreted design. The first live run already showed the plain refusal in `error.log` (spec 13.6.5).
  - Report (f): with a mature line of the new design and an obsolete old design in stock, switching convert on leaves the efficiency bar unchanged, and the line's speed tooltip shows no conversion speed entry (spec 13.6.2).
  - Report (g): a fighter line and an infantry line show no convert icon. Note what one ship line shows (spec 13.6.3).
  - The gate for Tasks 3 to 8 and 9 to 11 is (b) and (c). Items (d) and (e) gate only Tasks 8A to 8E: if either fails, build and apply without the gun layer (`--no-guns`) and return to Adam about the guns. Ruling of 2026-12-03 (Task 8B review): the tools of Tasks 8A to 8D may be built and reviewed before (d) and (e), because they change nothing in the game until Task 11. Task 11 applies with guns only after (d) and (e) pass; otherwise it applies with `--no-guns`. Task 8E still waits for (d), (e) and Adam's yes. Items (a), (f) and (g) never block. The fix for (a) is a new `position` line.
- [ ] **Step 5: Remove the test lines, pass or fail.** `git diff -U0` of `00_tank_modules.txt` must then show only the drive-fix hunk. Keep the button edit. On a fail (28.4, a huge number or 0), stop and return to Adam (spec 9.1.2). Do not start Task 3.

---

## Task 2b — Tick offset in the dataset and the calculator (D20)

**Files:** Modify `tools/tank_conversion/calc/build_dataset.py`, `calc/eng.py`, every `calc/` script that prices a refit-added level, and `tests/helpers.py`. Create `tests/test_tick_offset.py`. Outside the repo: rename the pre-D20 data, take a new snapshot and rebuild the baseline.

**Why.** Spec 13.9.7. Today the builder ignores `add_average_stats`, and `eng.py` hard-codes 0.1 and 0.25 per level. On the new snapshot the builder would read 0.3 and 0.75 as new-build prices. The calculator would also price refit levels at the new-build price and so miss the dearer refit.

**Interfaces:**
- Consumes: Task 1's `tc_dataset.snapshot`, `tc_dataset.build`, `run_calc`, `helpers.pristine_ds`, `calc/baseline.py`, and `eng.design`, `eng.conv`, `eng.new_ic`, `eng.UPS`.
- Produces:
  - Each upgrade row in the dataset holds `add_average_stats` as a dict, empty when the file has none.
  - A design's new-build price adds the averaged term. That term is the sum over upgrades of level × averaged value, divided by the number of upgrades in the design's list that carry that averaged stat.
  - `eng.py` exposes `ENG_U`, `ARM_U` (new-build price per level) and `ENG_R`, `ARM_R` (refit price per added level). It derives them from the two NSB upgrade rows: `_R = add`, `_U = add + average / 2`. The 2 holds because every tank design lists both upgrades (spec 13.9.3). On a dataset without averaged values the `_R` and `_U` pairs are equal.
  - Every `calc/` use of a per-level price is a new-build term or a refit term. Refit-added levels use `_R`. New-build terms keep `_U`, for example `upg_full` in `search.py`. The report lists each use and its class.
  - `helpers.pristine_ds_path` rebuilds the dataset when it is older than the snapshot or older than any `calc/*.py` file (Task 1 parked Minor 1).

- [ ] **Step 1: Move the pre-D20 data aside.** Rename, never delete, under `BACKUP_ROOT`: `pristine` to `pristine_pre_d20`, `dataset/pristine.json` to `dataset/pristine_pre_d20.json`, `baseline.json` to `baseline_pre_d20.json`. Refuse when a target name exists.
- [ ] **Step 2: Take the new snapshot.**
  - Preconditions: `00_tank_modules.txt` holds no Step 0 line (no `-19.5`). `land_upgrades.txt` hashes to the D20 sha256 in Global Constraints.
  - Run `git -C <root> status --short` and list every file that is not this plan's. Hash the 16 technology files and `tank_chassis.txt` twice, a minute apart. Stop if any hash moves.
  - Run `python -B tools/tank_conversion/tc_dataset.py snapshot`.
- [ ] **Step 3: Write the failing tests** in `tests/test_tick_offset.py`. Expect FAIL.
  - `test_dataset_reads_average_stats`: in the new pristine dataset `tank_nsb_engine_upgrade` reads add `build_cost_ic` 0.3 and averaged −0.4. `tank_nsb_armor_upgrade` reads 0.75 and −1.0.
  - `test_eng_level_prices`: in a subprocess with `TC_DATASET` set, `ENG_U` 0.1, `ARM_U` 0.25, `ENG_R` 0.3, `ARM_R` 0.75, each within 1e-9.
  - `test_offset_keeps_new_build_prices`: copy the new snapshot to `helpers.tmp_root`. Replace its `land_upgrades.txt` with `BACKUP_ROOT/tick_offset_test/land_upgrades.txt.before`, after asserting sha256 `21166b9a944492ac5989b5d15fde8f8396ad40295577e5cf1b9cd354b8d6f7f2`. Build both datasets. Every design's new-build IC is equal within 1e-9. On the copy `ENG_R == ENG_U == 0.1` and `ARM_R == ARM_U == 0.25`. The report gives the design count.
  - `test_refit_added_levels_cost_three_times`: Panzer II Ausf.a (`light_tank_chassis_1936`, engine 3, armor 2) to `light_tank_destroyer_chassis_1936` with its own modules, `turret_type_slot` = `tank_light_casemate_turret` and `main_armament_slot` = `tank_high_velocity_cannon`. With today's modules (`eng.base_mods()`):
    - at engine 3, armor 2: conversion 15.90 and new 15.80 (measured live, Adam's designer, 2026-12-02);
    - at engine 13, armor 12: conversion 26.40 and new 19.30 (worked out, static, `q9/marder_f3.py`);
    - at engine 0, armor 0: conversion 15.90 and new 15.00 (lowering stays free).
  - Each skips with a named reason when its backup file or snapshot is missing.
- [ ] **Step 4: Run** `test_tick_offset.py`. Expect FAIL.
- [ ] **Step 5: Implement** the Interfaces above. Keep every other dataset field and value unchanged.
- [ ] **Step 6: Run** `test_tick_offset.py`. Expect PASS.
- [ ] **Step 7: Rebuild the baseline.** Run `python -B calc/baseline.py --ds <new pristine.json> --out C:/Users/adamg/Documents/hoi4-mod-backups/tank_conversion/baseline.json`. Expect 35 invalid designs. Expect `new_build_ic` and `today_shares` equal to `baseline_pre_d20.json`.
- [ ] **Step 8: Run the whole suite** and `calc/pkgsamples.py` on the new dataset. Expect every test PASS and the 13 package shares of Task 1 Step 5. A number that moves goes in the report with its old and new value and the reason. Change a test's expected value only when refit-added levels at 0.3 and 0.75 explain the move.

---

## Task 3 — Text helpers

**Files:** Create `tools/tank_conversion/tc_text.py`, `tests/test_text.py`.

**Interfaces:**

| Name | Meaning |
|---|---|
| `class PreconditionError(Exception)` | Raised when a transform finds an already-changed or unexpected input. |
| `read_text(path) -> str`, `write_text(path, text) -> None` | UTF-8 with `errors="surrogateescape"`. No newline translation. BOM kept as `\ufeff`. |
| `@dataclass(frozen=True) class Block: name: str; start: int; open: int; end: int` | `start` is the first character of the key, `open` the `{`, `end` one past the matching `}`. |
| `find_block(text, name, start=0, end=None) -> Block \| None` | Finds `name = {` with `name` as a key at the start of a line after indent. Braces in `#` comments and `"` strings do not count. |
| `all_blocks(text, start=0, end=None) -> list[Block]` | Direct children shaped `key = {`. |
| `line_start`, `line_end`, `indent_of`, `detect_eol` | `line_end` returns the index after the EOL. `indent_of(text, offset) -> str`. |
| `insert_lines_after(text, offset, lines, indent) -> str` | Adds each line with `indent` and the file's EOL after the line holding `offset`. |
| `insert_lines_before_close(text, block, lines, indent) -> str` | The same, just before the line that holds the block's closing brace. |

- [ ] **Step 1: Write the failing tests** with CRLF fixtures. Expect FAIL.
  - `test_find_block_skips_braces_in_comments_and_strings`
  - `test_find_block_nested_and_inline`
  - `test_find_block_ignores_key_inside_other_value`
  - `test_insert_copies_indent_and_crlf`: calls `indent_of` on a 12-space neighbour, a tab neighbour and a neighbour with a trailing space, then `insert_lines_after`.
  - `test_insert_before_close_four_space_brace`
  - `test_roundtrip_bom_and_cr`
  - `test_roundtrip_without_final_eol`
- [ ] **Step 2: Implement.** One scanner that tracks comment and string state. No regex over whole blocks.
- [ ] **Step 3: Run** `test_text.py`. Expect PASS.
- [ ] **Step 4: Smoke on the snapshot.** `find_block` finds `tank_medium_casemate_turret_early` in `00_tank_modules.txt` exactly once, and its first line starts with the key.

---

## Task 4 — Clone model

**Files:** Create `tools/tank_conversion/tc_model.py`, `tests/test_model.py`.

**Interfaces:** Consumes the `tc_dataset.load` output. Keys used: `modules[n].category`, `forbid_equipment_type`, `forbid_equipment_type_exact_match`; `chassis[n].stats.build_cost_ic`, `slots`, `unlocked_by`, `is_archetype`, `role_of`, `type`.

| Name | Meaning |
|---|---|
| `tenths(price: float) -> int` | `round(price * 10)`. |
| `discount10(price10: int) -> int` | `(17 * price10) // 10`. |
| `fmt10(t: int) -> str` | `"19.5"`, `"22.0"`. |
| `RESOURCE_OVERRIDES: dict[tuple[str, int], tuple[tuple[str, int], ...]]` | Keys `(part, price10)`: `("tank_light_casemate_turret", 40)`, `("tank_light_casemate_turret", 45)`, `("tank_light_opentop_turret", 40)`, `("tank_light_opentop_turret", 45)`. Each value is `(("tungsten", -2),)` (D19). |
| `turreted_categories(ds) -> frozenset[str]` | Categories of modules whose category contains `turret`, not `secondary`, and neither `casemate` nor `opentop`. Seven: light, medium, medium improved three-man, medium advanced, Vickers, heavy, heavy advanced. |
| `Variant` (frozen dataclass) | Fields `part`, `price10`, `name`, `category`, `d10`, `sources: tuple[str, ...]`, `chassis: tuple[str, ...]`, `resources: tuple[tuple[str, int], ...]` (from `RESOURCE_OVERRIDES`, else empty). Property `is_clone` is `name != part`. |
| `ClonePlan` (frozen dataclass) | Fields `variants`, `chassis_swaps: dict[str, dict[str, str]]`, `unreachable: tuple[str, ...]`. Methods `variant(part, chassis) -> Variant` and `clones_of(part) -> tuple[Variant, ...]`. |
| `build_plan(ds: dict) -> ClonePlan` | Builds the plan. |

Rules for `Variant`:
- `name` is `part` at the cheapest price of that part, else `f"{part}_p{price10}"`. A variant with `resources` is always a clone, also at the cheapest price (D19).
- `category` is the part's category at the cheapest price, else the category with `_type` replaced by `f"_p{price10}_type"`. A variant with `resources` always gets the `_p` form.
- `sources` are the sorted turreted categories in the turret slot of the chassis that offer the variant.
- `chassis` are base chassis names, never role copies.

Rules for `ClonePlan`:
- `variants` and `clones_of` are ordered by part, then ascending `price10`.
- `chassis_swaps[chassis]` maps an original category to its clone category, for chassis above the part's cheapest band and for chassis whose variant carries `resources` (D19).

Scope rule, used for the plan and for `unreachable`. A chassis can mount a part when both hold:
- Some role is legal. A role is plain `armor`, or `armor` plus a role copy's last type. It is legal when the types do not meet the part's `forbid_equipment_type` and plain `armor` does not meet its exact-match forbid.
- The chassis' `turret_type_slot` allows the part's category.

A chassis is in scope when it can mount the part. It must also be tech-unlocked (`unlocked_by` non-empty), not `is_archetype`, not a role copy and not `land_cruiser_chassis*`. `unreachable` applies the same mount test to chassis with no tech unlock. It gives 15 names, sorted.

- [ ] **Step 1: Write the failing tests** against `helpers.pristine_ds()`. Expect FAIL.
  - `test_clone_counts_match_design_table`: per part, the price lists in tenths below; 59 clones and 17 originals in all. The two light non-late parts list their 40 band as a clone (D19), so each has eight clones.
  - `test_light_hull_overrides`: the variants at 40 and 45 of `tank_light_casemate_turret` and `tank_light_opentop_turret` are clones with `resources == (("tungsten", -2),)`. Every other variant has `resources == ()`. `light_tank_chassis_1934` and `light_tank_chassis_1936` swap to them. The legacy hulls and `amphibious_tank_chassis_1` keep the original.
    - `tank_light_casemate_turret`, `tank_light_opentop_turret`: 40 45 50 55 65 70 80 90
    - both light `_late` parts: 100 105
    - `tank_medium_casemate_turret_early`, `tank_medium_opentop_turret_early`: 61 73 91 104 115
    - both plain medium parts: 127 130 136
    - both medium `_late` parts: 131 158 170
    - both special medium parts: 91
    - `tank_heavy_casemate_turret`, `tank_heavy_opentop_turret`: 190 200 235 244 257 310 348 366 377 398
    - both heavy `_late` parts: 268 278 290 300
    - `oak_vickers_archer_mount`: 73 130
  - `test_discount_tenths_no_float_error`: `discount10(130) == 221`, `discount10(115) == 195`, `discount10(40) == 68`, `fmt10(220) == "22.0"`.
  - `test_names_and_categories`: the 1940 medium early casemate is `tank_medium_casemate_turret_early_p115` with category `tank_medium_casemate_turret_early_p115_type`. The archer clone category is `oak_vickers_opentop_turret_p130_type`.
  - `test_clone_categories_keep_search_words`: each contains `turret` and `casemate` or `opentop`, and never `secondary`.
  - `test_turreted_categories_are_seven`
  - `test_sources_are_turreted_categories_on_offering_chassis`
  - `test_unreachable_is_the_15`
  - `test_skipped_chassis_have_no_swaps`: no archetype, `land_cruiser_chassis*`, `amphibious_tank_chassis_1` or legacy chassis.
  - `test_early_casemate_swaps`: swaps sit on `_1936 _1938 _1938_b _1939 _1940 _1940_b _1940_c _1940_d` only. `medium_tank_chassis_1934` keeps the original.
- [ ] **Step 2: Implement** `tc_model.py`. Find housing parts by category words. Read prices as `tenths(float(c["stats"]["build_cost_ic"]))`.
- [ ] **Step 3: Run** `test_model.py`. Expect PASS. If a count differs from the design table, stop and report the chassis behind it.

---

## Task 5 — Module files transform

**Files:** Create `tools/tank_conversion/tc_modules.py`, `tests/test_modules.py`.

**Interfaces:** Consumes `tc_text` (`find_block`, `insert_*`, `PreconditionError`) and `tc_model` (`ClonePlan`, `Variant`, `fmt10`). Produces `transform_modules(main: str, vickers: str, plan: ClonePlan) -> tuple[str, str]`: the new text of `00_tank_modules.txt` and `zzz_oak_vickers_modules.txt`. It raises `PreconditionError` when a housing part already has a `can_convert_from` line or a clone name exists.

Rules, in this order:
1. **Clone blocks.** Cut each clone from the untouched original block (key line to closing brace line). Replace the module key and the `category =` value only. For a variant with `resources`, also set each named resource inside the clone's `build_cost_resources` block (`tungsten = -3` becomes `tungsten = -2`, keeping the line's indent and ending); raise `PreconditionError` when the original block has no such line. Insert all clones of a part right after the original, in `clones_of` order.
2. **Discount lines.** In every variant (original and clones), for each category in `variant.sources`, insert before the closing brace these four lines. Sources go in sorted order.
   - `\t\tcan_convert_from = {`
   - `\t\t\tmodule_category = <source>`
   - `\t\t\tconvert_cost_ic = -<fmt10(d10)>`
   - `\t\t}`
3. **Secondary ban.** The nine blocks are `secondary_turret_hmg`, `_hmg_small`, `_hmg_big`, `secondary_turret_small_cannon_small`, `secondary_turret_small_cannon`, `secondary_turret_small_cannon_big`, `secondary_cannon_support_cannon_small`, `secondary_cannon_support_cannon`, `secondary_cannon_support_cannon_big`. After each `sfx =` line insert `\t\tforbid_equipment_type = { anti_tank artillery rocket anti_air flame }`. Raise if the block already has a `forbid_equipment_type`.
4. **Removal fee.** In `tank_riveted_armor` and `compact_design`, after the `xp_cost = 0` line insert `\t\tdismantle_cost_ic = 1.5`.
5. Do not touch `amphibious_drive`. The drive fix is already in the file.

- [ ] **Step 1: Write the failing tests.** Expect FAIL.
  - `test_clone_is_copy_with_two_replacements` (an override clone also changes its named resource lines)
  - `test_light_hull_clone_tungsten_override`: `tank_light_casemate_turret_p40` reads `steel = -2`, `tungsten = -2`, `tank_production = -2`. `tank_light_opentop_turret_p45` reads `steel = -3`, `tungsten = -2`, `tank_production = -2`.
  - `test_other_clones_keep_original_resources`: `tank_light_casemate_turret_p50` and every medium and heavy clone read the original resource lines. The originals are unchanged.
  - `test_clone_does_not_copy_discount_lines`
  - `test_discount_block_exact_text`: the early casemate at price 115 with source `tank_medium_turret_type` ends with `convert_cost_ic = -19.5`.
  - `test_every_variant_gets_one_block_per_source`
  - `test_clones_follow_original_in_price_order`
  - `test_late_medium_casemate_four_space_close`
  - `test_secondary_ban_inserted_once_per_part`
  - `test_removal_fee_inserted`
  - `test_precondition_second_run_raises`
  - `test_only_additions_on_snapshot_files`: a line diff of the snapshot files against their output shows additions only, and CRLF only.
  - `test_light_late_clone_has_no_extra_keys`
- [ ] **Step 2: Implement.** Apply edits from the end of the file to the start, so offsets stay valid.
- [ ] **Step 3: Run** `test_modules.py`. Expect PASS.

---

## Task 6 — Chassis transform

**Files:** Create `tools/tank_conversion/tc_chassis.py`, `tests/test_chassis.py`.

**Interfaces:**
- `transform_chassis(text: str, plan: ClonePlan) -> str`.
- `turret_allowed(text: str, chassis: str) -> list[str]`: the categories of `turret_type_slot`, resolved through `archetype` when the block says `module_slots = inherit`.

Rules:
1. For each chassis in `plan.chassis_swaps` with its own `module_slots = { ... }`, replace the original category line inside `turret_type_slot` with the clone category. Keep the indent and any trailing `# ...` comment (four Vickers lines carry `# Vickers MIO module`). Touch no other slot.
2. For each such chassis that says `module_slots = inherit`, replace that line with an explicit block. Copy it verbatim from the archetype named in its `archetype =` line, with the same swaps. These are `light_tank_chassis_1934` (D19), `heavy_tank_chassis_1936`, `heavy_tank_chassis_1939`, `heavy_tank_chassis_1939_b` and `super_heavy_tank_chassis_1934`.
3. Leave every `is_archetype = yes` block, `amphibious_tank_chassis_1`, `land_cruiser_chassis*` and the 15 legacy chassis byte-identical.

- [ ] **Step 1: Write the failing tests.** Use CRLF fixtures (an archetype, an explicit chassis, an inheriting chassis, a commented line, a legacy chassis), then the snapshot file. Expect FAIL.
  - `test_swap_keeps_indent_and_comment`
  - `test_inherit_chassis_gets_explicit_block`: the new block equals the archetype's with only the swaps.
  - `test_archetype_legacy_amphibious_untouched`
  - `test_other_slots_unchanged`
  - `test_turret_lists_differ_only_by_swaps`: for every top-level block of `tank_chassis.txt`, `turret_allowed` after equals before with originals mapped to clones.
  - `test_snapshot_file_only_additions_swaps_and_five_inherit_lines`
- [ ] **Step 2: Implement** both functions. Edit from the end of the file to the start.
- [ ] **Step 3: Run** `test_chassis.py`. Expect PASS. Role copies are checked in Task 10 through the rebuilt dataset.

---

## Task 7 — Technology transform

**Files:** Create `tools/tank_conversion/tc_techs.py`, `tests/test_techs.py`. Modify `tc_paths.py` (`LIGHT_SITE_FILES`, `ALLOWED_PATHS`).

**Interfaces:**
- `transform_unlocks(text: str, plan: ClonePlan) -> str`: in every `enable_equipment_modules = { ... }` block, after each token naming a housing part with clones, add every clone key of that part in `clones_of` order.
  - A token alone on its line gets one new line per clone, with the same indent and EOL.
  - A token inside an inline block gets ` <clone>` tokens after it.
  - It raises `PreconditionError` if a clone key is already present.
- `patch_designs(rel_path: str, text: str, plan: ClonePlan) -> str`: acts only on `common/technologies/NSB_USA_armor.txt`, in the `create_equipment_variant` block named `"M3 Lee"`. Other paths return unchanged.
  - Change `turret_type_slot = tank_medium_casemate_turret_early` to the name of `plan.variant("tank_medium_casemate_turret_early", "medium_tank_chassis_1940")`.
  - Delete `special_type_slot_1 = secondary_turret_small_cannon` and `special_type_slot_2 = secondary_turret_hmg`.
  - Raise if a piece is missing.
- `patch_light_sites(rel_path: str, text: str, plan: ClonePlan) -> str` (added 2026-12-02, Task 7 review; spec 12.6.1): acts only on `tc_paths.LIGHT_SITE_FILES`. Other paths return unchanged.
  - `LIGHT_SITE_FILES` = `history/countries/ITA - Italy.txt`, `history/countries/POL - Poland.txt`, `history/countries/SOV - Soviet union.txt`, `common/national_focus/spain.txt`. Add them to `tc_paths.ALLOWED_PATHS`.
  - In each file, find every whole-word `turret_type_slot = tank_light_casemate_turret` line inside a `create_equipment_variant` block. Expect exactly one per file (measured: ITA line 397, POL 290, SOV 272, spain 13836).
  - That block's `type =` must match `light_tank_(\w+_)?chassis_1934`. All four read `light_tank_rocket_chassis_1934` (measured).
  - Change only the value word to `plan.variant("tank_light_casemate_turret", "light_tank_chassis_1934").name`, which is `tank_light_casemate_turret_p40`.
  - Raise `PreconditionError` on 0 or 2+ sites, a wrong `type`, or the clone name already in the file.

Left untouched on purpose: the five invalid designs (CAN, POL, UK, ITA, ROM) and `common/ai_equipment/USA_tank.txt`.

Spec 6.1.5a record: `ENG_organization.txt` and `zzz_oak_vickers_effects.txt` name only `oak_vickers_archer_mount_tech`, not the module (measured 2026-12-01). No edit. Task 10 re-checks it.

- [ ] **Step 1: Write the failing tests.** Expect FAIL.
  - `test_unlock_appends_clones_same_indent`: 12-space and tab neighbours.
  - `test_unlock_inline_block`
  - `test_unlock_trailing_space_line`
  - `test_part_without_clones_unchanged`: the special medium parts.
  - `test_unlock_twice_raises`
  - `test_m3_lee_patched`: renamed casemate, both secondary lines gone, `radio_slot` and upgrades intact.
  - `test_other_design_sites_untouched`
  - `test_snapshot_unlock_counts`: the 16 files hold 101 housing-part tokens of 425 in `enable_equipment_modules` blocks. After, 547 clone tokens are added and 648 housing tokens stand (measured by the Task 4 review on the D19 clone plan; the older 519 and 620 predate D19).
  - `test_light_1934_sites_renamed`: on the snapshot, each of the four files differs only by the one value word; CRLF, BOM state and final line end kept.
  - `test_light_site_missing_twice_or_wrong_type_raises`, and a second run raises.
  - `test_light_sites_need_light_paths`: any other path returns its text unchanged.
- [ ] **Step 2: Implement** the functions.
- [ ] **Step 2b: Check the designs** (measured, not a unit test). In scratch, rebuild the dataset from a copy of the snapshot with the Task 5, 6 and 7 transforms applied, including `patch_light_sites`. Expect the same invalid-design keys as `baseline.json` (35). Report any difference.
- [ ] **Step 3: Run** `test_techs.py`. Expect PASS.

---

## Task 8 — Icons and names transform

**Files:** Create `tools/tank_conversion/tc_assets.py`, `tests/test_assets.py`.

**Interfaces:**
- `transform_gfx(text: str, plan: ClonePlan, which: str) -> str`. `which` is `"main"` (`tank_modules_icons.gfx`, the 16 housing parts) or `"vickers"` (`zzz_oak_vickers_modules.gfx`, the archer mount). For each clone, copy the original part sprite block (`GFX_EMI_<part>`) and the category sprite block (`GFX_EMI_<category>`) right after the original, in `clones_of` order. Replace the sprite name and keep the texture.
- `transform_loc(text: str, plan: ClonePlan) -> str`. For each clone:
  - after the original line, add ` <clone>:0 "<same text>"`;
  - after the original `_desc` line, add ` <clone>_desc:0 "<same text>"` when it exists;
  - after the category title line, add ` EQ_MOD_CAT_<clone category>_TITLE:0 "<same text>"`.
  - Keep the BOM, CRLF and every byte (descriptions hold `§` codes).
  - The two light `_late` parts have no `_desc` key. Their clones get none.
- Both raise `PreconditionError` when a clone sprite or key already exists.

- [ ] **Step 1: Write the failing tests** on the snapshot files, transformed in memory. Expect FAIL.
  - `test_gfx_clone_blocks_copy_texture`
  - `test_gfx_vickers_file_gets_archer_clone`
  - `test_loc_clone_keys_and_bom`
  - `test_loc_light_late_has_no_desc_clone`
  - `test_loc_section_signs_survive`
  - `test_every_clone_has_two_sprites_and_title`
- [ ] **Step 2: Implement** both functions.
- [ ] **Step 3: Run** `test_assets.py`. Expect PASS.

---

## Task 8A — Gun copy model

**Files:** Create `tools/tank_conversion/tc_guns.py`, `tests/test_guns.py`.

**Interfaces:** Consumes the `tc_dataset.load` output and `tc_model` (`tenths`, `discount10`, `fmt10`, `build_plan`, `ClonePlan`). Produces:

| Name | Meaning |
|---|---|
| `swappable_guns(ds) -> tuple[str, ...]` | Modules in `main_armament_slot`, not starting `lc_`, with a `can_convert_from` entry whose `module_category` equals their own category. Sorted. 25 expected (measured). |
| `plain_guns(ds) -> tuple[str, ...]` | The swappable guns that some plain turreted design can mount and that `uncovered_guns` does not hold. 16 expected (ruling of 2026-12-03). The other 8 swappable guns are variant-only. |
| `uncovered_guns(ds) -> tuple[str, ...]` | The swappable guns that some plain turreted design can mount but that the tool cannot unlock as copies: a gun with no technology unlock, with any `unlocked_by_special_project` entry, or with an unlocking technology defined outside `tc_paths.TECH_FILES`. Sorted. Expected `("heavy_smoothbore_cannon",)`. These guns get no copy and no bar, and keep today's behaviour. |
| `non_plain_types(ds) -> tuple[str, ...]` | Every chassis `type` value other than `armor`, sorted. Expected `amphibious anti_air anti_tank artillery flame rocket`. |
| `GunCopy` (frozen dataclass) | Fields `gun`, `price10`, `name`, `category`, `k10`, `d10`, `shared: bool`, `chassis: tuple[str, ...]`, `turrets: tuple[str, ...]`. `k10` is the original's same-family swap price in tenths. `d10` is `discount10(price10)`. The entry price is `k10 - d10` in tenths. `turrets` is empty for exact copies. |
| `Rename` (frozen dataclass) | Fields `path`, `design_name`, `chassis`, `turret`, `old`, `new`. |
| `GunPlan` (frozen dataclass) | Fields `copies`, `offers: dict[tuple[str, str], tuple[str, ...]]` (chassis and turret module to the copy names offered), `renames: tuple[Rename, ...]`, `design_paths: frozenset[str]`, `duplicates: tuple[tuple[str, str], ...]`, `kept: tuple[tuple[str, str, str, str, str], ...]` (path, design name, chassis, turret, gun of each plain design that keeps its original because the gun is already illegal there; sorted). Methods `copies_of(gun)` and `copy_for(gun, chassis, turret)`. `offers` has keys for in-scope base chassis only; `copy_for` raises `KeyError` for any other chassis, role copies included. When a chassis and turret offer both an exact and a shared copy, `copy_for` returns the exact copy. |
| `build_gun_plan(ds: dict, housing: ClonePlan) -> GunPlan` | Builds the plan. |

Rules:
- A chassis is in scope when it is tech-unlocked, not `is_archetype`, not a role copy, not `land_cruiser_chassis*`, and its plain role has type `armor`. `amphibious_tank_chassis_1` is in scope.
- **Exact copy.** The gun's family is in the chassis' own `main_armament_slot` list. One copy per gun and chassis price, `shared = False`. `chassis` holds base chassis names, never role copies.
- **Shared copy.** The family reaches the chassis only through a turret's `main_armament_slot` grant. One copy per gun, turret and family, priced at the cheapest price among the in-scope chassis that mount that turret and get the family only through it. `turrets` lists those turret modules.
- A chassis that gets both an exact and a shared copy of one family keeps both. It appears in `duplicates`.
- `name = f"{gun}_p{price10}"`. `category = f"{family}_p{price10}"` where `family` is the original's category.
- Housing parts never take a gun copy. Role copies offer no copy (D15b, spec 13.2.4); Task 8B edits base chassis blocks only, and role copies read them.
- Ruling of 2026-12-03 (Task 8A review, Critical, 3 of 3 skeptics held): `heavy_smoothbore_cannon` is unlocked only by the special project `sp_land_smoothbore` (`common/special_projects/projects/land_projects.txt:279`), a file the tool may not change. Copies of it could never be unlocked, while the bar would take it away from plain tanks. So it goes into `uncovered_guns`: no copy, no bar, no rename. Expected counts then: 16 plain guns, 319 exact and 15 shared copies (measured by the review); renames and `kept` unchanged.
- **Renames.** Each design record of the dataset on a plain chassis, whose `main_armament_slot` names an original swappable gun, gets one `Rename` to `copy_for(gun, chassis, turret)`. Designs on any variant role keep the original. `design_paths` is the set of their files. A design with no copy to take raises `PreconditionError` that names it, unless its original gun is already illegal on that chassis and turret in the plain role today (turret not allowed by the chassis, gun category not allowed in the main slot, or barred on the plain role). Such a design keeps its original and goes into `kept`.
- Ruling of 2026-12-03 (Task 8A questions, measured by the implementer on the pristine dataset): the exactness rule of spec 13.2.3 gives 332 exact and 18 shared copies. The old estimate of 378 counted turret-only prices as exact. The 11.5 chassis (medium 1940 to 1940_d) have no medium family in their own list, so `tank_high_velocity_cannon_3` has no `_p115` copy. A fifth shared group follows from the rule: heavy guns through `tank_heavy_advanced_three_man_tank_turret` on heavy 1940, 1940_b and 1940_c at 244 (4 copies; no chassis pays extra). Four plain designs already illegal on their gun or turret keep the original: USA AI `basic_medium_tank_improved` (`common/ai_equipment/USA_tank.txt`), M11/39 (`NSB_ITA_armor.txt`), M24 Chaffee (`NSB_POL_armor.txt`) and Maresal (`NSB_ROM_armor.txt`).

- [ ] **Step 1: Write the failing tests** against `helpers.pristine_ds()`. Expect FAIL.
  - `test_swappable_guns_are_25_and_plain_guns_16`
  - `test_special_project_gun_left_out`: `uncovered_guns` is `("heavy_smoothbore_cannon",)`; no copy, offer or rename names it. A fixture gun unlocked by a technology outside `TECH_FILES` is also left out.
  - `test_non_plain_types`
  - `test_exact_copy_count`: 319 exact copies and 15 shared copies (measured by the Task 8A review; ruling of 2026-12-03).
  - `test_shared_copies_match_spec_table`: medium guns on `medium_tank_chassis_1938` and `_1940` share price 91. Heavy guns on the heavy 1934 to 1940 chassis share 190. Heavy guns on `medium_tank_chassis_1941` and `_1942` share 127. Very heavy guns on heavy 1934 to 1942 and `super_heavy_tank_chassis_1934` share 190. Heavy guns on heavy 1940, 1940_b and 1940_c share 244 through `tank_heavy_advanced_three_man_tank_turret`.
  - `test_copy_price_arithmetic`: `tank_high_velocity_cannon_3` has K 6.0. Its exact copy at 127 has d 215 and entry -15.5. Its shared medium copy at 91 has entry -9.4. No `tank_high_velocity_cannon_3_p115` exists.
  - `test_names_and_categories`: `tank_high_velocity_cannon_3_p127` has category `tank_medium_main_armament_p127`.
  - `test_exact_copy_preferred`: on each of the 7 designs whose chassis and turret offer both (USA AI `advanced_heavy_tank_default`, ARL 44, FCM F1, Panzer VII Loewe, E-100, KV-5, M29 Heavy), the rename takes the exact copy.
  - `test_illegal_designs_keep_original`: `kept` holds exactly the four designs named in the ruling above, and none of them has a `Rename`.
  - `test_plain_chassis_always_offered_a_gun`: for every in-scope chassis and turret option, `offers` names at least one copy.
  - `test_variant_roles_offer_no_copy`: no variant role is offered a copy (the bars of spec 13.2.4 modelled in the plan).
  - `test_renames_cover_plain_designs_only`
  - `test_rename_without_copy_raises`: a fixture design whose gun is legal on its chassis and turret, but which no copy reaches, raises `PreconditionError` naming it.
  - `test_renames_count`: 229 renames in 48 `design_paths`; `amphibious_tank_chassis_1` gets 5 exact copies at 94 and the Soviet T-37A is renamed to `tank_heavy_machine_gun_p94` (measured, ruling of 2026-12-03).
- [ ] **Step 2: Implement** `tc_guns.py`.
- [ ] **Step 3: Run** `test_guns.py`. Expect PASS. Record in the report: exact copies, shared copies, chassis in `duplicates`, renames, `design_paths`, `kept`. Stop and report if a count differs from the measured values in the tests above.

---

## Task 8B — Gun modules, chassis lists and turret grants

**Files:** Create `tools/tank_conversion/tc_gunmods.py`, `tests/test_gunmods.py`.

**Interfaces:** Consumes `tc_text`, `tc_guns` (`GunPlan`, `GunCopy`) and `tc_model.fmt10`.
- `transform_gun_modules(main: str, gplan: GunPlan, non_plain: tuple[str, ...]) -> str`: the new text of `00_tank_modules.txt`.
- `transform_gun_chassis(text: str, gplan: GunPlan) -> str`: the new text of `tank_chassis.txt`. It runs after `transform_chassis` (Task 6).

Rules for the module file, in this order:
1. **Copy blocks.** Cut each copy from the untouched original gun block. Replace the module key and the `category =` value. Rewrite the entry `can_convert_from = { module_category = <family> convert_cost_ic = K }` to `module_category = <copy category>` with `convert_cost_ic = <fmt10(k10 - d10)>`. Insert `forbid_equipment_type = { <non_plain> }` after the `sfx =` line. Insert all copies of a gun right after the original, in ascending price. Raise `PreconditionError` when a gun has any other entry, a copy name already exists, or the block already has a `forbid_equipment_type`.
   - **Parent line** (ruling of 2026-12-03, Task 8B review; spec 13.2.2). When the original holds `parent = P`, the copy's line becomes `parent = <P's copy>`: the copy of P with the same `price10` and the same copy category. Raise `PreconditionError` when no such copy exists. Measured by the review: 52 copies carry a parent (36 of `tank_small_cannon_2`, 16 of `tank_heavy_cannon_2`), and every one has its twin. Copies of guns with no parent line get none.
2. **Original bar.** For each gun in `plain_guns`, insert `\t\tforbid_equipment_type_exact_match = armor` after its `sfx =` line. Raise if the block already has the key.
3. **Turret grants.** For each turret module named in a shared copy's `turrets`, add the copy's category to its `main_armament_slot` `allowed_module_categories`, after the family's line. Keep the indent and any trailing comment.
4. One line per (target block, category), never one per copy (Task 8A review: a per-copy loop adds 18 grant lines instead of 5). Chassis lists take exact-copy categories only; turret grants take shared-copy categories only. A shared copy's `chassis` field is the set that sets its price; never add its category to those chassis lists. Measured by the review: 177 chassis-and-category pairs on 74 chassis, 5 turret-and-category pairs on 4 turrets (counts before the smoothbore ruling; recount and report).

Rules for the chassis file:
1. For each in-scope chassis block with its own `module_slots` and an exact copy, add the copy's category after the family's line in `main_armament_slot`. Keep the indent and any trailing `# ...` comment.
2. For an in-scope chassis that still says `module_slots = inherit` after Task 6, replace that line with an explicit block copied from its archetype, as Task 6 rule 2 does. Then add the copy lines.
   - Read inherit or explicit from the text that Task 6 returned, never from the dataset flag. The before dataset still marks Task 6's five chassis as inheriting.
   - Factor the copy step out of `tc_chassis._inherit_edit` into one public helper that both tasks call. Its kept set is a parameter. Task 6's tests must still pass.
   - The helper follows `parent =` links. It raises `PreconditionError` unless every chassis on the chain down to the archetype says `inherit`. Reason: the game resolves `inherit` through `parent` first (vanilla `_documentation.md` lines 73-78, worked out). Add one test with a parent that has its own slots.
   - Expected: `medium_tank_chassis_1934`, `heavy_tank_chassis_1934` and `amphibious_tank_chassis_1`, when each has an exact copy (measured by the Task 6 review: they are the three in-scope chassis still inheriting).
3. Leave the archetype blocks, the 15 legacy chassis and `land_cruiser_chassis*` byte-identical. `amphibious_tank_chassis_1` is not in this list (ruling under D13 in Global Constraints).

- [ ] **Step 1: Write the failing tests** with CRLF fixtures, then the snapshot. Expect FAIL.
  - `test_copy_is_copy_with_replacements`
  - `test_copy_parent_points_at_same_price_parent_copy`: on the snapshot, every copy of `tank_small_cannon_2` and `tank_heavy_cannon_2` names `parent = <parent gun>_p<same price10>`, 36 and 16 copies; no other copy has a parent line; a fixture whose parent gun has no copy at that price raises `PreconditionError`.
  - `test_copy_entry_is_k_minus_d`: `tank_high_velocity_cannon_3_p127` has `convert_cost_ic = -15.5`. The shared medium copy at 91 has `-9.4` (ruling of 2026-12-03: no `_p115` copy exists).
  - `test_uncovered_gun_untouched`: the `heavy_smoothbore_cannon` block gets no bar and no copy.
  - `test_copy_carries_non_plain_forbid_block`
  - `test_original_gets_exact_match_bar`
  - `test_bar_present_raises`
  - `test_turret_grant_gets_shared_category`
  - `test_chassis_gets_exact_copy_category_with_indent_and_comment`
  - `test_inherit_in_scope_chassis_gets_explicit_block`
  - `test_archetype_legacy_land_cruiser_untouched`
  - `test_only_additions_on_snapshot_files`
- [ ] **Step 2: Implement** both functions. Edit from the end of the file to the start.
- [ ] **Step 3: Run** `test_gunmods.py`. Expect PASS.

---

## Task 8C — Gun unlocks and design renames

**Files:** Create `tools/tank_conversion/tc_designs.py`, `tests/test_designs.py`.

**Interfaces:**
- `transform_gun_unlocks(text: str, gplan: GunPlan) -> str`: in every `enable_equipment_modules` block, after each token naming a gun in `plain_guns`, add every copy key of that gun (exact and shared) in ascending price. A token alone on its line gets one new line per copy with the same indent and EOL. A token inside an inline block gets ` <copy>` tokens. It raises `PreconditionError` if a copy key is already present.
- `rename_designs(rel_path: str, text: str, gplan: GunPlan) -> str`: apply every `Rename` whose `path == rel_path`. Inside the named design block change `main_armament_slot = <old>` to `<new>`. Raise `PreconditionError` when the block or the old name is missing, or the name appears twice in the block.
- Rulings of 2026-12-03 (Task 8A review, both Important, 3 of 3 skeptics held):
  - **Find blocks by the full key.** Match a design block on (name, chassis `type`, `turret_type_slot`, `main_armament_slot = old`), never on the name alone. Identical renames pair with identical blocks by count; raise when the number of matching blocks differs from the number of renames with that key. Measured: 7 renames share a (path, name) with another block — E-50 (NSB_GER) twice, Cruiser Mk.V Covenanter (NSB_UK) twice, Matilda II (NSB_UK) two records on `heavy_tank_chassis_1939` that differ in turret and gun, and Carro Veloce L3 (`history/countries/ITA - Italy.txt`), whose first block (line 392) is a role design that must keep its gun; the plain block at line 410 is the one to rename. The full key matches exactly as many blocks as renames (0 mismatches).
  - **AI designs** (`common/ai_equipment`): the design name splits into group and design key. Change the `main_armament_slot = <old>` line inside `target_variant`. In the design's `allowed_modules`, replace each original gun in `plain_guns` with `copy_for(gun, chassis, turret)` when that copy is offered; leave it and list it in the report when no copy is offered. The "appears twice" raise counts only `main_armament_slot` assignments. Measured: all 20 AI renames also name the old gun in `allowed_modules`; 23 gun-only lines in `allowed_modules` name original plain guns (ENG 6, GER 5, SOV 7, USA 5).
- Order inside one technology file: `transform_unlocks`, `transform_gun_unlocks`, `patch_designs`, `rename_designs`.

- [ ] **Step 1: Write the failing tests.** Expect FAIL.
  - `test_unlock_adds_all_copies_same_indent`
  - `test_unlock_inline_block`
  - `test_unlock_twice_raises`
  - `test_variant_only_gun_unchanged`
  - `test_rename_plain_design`
  - `test_variant_design_keeps_original`
  - `test_rename_missing_block_raises`
  - `test_no_plain_design_names_original_gun`: apply every rename to the snapshot, rebuild the dataset, and find no plain design that names an original gun in `plain_guns`.
  - `test_rename_by_full_key`: Carro Veloce L3's role block keeps `tank_heavy_machine_gun`; its plain block takes `tank_heavy_machine_gun_p40`; both Matilda II blocks get their own copy; E-50 and Covenanter rename both identical blocks.
  - `test_ai_design_allowed_modules`: an AI rename changes `target_variant` and the matching `allowed_modules` entry; no raise.
  - `test_snapshot_unlock_counts`: print the counts of unlock tokens added and renames done. Measured by the Task 8A review: 63 plain-gun tokens in the tech files and 994 copy keys to add (before the smoothbore ruling, which removes no tech token), and 229 renames.
- [ ] **Step 2: Implement** both functions.
- [ ] **Step 3: Run** `test_designs.py`. Expect PASS.

---

## Task 8D — Gun icons and names

**Files:** Modify `tools/tank_conversion/tc_assets.py`, `tests/test_assets.py`.

**Interfaces:**
- `transform_gun_gfx(text: str, gplan: GunPlan) -> str`: for each copy, copy the original gun's sprite block (`GFX_EMI_<gun>`) right after it, with the copy's name. For each copy category, copy the family category's sprite block when the file has one. Keep the texture.
- `transform_gun_loc(text: str, gplan: GunPlan, family_titles: Mapping[str, str]) -> str`: for each copy, add ` <copy>:0 "<same text>"` after the original line, ` <copy>_desc:0 "<same text>"` after the original `_desc` line when it exists, and ` EQ_MOD_CAT_<category>_TITLE:0 "<same text>"` once per copy category. Keep the BOM, CRLF and every byte.
  - Ruling of 2026-12-03 (Task 8 review): the very heavy family's title line (`EQ_MOD_CAT_tank_very_heavy_main_armament_TITLE`, "Very Heavy Armament") is not in the loc file. It stands only in `localisation/english/equipment_l_english.yml:7575`, which the tool may not change. `family_titles` maps a family category to its title text for families whose title line is missing from the loc file. The caller (Task 9) reads it, read-only, from that file. For such a family, the copy category's title line goes right after the first copy's name line in the loc file. A family missing from both the loc file and `family_titles` raises `PreconditionError`.
  - Add `TITLE_SOURCE_FILE = "localisation/english/equipment_l_english.yml"` to `tc_paths` (read-only; not in `ALLOWED_PATHS`). Before dispatch, the controller copies that file into the snapshot and adds its hash to `snapshot.json`, so the tests read it from the snapshot. Done 2026-12-03: sha256 f5f53064…0952, 827,028 bytes, equal to HEAD's blob; old manifest kept as `snapshot.json.pre-task8D`; a dataset rebuilt from the updated snapshot is byte-identical to the cached `pristine.json`.
  - Ruling of 2026-12-03: `tc_dataset.snapshot` also copies and hashes `TITLE_SOURCE_FILE`, so a later re-snapshot keeps it. Files line extended to `tc_dataset.py` and `tests/test_dataset.py` (expected file set) for this only.
  - Copy categories are shared by several copies. Queue lines per anchor by appending, never by overwriting a queued entry (Task 8 minor: `tc_assets.py:169`).
  - The already-present guard looks for this plan's copy names only. The housing clones (also `_p<digits>`) already stand in all three files when 8D runs.
- Both raise `PreconditionError` when a sprite or key already exists.

- [ ] **Step 1: Write the failing tests** on the snapshot files. Expect FAIL.
  - `test_gun_gfx_copy_blocks_copy_texture`
  - `test_gun_loc_keys_and_bom`
  - `test_gun_loc_without_desc_gets_none`: the copies of `tank_heavy_close_support_gun`, `tank_medium_close_support_gun` and `tank_medium_close_support_gun_for_lights` get no `_desc` line (measured by the Task 8 review). `heavy_smoothbore_cannon` has no `_desc` either, but it gets no copies at all (spec 13.2.12), so the test asserts no `heavy_smoothbore_cannon_p` key is added.
  - `test_every_gun_copy_has_sprite_and_title`
  - `test_very_heavy_title_from_family_titles`: the very heavy copy category gets ` EQ_MOD_CAT_tank_very_heavy_main_armament_p190_TITLE:0 "Very Heavy Armament"` after the first copy's name line; without that `family_titles` entry the call raises `PreconditionError`.
- [ ] **Step 2: Implement** both functions.
- [ ] **Step 3: Run** `test_assets.py`. Expect PASS.

---

## Task 8E — Howitzer copies (only after Adam's live check of the gun layer and his yes)

**Files:** Decided when the task starts.

The four howitzers never sit on a turreted turret. Their exact copies come through the housing clones' own gun grants, so no bar is needed (spec 13.2.9). The builder writes the steps after reading the gun layer's results, and Adam approves them first (D18). Do not start this task before then.

---

## Task 9 — Guarded apply and revert

**Files:** Create `tools/tank_conversion/tc_apply.py`, `tests/test_apply.py`.

**Interfaces:**
- `Changes` (frozen dataclass): `texts: dict[str, str]`, `before: dict[str, str]`, `stats: dict[str, dict[str, int]]`, `design_paths: frozenset[str]`.
  - Keys are relative paths with forward slashes.
  - `before` holds the SHA-256 of the bytes `build_changes` read.
  - `stats` holds per file `clones_added`, `discount_lines`, `swapped_lines`, `inherit_replaced`, `lines_deleted`, `gun_copies_added`, `gun_unlock_tokens`, `gun_renames`, `gun_bars`.
  - The transforms return text only, so `build_changes` counts between transforms. `swapped_lines` counts chassis-file lines changed in place. `inherit_replaced` counts `module_slots = inherit` lines removed, per transform.
  - `clones_added` counts whole-word clone names in the output of `transform_unlocks`, taken before `patch_designs` (547; counting lines gives 546, because the Vickers clone is inline). `lines_deleted` counts across `patch_designs` (2). A new key `design_renames` counts the M3 Lee casemate (1) and the light sites (4).
  - `design_paths` holds the files that the gun rename plan names (spec 13.7). It is empty without guns.
- `build_changes(root: Path, ds: dict, guns: bool = True) -> Changes`: reads the files, builds the plans from `ds` and runs the transforms of Tasks 5 to 8 and, when `guns` is true, 8A to 8D. Each tech file goes through `transform_unlocks`, `transform_gun_unlocks`, `patch_designs`, then `rename_designs`. Each file in `LIGHT_SITE_FILES` goes through `patch_light_sites`. A file in both `LIGHT_SITE_FILES` and the rename plan (all four are, measured by the Task 8A review: 12 renames) goes through `patch_light_sites`, then `rename_designs`, on the same text, and its stats are summed. Catch `PreconditionError` and `ValueError` from any transform and raise again with the file's path in front. Rulings of 2026-12-03 (Task 8C review): before returning, raise `PreconditionError` for any design path whose `gun_renames` differs from the number of `Rename`s with that path (a path spelled another way would otherwise skip its renames silently). Add a stats key `ai_allowed_leftovers`: per AI file, the `allowed_modules` words that still name a `plain_guns` original after `rename_designs` (snapshot: 1, `USA_tank.txt` line 46, a kept design); Task 11's report lists them. The module file goes through `transform_modules`, then `transform_gun_modules`. The chassis file goes through `transform_chassis`, then `transform_gun_chassis`. It writes nothing.
  - Asset files (rulings of 2026-12-03, Task 8D review, 6 of 6 skeptics held): `GFX_FILES["main"]` goes through `transform_gfx(text, plan, "main")`, then `transform_gun_gfx(text, gplan)`. `GFX_FILES["vickers"]` goes through `transform_gfx(text, plan, "vickers")` only; `transform_gun_gfx` raises on it. `LOC_FILE` goes through `transform_loc`, then `transform_gun_loc(text, gplan, family_titles)`.
  - `family_titles = tc_assets.read_titles(read_text(root / TITLE_SOURCE_FILE), missing)`, where `missing` is worked out, never hard-coded: the families of the plan's copies (each copy's original category) whose `EQ_MOD_CAT_<family>_TITLE` line is not in the Task 8 loc text. On the snapshot that is `["tank_very_heavy_main_armament"]`. Read nothing from `TITLE_SOURCE_FILE` without guns.
  - `TITLE_SOURCE_FILE` is read only. It never goes into `Changes.texts`. With guns its hash goes into `Changes.before`, so the apply pre-flight also catches a change to it after `plan`. The `ALLOWED_PATHS` check in `apply` step 1 runs over the keys of `Changes.texts` only.
  - New stats keys: `gun_sprites_added` (snapshot: 418, 334 copies + 84 categories) and `gun_loc_lines_added` (712: 334 names, 294 descriptions, 84 titles).
  - Every temp tree in the Task 9 and Task 10 tests that runs with guns also copies `TITLE_SOURCE_FILE`.
- `apply(root: Path, backup_dir: Path, changes: Changes) -> None`, in this order:
  1. `assert_mfu_root(root)`. Raise `ApplyError` on any path outside `ALLOWED_PATHS` plus `changes.design_paths`. A design path must lie under `history/countries`, `common/ai_equipment`, `common/national_focus`, `common/special_projects`, `common/decisions` or `common/technologies`, or `apply` raises.
  2. Pre-flight: every current file hash must equal `changes.before[path]`. Otherwise raise before writing anything.
  3. Write originals to `backup_dir/original/<path>` and `manifest.json` with `state = "applying"` and per path `before` and `after` hashes.
  4. Replace files in sorted path order, each through a temp file and `tc_apply._replace(src, dst)`. Right before each replace, hash the destination again; a hash other than `before` is a failure. Verify the written hash with `tc_apply._sha256(path)`.
  5. On a failure, restore only files whose current hash equals this run's `after`. Never touch a file whose hash is neither `before` nor `after`; name it in `ApplyError`. Set `state = "reverted"` only when every file this run replaced is back at `before`; otherwise keep `state = "applying"` and say in `ApplyError` how to fix the named file from `backup_dir/original/<path>` (ruling 2026-12-03, Task 9 fix round 1).
  6. On success set `state = "applied"`. Refuse to start when `state` is `applying` or `applied`.
- `revert(root: Path, backup_dir: Path) -> None`: pre-flight each manifest path. A hash equal to `after` means restore. A hash equal to `before` means skip. Anything else raises `RevertError` naming the files and changes nothing. Right before each restore, hash the file again; a hash other than `after` stops revert with `RevertError` naming the file, and the state is not set to `reverted`. Then set `state = "reverted"`.
- CLI `python -B tc_apply.py plan|apply|revert|status [--root PATH] [--backup DIR] [--no-guns]`, defaults `MOD_ROOT` and `APPLY_DIR`. `--no-guns` calls `build_changes` with `guns=False`:
  - `plan` builds a fresh dataset into `DATASET_DIR/before.json`, runs `build_changes` and prints `stats` per file. It writes no mod file.
  - `apply` does the same, stores the dataset as `backup_dir/dataset_before.json`, then calls `apply` in the same process.
  - `status` prints per file: untouched, applied, or changed since apply.

- [ ] **Step 1: Write the failing tests** on a temp tree (`helpers.tmp_root`, patching `tc_apply._replace` and `tc_apply._sha256`). Expect FAIL.
  - `test_build_changes_paths`: exactly the 2 module files, the chassis file, the tech files that hold housing tokens, 2 gfx files, the loc file and the 4 `LIGHT_SITE_FILES`. With guns, also the files of the rename plan and every tech file that names a plain gun.
  - `test_no_guns_flag_skips_gun_layer`: `guns=False` writes no gun copy, no bar and no rename.
  - `test_apply_allows_design_paths_only_from_plan`: a design path outside the five folders raises.
  - `test_apply_writes_only_changed_files`
  - `test_apply_refuses_disallowed_path`
  - `test_apply_refuses_changed_file`: a file edited after `build_changes`.
  - `test_apply_refuses_other_root_name`
  - `test_rollback_spares_foreign_edit`: a failing replace on the third path while someone else changed another path. Only this run's files are restored, the foreign edit stays, and the error names it.
  - `test_second_apply_refuses`
  - `test_revert_restores_bytes`
  - `test_revert_skips_untouched_files`
  - `test_revert_refuses_changed_file`
  - `test_status_reports_changed_since_apply`
- [ ] **Step 2: Implement** the dataclass, the functions and the CLI.
- [ ] **Step 3: Run** `test_apply.py`. Expect PASS.

---

## Task 10 — Static checker and from-files calculator

**Files:** Create `tools/tank_conversion/tc_check.py`, `calc/from_files.py`, `tests/test_check.py`.

**Interfaces:**
- `calc/from_files.py --ds PATH --json`: sets `THREAT_TGT` to `anti_tank,artillery,rocket,anti_air,flame` before it imports `threat`, and asserts five target roles. It reads `E.base_mods()` straight from the dataset with no discount model. It prints JSON with four keys:
  - `shares`: 13 pairs `[label, percent]`. Each sample's turret is mapped to the chassis' own clone.
  - `worst`: per chassis the largest margin over every source and target role, at upgrade caps 20 and 0, with no bonus. Rows are `[margin, chassis, target_role]`.
  - `new_build_ic`: label to IC for the 13 variants.
  - `classes`: the worst margin per class `GUNONLY`, `STACK` and `HOUSING`, taken with the `gunscan.py` search on the after dataset.
- `tc_check.run_checks(root: Path, backup_dir: Path, baseline: Path) -> list[Row]` with `Row(name: str, ok: bool, detail: str)`.
  - The oracle is `build_plan` on `backup_dir/dataset_before.json`, stored by `apply`. The `apply()` function itself does not write it; only the CLI does. So every Task 10 test that calls `build_changes` and `apply()` on a temp tree writes `dataset_before.json` from the dataset built BEFORE `apply()`. `build_plan` refuses an after dataset (Task 4 fix round 1).
  - The gun oracle is `build_gun_plan(dataset_before, build_plan(dataset_before))`. Take `plain_guns`, `uncovered_guns`, the copies and `kept` from it, never from the after dataset: on an after dataset `plain_guns` returns the copies (measured by the Task 8A review).
  - It builds the after dataset from the live root into `DATASET_DIR/after.json`, then calls `run_calc("from_files", after)`.
  - CLI: prints a table and exits 1 on any failed row. Defaults are `MOD_ROOT`, `APPLY_DIR` and `BACKUP_ROOT/baseline.json`.

Checks (spec 9.2):
1. In the after dataset, group housing modules by name with `_p<digits>` stripped. Every in-scope chassis offers exactly one variant per part it can mount. Each variant's `can_convert_from` entries equal its oracle `sources` with `-discount10(price10)`.
2. Every module named in a technology, design or AI file exists and is legal on its chassis. No new problem against `baseline.invalid_designs`.
3. Each clone has a category, two sprites, a name, a description when the original has one, and a title.
4. `worst` has no margin above 1e-9. Without the gun layer the worst equals -0.70 (within 0.01) on `light_tank_chassis_1934`. With it, the worst is recorded, and none of `classes` GUNONLY, STACK and HOUSING is positive with no company bonus.
5. The 13 shares round to 35, 37, 36, 40, 35, 39, 41, 40, 44, 39, 34, 36, 38. With the gun layer no share may move by more than 1 point. The check lists any that move.
6. `new_build_ic` equals the baseline.
7. Every manifest path is allowed. Each touched file is CRLF only. Each file still hashes to its manifest `after`. Other changed paths are listed, not failed.
8. The nine secondaries carry the ban (compared as a set) and the two parts carry the fee. `amphibious_drive` forbids `anti_air artillery anti_tank flame rocket`.
9. The unreachable chassis are printed, and no technology unlocks them.
10. `ENG_organization.txt` and `zzz_oak_vickers_effects.txt` hold no housing-part module name.
11. Role copies offer their base chassis' clone (read through the after dataset).
12. Gun layer, one each (spec 13.2.4). For every in-scope chassis, turret option and role in the after dataset: no original in `plain_guns` is offered on a plain role, and no copy is offered on a variant role. Every plain role is offered at least one gun. Amphibious is a variant role here. Guns outside the gun layer (not swappable, or in `uncovered_guns`) may stay on plain roles (Task 8B review: tank_auto_cannon, tank_auto_cannon_2, tank_super_heavy_cannon, light_smoothbore_cannon, medium_smoothbore_cannon, heavy_smoothbore_cannon).
13. Each copy's entry equals the original's K minus `discount10(price10)` of its price. A shared copy carries the cheapest price of the chassis that share it. No copy is offered on a chassis whose price is below the copy's price (printing guard, Task 8A review). Scope: the in-scope chassis, the keys of `GunPlan.offers`; print the out-of-scope rows as information only (Task 8B review: the four-man turret grant shows the p190 copies on five unreachable legacy chassis priced under 19.0). Resolve `module_slots = inherit` through `parent =` before the archetype, as the game does, so a child of a chassis made explicit is checked with its resolved slots.
14a. Each copy's `parent =` line names a copy at its own price in its own category, or is absent (spec 13.2.2 ruling of 2026-12-03).
14. No design in `history`, `common/ai_equipment`, a technology, a national focus or `common/decisions` names an original gun in `plain_guns` on a plain chassis. No new invalid design against `baseline.invalid_designs`. The designs in the oracle's `kept` are exempt, matched by the exact 5-tuple.
    - Check 2 exempts `kept` the same way: each kept design gains a "forbidden on exact type armor" problem from the bar.
15. Every technology that unlocks an original gun in `plain_guns` also unlocks all its copies.
16. The chassis that see both an exact and a shared copy of one family are printed as a list, not failed.
17. No gun, copy, sprite, title or loc key is missing (as check 3 for the housing clones). Ruling of 2026-12-03 (Task 8D review): also compare content. Each copy sprite's texture equals its gun's; each copy's name text, and `_desc` text when the original has one, equals the original's; each copy category's title text equals the family title from the tank loc file or, failing that, from `TITLE_SOURCE_FILE`.
18. D19 (spec 13.8): in the after dataset the light casemate and open-top variants on `light_tank_chassis_1934` and `light_tank_chassis_1936` (and their role copies) read `tungsten = -2`, with steel and tank production as the original. No other housing clone's resources differ from its original. The legacy hulls and `amphibious_tank_chassis_1` still offer the original part.
19. D20 (spec 13.9.5): every tank chassis that lists upgrades lists both NSB upgrades. A chassis with an empty upgrade list is exempt: 90 today, the 27 archetypes and the unreachable legacy hulls (measured, Task 2b). No design uses them. No tank module, chassis or other tank upgrade carries `add_average_stats` `build_cost_ic`. The two NSB upgrades read the Global Constraints values to five decimals.

- [ ] **Step 1: Write the failing tests.** Expect FAIL.
  - `test_from_files_matches_design_table`: end to end on `helpers.tmp_root`. Copy the snapshot, run `build_changes` and `apply` with a temp backup, run `tc_dataset.build`. Then `shares` round to the 13 numbers and `worst` has no positive margin. The copy takes `SOURCE_DIRS`, `ASSET_FILES` and `TITLE_SOURCE_FILE` (roughly 40 MB).
  - `test_from_files_searches_five_roles`
  - `test_checker_fails_on_missing_gun_copy_sprite` (Task 8D review)
  - `test_checker_passes_on_clean_copy`
  - `test_checker_fails_on_missing_clone_sprite`
  - `test_checker_fails_on_new_invalid_design`
  - `test_checker_fails_on_missing_discount_source`
  - `test_checker_fails_on_empty_gun_slot`
  - `test_checker_fails_when_plain_design_names_original_gun`
  - `test_checker_fails_when_variant_offers_copy`
  - `test_checker_fails_on_wrong_light_tungsten`: a copy with the original `tungsten = -3` on the 1934 or 1936 light hull, or a `-2` on a 5.0 light clone, fails check 18.
  - `test_checker_fails_on_broken_tick_offset`: a copy where one tank chassis lists only the engine upgrade fails check 19. So does a copy where one tank module gains `add_average_stats = { build_cost_ic = -0.1 }`.
  - `test_stack_class_not_positive`: on the applied copy the `STACK` class has no positive margin.
  - Each temp copy gets its baseline from `run_calc("baseline", <pristine dataset path>)`.
- [ ] **Step 2: Implement** `from_files.py` (the loop of `pkg.job` with `mods = E.base_mods()`) and `tc_check.py`.
- [ ] **Step 3: Run** `test_check.py`. Expect PASS. The end-to-end test may take a minute.
- [ ] **Step 4: Run the whole suite.** Expect every test PASS or a named skip. Report the counts in a table.

---

## Task 11 — Apply to MFU-Updated, check, hand over

**Files:** Modify through `tc_apply.py` the files in Global Constraints. Create `docs/superpowers/plans/2026-12-01-tank-conversion-ingame-checklist.md`.

- [ ] **Step 1: Preflight.** Task 2 passed and Adam said so. The Step 0 line is gone. Run `git -C <root> status --short` and write down every file that is not mine. Check twice, a minute apart, that nobody edits the 16 technology files or `tank_chassis.txt`. Read `dlc_load.json` (read only, never write it) and confirm that no other loaded mod unlocks `heavy_tank_chassis_0`, `_2`, `_3` or `modern_tank_chassis_1`: they are offered over-priced gun copies and are guarded only by staying unreachable (final review, model F4).
- [ ] **Step 2: Plan.** Run `python -B tools/tank_conversion/tc_apply.py plan`. Expect 113 swapped category lines and 5 replaced `inherit` lines (D19 adds `light_tank_chassis_1934`; measured by the Task 4 review). The five copied blocks hold 10 more swapped words (123 in all, measured in Task 6). With the gun layer, Task 8B replaces up to 3 more `inherit` lines (Task 8B rule 2). Expect 547 clone tokens, the M3 Lee's one rename and two deletions, and the four light-casemate renames (`design_renames` 5 in all). With the gun layer, add the counts that Task 8A recorded (exact copies, shared copies, renames) and the unlock tokens of Task 8C. Use `--no-guns` when Task 2 item (d) or (e) failed. A different count means stop and explain it.
- [ ] **Step 3: Apply.** Run `python -B tools/tank_conversion/tc_apply.py apply`. Expect the files listed with before and after hashes.
  - If apply or revert stops and names a file that "holds neither the before nor the after text", do not copy the original over it: that can lose another session's edit (measured, Task 9 fix round 1 re-review). Tell Adam before doing anything. Then (final-fix re-review, 2026-12-03, measured):
    - Copy the file aside. Copy `APPLY_DIR/original/<path>` over it byte for byte. Run revert.
    - Re-add the other session's change. Diff the aside copy against both `APPLY_DIR/applied/<path>` and `APPLY_DIR/original/<path>`, and re-add the smaller diff. The applied base fits an edit made after apply. The original base fits an edit made after revert had already restored that file.
    - If the message says this run's own written text "did not hash as expected", no other edit exists: skip the re-add.
    - If the file is missing, nothing can be copied aside: copy the original back, run revert, and ask Adam about the missing file.
  - A file marked "no action needed: this run never wrote it" needs nothing.
  - After any stop, run `python -B tools/tank_conversion/tc_apply.py status`. "refused:" normally means nothing was written, but two rare edge cases print it after a write (final-fix re-review, Minor).
- [ ] **Step 4: Check.** Run `python -B tools/tank_conversion/tc_check.py`. Expect exit 0 and every row ok. On a failure run `tc_apply.py revert`, fix the cause, and start again at Step 2.
  - First read the "dataset before" row. It fails when `APPLY_DIR/dataset_before.json` no longer matches the sha256 in the manifest. It also prints the compare of that file with `DATASET_DIR/pristine.json` as "dataset equality" (Task 10 review, ruling 2026-12-03; printed by the checker since the final fix wave). Equal means the dataset that checks 2, 5 and 6 use equals the baseline's, so those rows compare against a valid baseline. It does not mean the live tree matched the snapshot: a comment or a file the dataset ignores can differ (final review, measured). If they differ, name the input files that drifted (the drift report of `plan` and `apply`) and tell Adam before trusting those rows.
  - Row 7 lists "other changed path(s)" as information. A path there may only be touched (new timestamp, same bytes as git's copy), because the row reads git without refreshing its index (final-fix re-review, measured). Check its content before reporting it to Adam as another session's edit.
- [ ] **Step 5: Diff review.** For each manifest path, diff the file against `APPLY_DIR/original/<path>`. Do not diff against git: it holds the drive-fix hunk and other sessions' edits. Expect additions, the swapped lines, the replaced `inherit` lines (five, plus Task 8B's with guns), the M3 Lee changes and the four light-casemate renames. With the gun layer also expect (measured by the final review): 229 main-slot and `allowed_modules` swaps in the design files, 16 bar lines, 63 unlock tokens, 334 copy blocks, 418 sprite blocks and 712 loc lines. Nothing else. A copied block runs from `module_slots` to its closing brace, so the light archetype's trailing tab after that brace is not copied (Task 6 choice).
- [ ] **Step 6: Re-run the suite** with the Task 10 Step 4 command. Expect the same result as before the apply.
- [ ] **Step 6b: Independent verification.** Adam, 2026-12-02: "run a verification afterwards as this is lot of surgical changes". Three fresh readers that did not write the code each read the manifest diff (`APPLY_DIR/original/<path>` against each live file) and spec chapters 6, 12 and 13. Each prompt names `.env` and `.credentials.json` as off limits and bans `cd`. They write nothing in the mod.
  - **Byte reader.** Every touched file is CRLF only and keeps its BOM state. Each file differs from its original only by additions, the listed swaps, the explicit `inherit` blocks, the M3 Lee changes and the renames.
  - **Model reader.** Rebuilds the clone plan and the gun plan with its own code from the original files. It compares names, categories, prices, discount lines, bars and unlock lines with the applied files.
  - **Game-load reader.** Reads every changed module, category, unlock, design and loc key for a dangling name, a duplicate key, an unbalanced brace, a design that names a barred module, and a plain chassis with no gun. After Adam's restart it reads the new `error.log` lines.
  - **Unchecked-properties script** (final-fix re-review, 2026-12-03). The checker does not compare clone and copy bodies, unlock lists or design modules with their originals (measured; these gaps predate the fix wave). Run `python -B .superpowers/sdd/2026-12-01-tank-conversion-discount/task11-verify-unchecked.py <DATASET_DIR>/after.json <APPLY_DIR>/dataset_before.json`. With guns, expect "7 difference(s)": the `dismantle_cost_ic` 1.5 fee on `compact_design` and `tank_riveted_armor`, copy categories added to four turrets' `main_armament_slot` grants, and the M3 Lee design (measured on a clean applied snapshot copy). With `--no-guns`, expect only the two fees and the M3 Lee (worked out, not measured). Any other line: revert and tell Adam.
  - Each finding carries a file, a line and a label. Fix every MUST FIX, then rerun Steps 4 to 6.
- [ ] **Step 7: Checklist doc.** From spec 9.3 plus the button. The items are:
  - a new game is required;
  - the designer lists one casemate and one open-top per chassis;
  - a tank destroyer cannot take a secondary turret or the amphibious drive;
  - the convert popup and the line cost match the study numbers (Pz III H to StuG HV2: 11.0 IC against 31.4 new);
  - riveted armour and compact design show a removal fee when swapped out;
  - an own old design needs the obsolete mark to appear as a source;
  - a plain turreted design lists each gun once, as a copy, except on the 37 chassis-and-family pairs (22 chassis) that check 16 lists: there the exact and the shared copy of a heavy or very heavy gun both show, with the same name (Task 8D review; open for Adam). Open heavy 1941 with the four-man turret and note what the gun picker shows. A tank destroyer, artillery, rocket, anti-air, flame or amphibious design lists each gun once, as the original;
  - in the gun picker of a plain design, each copy shows its original's icon (not the "?" icon), name and description; each copy category shows its header and icon, including "Very Heavy Armament" on the four-man turret of heavy 1934-1942 and super heavy 1934; the close-support copies show no description, like their originals; `error.log` has no "Failed to find GFX_EMI_" line and no raw `_p` key;
  - on a plain design with a small cannon copy, "Upgrade All Modules" moves it to the small cannon II copy at the same price (spec 13.2.2 parent ruling);
  - hover the research `small_gun2`, `support_gun2` and `bul_1939_medium_tank_chassis` and note whether "Enables" lists the same gun name many times (up to 37 copies per tech; spec 13.2.13);
  - on the 1940 medium chassis, a medium cannon to HV cannon 3 swap in the improved three-man turret shows 12.0 IC against 35.5 new;
  - a copy-armed tank converted into a casemate with the original gun shows 12.0 IC against 32.4 new (the stack ban);
  - one refit where the part price multipliers rise (Mt above Ms): its shown price tells apart the two readings of the spec 4.1 surcharge (the calculator's `(1+Ms)(C+U)` reading against the plain one; final review, neither prints);
  - the designer adds 0.1 IC per engine level and 0.25 per armor level, as before (D20);
  - the level tooltips read "0.30, -0.40 (averaged)" for engine and "0.75, -1.00 (averaged)" for armor;
  - a refit that adds 10 engine and 10 armor levels costs 10.50 IC more than one at equal levels;
  - starting divisions and AI designs load with no missing-module error;
  - the button shows on tank lines; a fighter line and an infantry line show no icon; note what one ship line shows (spec 13.4.3);
  - `error.log` stays clean.
- [ ] **Step 8: Memory.** Update `tank-conversion-study-2026-11-29.md` with the build state and keep its index line. Claude does this.
- [ ] **Step 9: Report** to Adam with a files table, a test counts table and an owed table (MUST FIX and worth it). Add the checklist link and the stage list (no commit). Include these items:
  - the accepted light-tank risk from design-company bonuses (spec chapter 8);
  - the M3 Lee price change forced by D5;
  - the five invalid designs left alone; in `USA_tank.txt` the housing layer leaves line 47 alone, while the gun layer renames 4 designs and leaves the kept design's `tank_medium_cannon_2` at line 46;
  - branch `ai-rework`;
  - the button in effect only on tank lines (spec 13.4) and the open ship question;
  - the gun layer counts (exact and shared copies, renames, unlock tokens), the chassis that see two copies, and the amphibious originals-only call;
  - the verification findings of Step 6b;
  - howitzer copies still pending (Task 8E);
  - the tick offset (D20, F = 3), set by hand outside the apply tool, with its undo files in `tick_offset_test`.

---

## Task 12 — Dropped (D17)

**Files:** none. The planes Adam plays are old-style and cannot convert, and the game never reads `is_convertable` (spec 13.4). Do not run this task. It is kept as a record only.

---

## Appendix A. Definitions (alphabetical)

- **Baseline**: the study numbers and the invalid-design list taken from the clean tree, stored outside the repo.
- **Clone**: a copy of a housing part with its own category and discount, one per chassis price.
- **Gun copy**: a copy of a swappable gun with its own category and a negative swap price. Plain turreted designs are offered only the copy (D15, D15b).
- **Housing part**: a casemate or open-top part, or the Archer mount.
- **Kept share**: the part of the fee still paid after the discount, as a fraction of the chassis price. Here 0.50.
- **Legacy chassis**: one of 15 base chassis that no technology unlocks.
- **Printing**: building a cheap shell and converting it so that the total costs less than a new build.
- **Shared copy**: a gun copy that serves several chassis of different prices and takes the cheapest price (spec 13.2.3).
- **Snapshot**: a copy of the clean input files, kept outside the repo, that the tests read.
- **Step 0**: the live test of one negative convert price, run by Adam.
- **Tick offset**: the D20 edit to the two NSB upgrades. A level added in a refit costs three times its new-build price, and new-build prices stay (spec 13.9).

## Appendix B. Acronyms

- **BOM**: byte order mark, the marker at the start of some text files.
- **CLI**: command line interface.
- **CRLF**: carriage return and line feed, the Windows line ending.
- **GUI**: graphical user interface, the game's screen layout files.
- **IC**: industry cost.
- **SHA-256**: a hash that shows whether a file changed.
