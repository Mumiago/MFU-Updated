# Tank Hull and Gun Research Cost Plan

**Purpose.** This plan sets how the 183 tank hull research items and the 24 tank gun research items change, so that rushing tanks pays much less.
**Applies to.** It applies to the MFU-Updated mod only. On 2026-12-02 Adam said not to copy it to Hearts of Oak 2 - Updated.
**Relies on.** The year shift made on 2026-11-24 and committed on 2026-11-27 (commit 595a6729d), the research rule read from hoi4.exe 1.20.1, and Adam's choices of 2026-12-01, 2026-12-02 and 2026-12-03.

> **For agentic workers:** Adam chose subagent-driven execution on 2026-12-02. REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Undo the one-year start shift on every tank hull, set every hull to a research cost of 3.85 (300 days with no bonus) except light hulls, which get 1.925 (150 days, 1.3.2), and set the 24 tank gun techs to the gun costs of 1.3.1.

**Architecture:** One stdlib Python script reads the 183 hull research items from 14 files and the 24 gun research items from one file. For hulls it takes each item's pre-shift year from git and edits only the `start_year` and `research_cost` lines. For guns it edits only the `research_cost` line. It checks every file before it writes any, rolls back on failure, and keeps one manifest for a byte-exact revert.

**Tech Stack:** Python 3.14 standard library with `unittest`, git, HOI4 script text (CRLF line ends in the working tree, LF in git).

**Spec:** Chapter 1 of this document. Adam agreed the hull approach in chat on 2026-12-01: "300 days with the shift removed, write the plan". On 2026-12-02 he chose subagent-driven execution, said not to copy to Hearts of Oak 2, and gave the gun costs of 1.3.1. Chapter 1.10 records the points Adam decided on 2026-12-02. On 2026-12-03 he ruled that light hulls cost less than the rest and chose 1.925 for them (1.3.2, Task 5).

## Global Constraints

- Edit only the `start_year` and `research_cost` lines of hull items, and only the `research_cost` line of the 24 gun items. Every other byte stays the same, including CRLF line ends and non-ASCII text.
- `research_cost = 3.85` on every hull except the 55 light hulls, which get `research_cost = 1.925` (1.3.2). One cost point is 78 days: BASE_TECH_COST = 78 at `common/defines/00_defines.lua:874`.
- Gun costs are the new costs of 1.3.1: automatic_gun to automatic_gun5 = 1, rocket and rocket2 = 1, every other gun tech = 2.
- Each hull `start_year` returns to its value in the parent of the shift commit: `PRE_SHIFT_REF = "9d358830714f311bf0fa631c44557c86e4638d36"`. The script reads it from git and never subtracts 1. Gun start years do not change.
- Git runs with an argument list, never through a shell.
- No define changes. BASE_YEAR_AHEAD_PENALTY_FACTOR stays 4 (+400% per year early).
- Run every Python command with `python -B -I`, so no `__pycache__` appears in the repo.
- Manifests and backups live outside both mods, in `C:/Users/adamg/Documents/hoi4-mod-backups/tank_hull_research/`, never in the repo.
- No commit and no push unless Adam asks. Stage by explicit path only.
- No write to Hearts of Oak 2 - Updated at all (Adam, 2026-12-02).
- Another session's plan edits some of the same files. Chapter 2.4 sets the order. Never undo with `git checkout`.
- No `python -` stdin form, no `cd`, no installs, no read of `.env` or `.credentials.json`.
- Label every result: measured, worked out, or assumed (nobody checked).

## Review Focus

1. **`research_cost_coeff` and decoy keys inside nested blocks, comments or strings, including gun names used as keys inside `dependencies` blocks.** They must stay untouched. Tests: `test_find_hulls_ignores_research_cost_coeff`, `test_find_hulls_skips_decoys_in_nested_blocks_comments_strings`, `test_find_techs_by_name_ignores_nested_decoys` (Task 1).
2. **A hull block with no, duplicate or non-numeric `start_year` or `research_cost`; a gun tech that is missing, duplicated or at a cost that is neither today's value nor the new one.** The run must stop. For incomplete hulls and guns it names every problem; for the other errors it names the first. Tests: `test_incomplete_hull_stops_plan`, `test_gun_missing_or_duplicate_stops_plan`, `test_gun_unexpected_cost_stops_plan` (Task 2).
3. **CRLF or LF line ends, non-ASCII text, and a file without a final newline.** They must survive the edit. The real gun file has no final newline. Tests: `test_apply_preserves_bytes_outside_edits`, `test_gun_costs_applied_and_other_techs_untouched` (Task 2).
4. **A file that another session changed during the run.** The run must refuse before it writes any file, and a rollback must not overwrite the other session's edit. Tests: `test_refuses_changed_file`, `test_rollback_spares_foreign_edit` (Task 2).
5. **A failure halfway, a second run, and a revert.** A failure must roll back, also when the gun file is the one that fails, and must leave no temp file and no manifest. A second run must change nothing. A revert must restore the exact bytes, also from a half-applied state, and must keep the manifest. Tests: `test_apply_failure_rolls_back`, `test_idempotent`, `test_second_apply_keeps_manifest`, `test_revert_restores_bytes`, `test_revert_partial_state`, `test_revert_refuses_edited_file` (Task 2).

---

## 1. Design

1.1 **Intent.** Adam wants rushing tank research to pay much less. Rushing stays possible, but only ahead-of-time bonuses should make it strong. The change covers tanks only: the 183 hulls and the 24 gun techs.
1.2 **Change A, years.** Every hull's `start_year` goes back to its value before the shift. A "1940" hull then counts to 1940 again. (167 of the 183 hull names carry the year they return to; the other 16 are amphibious hulls or have a name year that differs by one.)
1.3 **Change B, hull cost.** Every hull's `research_cost` becomes 3.85, except light hulls (1.3.2). That is 300.3 days at no bonus, 200 days at +50% and 150 days at +100%.
1.3.1 **Change C, gun costs.** Adam's wording of 2026-12-02 (typo corrected, lines joined by semicolons): "keep automatic gun research cost 1; rocket, rocket2 research cost to 1; automatic_gun5 1; all other guns research cost to 2". The 24 gun techs sit in `common/technologies/Tank_modules.txt` (measured in MFU on 2026-12-02; a scan of Hearts of Oak 2 on 2026-12-01 showed the same 24 values).

| Group | Techs | Cost today | New cost | Days at no bonus, today to new |
|---|---|---|---|---|
| Automatic guns, kept | automatic_gun, automatic_gun2, automatic_gun3, automatic_gun4 | 1 | 1 | 78 to 78 |
| Automatic gun 5 | automatic_gun5 | 0.2 | 1 | 15.6 to 78 |
| Rockets | rocket, rocket2 | 0.6 | 1 | 46.8 to 78 |
| Other guns, now 1 (11 techs) | small_gun, small_gun2, small_gun3, medium_gun2, medium_gun3, support_gun, support_gun2, support_gun3, howizer, howizer2, siege_gun | 1 | 2 | 78 to 156 |
| Other guns, now 1.2 (4 techs) | medium_gun4, heavy_gun, very_heavy_gun, super_heavy_gun | 1.2 | 2 | 93.6 to 156 |
| Other guns, now 1.3 (2 techs) | heavy_gun2, very_heavy_gun2 | 1.3 | 2 | 101.4 to 156 |

- 24 techs in all; 20 need an edit, because the four automatic guns stay at 1.
- The 20 edits change the file by -18 bytes (nine values shrink by two characters; eleven stay the same length). Worked out from the cost texts.

1.3.2 **Change D, light hulls (Adam, 2026-12-03).** Adam's words: "universal cost for every tank type except lights which have less", then "do 1.925 for lights".
- A hull is light when `light` is one of the `_`-separated words of its name. That gives 55 hulls, all named `<tag>_<year>_light_tank_chassis`: 4 in each of the 13 country files and the 3 generic `gen_` hulls in `NSB_armor.txt` (measured on 2026-12-03). No other hull name holds the word.
- Light hulls get `research_cost = 1.925`: 150.15 days at no bonus, half the other hulls' cost. Before the change, a light hull cost half a medium too.
- Every other hull class, including super-heavy and amphibious hulls, stays at 3.85. Years and guns do not change.

| Light hulls | Hulls | Cost before the change | New cost | Days at no bonus, before to new |
|---|---|---|---|---|
| Country light hulls | 52 | 1 | 1.925 | 78 to 150.15 |
| Generic light hulls (`gen_`) | 3 | 2 | 1.925 | 156 to 150.15 |

1.4 **Scope.** The scope is the 183 hulls in these 14 files of `common/technologies/`: NSB_armor, NSB_BUL_armor, NSB_CAN_armor, NSB_FRA_armor, NSB_GER_armor, NSB_HUN_armor, NSB_ITA_armor, NSB_JAP_armor, NSB_POL_armor, NSB_ROM_armor, NSB_SLO_armor, NSB_SOV_armor, NSB_UK_armor and NSB_USA_armor (all `.txt`), and the 24 gun techs of 1.3.1 in `Tank_modules.txt` in the same folder. That makes 15 files.
1.5 **Out of scope.** These stay as they are:
- the hidden item `GER_heavy_tank_1939`, and the Dutch colonial light armour item in `NSB_HOL_armor.txt` (a subunit tech, not a hull);
- the other techs in `Tank_modules.txt` (armour sloping, autoloaders, cupolas and so on), armoured cars and old armour trees;
- `rom_advanced_turret` ([NSB_ROM_armor.txt:700](../../../common/technologies/NSB_ROM_armor.txt)): it unlocks the module `tank_medium_cannon_2` but is a turret tech, already at cost 2 (measured on 2026-12-02);
- the +400% penalty, the computer players' limit on early research, free hull grants and focus bonuses;
- Hearts of Oak 2 - Updated, the mod Adam plays (his order of 2026-12-02). The same script can do it later with `--root`, but only on his new yes.

1.6 **Expected effect** (worked out with a script from the research rule in hoi4.exe 1.20.1; two reviewers reproduced it within one day; not tested in game).

Rusher's lead and on-time dates, cost-2 hull, today against the new setup. "On time" means starting on 1 Jan of the hull's own year: Jan 1941 today, Jan 1940 after the change.

| Measure | Today | New |
|---|---|---|
| Jan 1937 start finishes, no bonus | 26 Jun 1940 | 9 Mar 1940 |
| Jan 1937 start finishes, +100% | 12 Jun 1939 | 17 Aug 1939 |
| Lead of that start over an on-time player, no bonus | 11.3 months | 7.7 |
| Lead of that start over an on-time player, +100% | 21.2 months | 9.4 |
| On-time player finishes, no bonus | 6 Jun 1941 | 28 Oct 1940 |
| On-time player finishes, +100% | 20 Mar 1941 | 31 May 1940 |

Cut of a rusher's lead 4 years early, no bonus, at equal years early (the year revert is not mixed in):

| Hull cost today | Lead today | Lead new | Cut |
|---|---|---|---|
| 2 (122 hulls) | 11.3 months | 8.5 | 25% |
| 1.25 (9 hulls) | 17.7 | 8.5 | 52% |
| 1 (52 hulls) | 21.2 | 8.5 | 60% |

- The 8.5-month floor does not move with cost. Only the penalty strength moves it.
- The table's "Lead new" holds for 3.85. Light hulls at 1.925 (1.3.2) keep a lead of 11.8 months, 4 years early, no bonus. That is a 44% cut for the 52 cost-1 lights. The 3 generic lights go from 11.3 to 11.8 months. Worked out on 2026-12-03 with the same rule; not tested in game.
- A rusher 1 year early gains 4.8 months in both setups on a cost-2 hull with no bonus.
- On-time research gets longer: 156 to 300 days for the 119 non-light cost-2 hulls and 97.5 to 300 for the 9 cost-1.25 hulls, all with no bonus. Light hulls (1.3.2) go from 78 to 150.15 days (52 hulls) and from 156 to 150.15 days (3 generic hulls).
- Total hull research load rises 1.95 times (307.25 to 598.675 cost points). Germany: 29.25 to 57.75. Soviets: 26.0 to 50.05. Britain: 27.25 to 53.9. Worked out by reviewers on 2026-12-03. With lights at 3.85 too, it was 2.29 times (704.55).

1.6.1 **Expected effect on guns** (worked out with the same rule; not tested in game; I did not simulate the 0.2, 0.6, 1.2 and 1.3 starting points).
- Gun start years do not change. The game starts on 1 Jan 1936, so a gun with a start year of 1936 or earlier has no ahead penalty at game start and cannot be rushed. Four of the changed guns are like that: small_gun (1934), small_gun2, support_gun and howizer (1936). For them the change only doubles the on-time length, from 78 to 156 days.
- The other 16 changed guns have a start year of 1940 or later and can be rushed.
- A start 4 years early, no bonus, leads an on-time player by 21.2 months on a cost-1 tech and 11.3 months on a cost-2 tech (the same rows as the hull table above). So the 7 rushable guns that go from 1 to 2 (small_gun3, medium_gun2, medium_gun3, support_gun2, support_gun3, howizer2, siege_gun) lose 47% of that lead.
- The 6 guns that go from 1.2 or 1.3 to 2, and the three techs that rise to 1 from 0.2 and 0.6, lose lead too, because every rise in cost lowers it. How much I did not work out.
- The four automatic guns keep today's lead.
- Free grants bypass these costs: see the second point of 1.10.

1.7 **Approaches Adam rejected or did not pick.**
- A date lock on each hull: rejected, because rushing must stay possible.
- A stronger penalty for all research: rejected, because the scope is tanks only.
- A different cost per hull class (3.9, 1.9 and 1.5, or 6.0, 4.5 and 3.8): offered, not picked. Adam picked one cost of 300 days. On 2026-12-03 he ruled that light hulls cost less: 1.925 (1.3.2).
- Copying the change to Hearts of Oak 2 - Updated: Adam said no on 2026-12-02.

1.8 **Calls I made, not agreed in chat. Please check them.**
- One cost, 3.85, for every hull class, including super-heavy and amphibious hulls. Settled by Adam on 2026-12-03: 3.85 for every class except light hulls, which get 1.925 (1.3.2).
- "Automatic gun" means automatic_gun to automatic_gun4 (kept at 1). automatic_gun5 is named on its own line in Adam's text, so it goes to 1.
- "All other guns" means every one of the 24 techs that Adam did not name: this includes support_gun, howizer and siege_gun (support, howitzer and siege guns). They all go to 2.
- Gun techs get a cost change only: no year change, no 3.85.
- One script, one run and one manifest cover hulls and guns, so one check, one apply and one revert handle all 15 files.
- This plan applies before the other session's tank conversion plan (2.4), because its edits are line for line.
- The script and its tests live in `tools/tank_hull_research/`, like the other tools in the repo.
- Tests use `unittest`, because `pytest` is not installed and I may not install software without Adam's yes.
- Manifests and backups go to `C:/Users/adamg/Documents/hoi4-mod-backups/tank_hull_research/`, outside the repo.
- Nothing is committed. Adam decides when.

1.9 **What is left for the builder.** The names of test helpers beyond those named here, and the wording of error messages.

1.10 **Points Adam decided.** On 2026-12-02 Adam accepted all four as they stand. None blocks the build. Each is a product question.
- **Who can rush by ahead bonus.** Of 123 bonus blocks that touch a hull or an armour category, 11 remove years of penalty. None belongs to Germany, Britain, the USA, Japan, Italy or France. After this change those six can rush only with plain bonuses. The plan says "rushing stays possible", which holds for Canada, the Soviets, Vichy France, Hungary, Romania, Czechoslovakia and Manchukuo. Adding ahead bonuses to major focuses is a separate content change.
- **Free grants of guns and modules.** When a hull finishes, its `on_research_complete` block grants gun techs for free: 101 lines in the 14 hull files (89 on 87 hulls and 12 on turret and spaced-armour techs; measured by a reviewer). They skip the new gun costs of 1.3.1, so a player who researches the hull gets that gun at no cost. Two more routes skip them (measured by a reviewer): 23 hulls list a gun module directly in their own module unlocks, and some focuses grant guns (germany.txt 2, netherlands.txt 9). 36 grants hand out a module with a later year than the hull, up from 17 today (measured by a reviewer). A rushed hull then gives modules with no ahead penalty. This is the state before the shift. Removing the grants is a separate content change.
- **Design company funds.** A design team finishing a hull earns 500 funds per cost point (assumed, from the define comment). That is 1,925 per hull (962.5 per light hull, 1.3.2) against 500, 625 or 1,000 today. Tank design companies level up faster. The same assumption would make a cost-2 gun pay 1,000 against 500 at cost 1.
- **Computer players.** The one-year revert brings hulls earlier by more than the cost delays them (assumed, not traced in the exe). Adam's ruling of 2026-12-02: this is already settled in the 1.6 table. Hulls do arrive earlier, but only by a minor amount, and rushing with a bonus gets worse than today. No baseline of today's AI hull dates exists, and none is needed. A second mechanism is untraced: the AI weighs completion time when it picks research (RESEARCH_BASE_DAYS = 85 at `common/defines/00_defines.lua:3590`), and hulls are now slower than every tech except seven at cost 5 (assumed: nobody checked the effect).

## 2. File structure

2.1 **Create:**
- `tools/tank_hull_research/hull_research.py`: parse, plan, apply, revert, command line.
- `tools/tank_hull_research/test_hull_research.py`: the twenty-four tests below, and eleven more added by the final fix wave (35 in all, built on 2026-12-02). Task 5 added six more (41 in all, 2026-12-03).

2.2 **Modify (MFU), the 15 files of 1.4 in `common/technologies/`.**
2.3 **Hearts of Oak 2 - Updated: no write** (Adam, 2026-12-02). Measured on 2026-12-01: its 14 hull files are byte-identical to the MFU files.
2.4 **Not ours.**
- `common/units/equipment/modules/00_tank_modules.txt` shows as modified in git. Another session changed it. Do not touch or stage it. Do not confuse it with `common/technologies/Tank_modules.txt`, which this plan edits; git showed that one as unmodified on 2026-12-02.
- Another session's plan, [2026-12-01-tank-conversion-discount.md](2026-12-01-tank-conversion-discount.md), also edits `Tank_modules.txt` and the NSB files (a reviewer read its text; its tool sits in `tools/tank_conversion/`). Its Global Constraints still say "the same 14 files", but this plan now edits 15.
- Order: this plan applies first. The other plan must then run its own check again before it applies. Undo runs in the reverse order, because each tool guards its revert by the hash of the whole file, so a revert fails while the other tool's edits sit in the file.
- What happened (measured on 2026-12-03): the other plan applied at about 12:14 on 2026-12-03, on top of this plan's Tasks 1 to 3. It edited NSB_USA_armor.txt again at 12:46. So this plan's main manifest now refuses to revert. The light run of Task 5 comes third, and the undo order becomes: the light run, then the other plan's revert, then this plan's main manifest.
- This plan never edits, stages or reverts that plan's files.

2.5 **Line ends (measured).** `core.autocrlf` is true. Git holds LF text; the working files are CRLF. So `git show` returns LF, and a plain compare with a working file always fails. Use `git cat-file --filters` for such a compare. `Tank_modules.txt` is `i/lf w/crlf`, has no final newline and no non-ASCII byte (measured on 2026-12-02).

## Task 1 — Read the hulls, the guns and the pre-shift years

**Files:**
- Create: `tools/tank_hull_research/hull_research.py`
- Test: `tools/tank_hull_research/test_hull_research.py`

**Interfaces:**
- Produces:
  - `PRE_SHIFT_REF = "9d358830714f311bf0fa631c44557c86e4638d36"`.
  - `class PlanError(Exception)` and `class ParseError(PlanError)`.
  - A value counts as numeric when its whole token matches `[0-9]+(\.[0-9]+)?`.
  - `@dataclass class Tech: file: str; name: str; start_years: list[str]; research_costs: list[str]; year_span: tuple[int, int] | None; cost_span: tuple[int, int] | None`. It stands for a hull or a gun tech. The lists hold the raw text of every `start_year` and `research_cost` found at the item's own depth. A span is `(start, end)` byte offsets of the number text, end exclusive. A span is set only when its list has exactly one numeric entry.
  - `find_hulls(data: bytes, file: str) -> list[Tech]`. The `technologies = { }` body is depth 1. An item's key sits at depth 1, and its own keys are tokens at depth 2. A hull is an item whose `enable_equipments` block holds a word containing `chassis`. `\r` counts as whitespace and ends a number. It raises `ParseError` at the end of the data if braces are unbalanced.
  - `find_techs(data: bytes, file: str, names: set[str]) -> list[Tech]`. It uses the same scan as `find_hulls` and returns the depth-1 items whose key is in `names`, in file order. A name used as a key inside a nested block does not count. A name that is absent from the data is absent from the result.
  - `git_show(git_root: Path, ref: str, path: str) -> bytes`. It runs `["git", "-C", str(git_root), "show", f"{ref}:{path}"]` with `capture_output=True, check=True`, no shell.
  - `original_years(show: Callable[[str, str], bytes], files: list[str], ref: str = PRE_SHIFT_REF) -> dict[tuple[str, str], int]`. It calls `show(ref, f"common/technologies/{file}")` for each file, runs `find_hulls`, and keys the year by `(file, name)`. `main` passes `functools.partial(git_show, git_root)` as `show`.

- [x] **Step 1.1: Create `hull_research.py` containing only a docstring.** The tests import it as `import hull_research as hr` and call `hr.find_hulls(...)`, never `from hull_research import ...`. The test file defines the helper `text(data, span) -> bytes` that returns `data[span[0]:span[1]]`, and every span assertion uses it. Then write seven failing tests in `test_hull_research.py`.
  - The hull fixture is bytes with CRLF line ends, and its value lines are indented with two tabs. It has the shapes the real files have: `@1934 = 1` at depth 1; a light hull `t_light` with `research_cost = 1`, `start_year = 1937` and `path = { leads_to_tech = x research_cost_coeff = 7 }`; a hull `t_medium` with `start_year = 1937 # note` placed before `research_cost`; a one-line `enable_equipments = { t_chassis_x }` hull `t_chassis_x` with `categories = { all_armour` (a word on the brace line) and `position = { x = -4 y = @1936 }`; and a non-hull item `t_motor` whose `enable_equipments` holds only `motorized_equipment_1`.
  - The gun fixture is `Tank_modules.txt` bytes with CRLF line ends and no final newline: `small_gun` (`research_cost = 1`, a nested `path = { leads_to_tech = x research_cost_coeff = 1 }` and a nested `dependencies = { medium_gun2 = 1 }`), `medium_gun2` (`research_cost = 1.2`) and `t_radio` (`research_cost = 5`).
  - `test_find_hulls_ignores_research_cost_coeff`: assert the names are `["t_light", "t_medium", "t_chassis_x"]`, `text(data, hulls[0].year_span) == b"1937"`, `text(data, hulls[0].cost_span) == b"1"`, and `hulls[0].cost_span[0] == data.index(b"research_cost = 1") + len(b"research_cost = ")`.
  - `test_find_hulls_skips_non_hull`: assert `"t_motor"` is not in the names.
  - `test_find_hulls_skips_decoys_in_nested_blocks_comments_strings`: add decoys `allow = { research_cost = 99 start_year = 1800 }`, `dependencies = { start_year = 1801 }`, a line `# start_year = 1802` and `name = "x # start_year = 1803 {"`. Assert the first hull still has `start_years == ["1937"]` and `research_costs == ["1"]`.
  - `test_find_techs_by_name_ignores_nested_decoys`: with the gun fixture, assert `find_techs(data, "Tank_modules.txt", {"small_gun", "medium_gun2"})` returns the names `["small_gun", "medium_gun2"]` in that order, with `research_costs == ["1"]` and `["1.2"]`, and `text(data, techs[0].cost_span) == b"1"`. Assert `t_radio` is not returned and `find_techs(data, "Tank_modules.txt", {"no_such_tech"}) == []`.
  - `test_unbalanced_braces_raise_parseerror`: drop the last `}` of the hull fixture; assert `ParseError`.
  - `test_original_years_reads_pre_shift_file`: run once with the CRLF fixture and once with the same bytes converted to LF. The fake `show(ref, path)` records its two arguments and returns the fixture with `start_year = 1936` for `t_light`. Assert the result has `("NSB_X.txt", "t_light"): 1936` and that the fake received `("9d358830714f311bf0fa631c44557c86e4638d36", "common/technologies/NSB_X.txt")`.
  - `test_real_tree_smoke`: take the repo root from `Path(__file__).resolve().parents[2]`; skip if `common/technologies` is missing there. Parse the 14 real hull files; assert 183 hulls, one numeric year and one numeric cost on each, and `text(data, span)` equal to those texts. Parse the real `Tank_modules.txt` with `find_techs` for the 24 gun names of 1.3.1; assert 24 techs, one numeric cost on each, and `text(data, cost_span)` equal to that text.
- [x] **Step 1.2: Run the tests; they must fail.** Run: `python -B -I -m unittest discover -s tools/tank_hull_research -p "test_*.py" -v`. Expected: 7 errors, all `AttributeError`.
- [x] **Step 1.3: Implement `PlanError`, `ParseError`, `find_hulls`, `find_techs`, `git_show` and `original_years`.** Scan the bytes with a small tokenizer that skips `#` comments and quoted text and tracks brace depth. Collect each item's own-depth keys in one pass. `find_hulls` and `find_techs` filter that one scan.
- [x] **Step 1.4: Run the tests; they must pass.** Run the Step 1.2 command. Expected: `Ran 7 tests`, then `OK` with no `skipped` in the last line. A skipped smoke test counts as not passed.

## Task 2 — Plan, apply and revert with guards

**Files:**
- Modify: `tools/tank_hull_research/hull_research.py`
- Test: `tools/tank_hull_research/test_hull_research.py`

**Interfaces:**
- Consumes: `PlanError`, `ParseError`, `Tech`, `find_hulls`, `find_techs`, `git_show`, `original_years` from Task 1.
- Produces:
  - `HULL_COST = "3.85"`, `LIGHT_HULL_COST = "1.925"` and `hull_cost(name: str) -> str` (added by Task 5: `LIGHT_HULL_COST` when `light` is one of the `_`-separated words of `name`, else `HULL_COST`), `FILES: list[str]` (the 14 hull file names of 1.4, each with its `.txt` ending) and `GUN_FILE = "Tank_modules.txt"`.
  - `GUNS: dict[str, tuple[str, str]]`: each of the 24 gun techs of 1.3.1 mapped to `(cost today, new cost)` as text, for example `"rocket": ("0.6", "1")` and `"automatic_gun": ("1", "1")`.
  - Errors, all subclasses of `PlanError`: `IncompleteHull`, `IncompleteGun`, `UnknownOriginalYear`, `UnexpectedYearDelta`, `UnexpectedGunCost`, `ChangedSinceReview`, `ManifestExists`. `IncompleteHull` and `IncompleteGun` report every problem in one message, each as `file:name:reason`, one per line. The others name the first problem they find. `make_plan` checks all hull files first, in `files` order, then the gun file.
  - `@dataclass class Edit: file: str; name: str; old_year: int | None; new_year: int | None; old_cost: str; new_cost: str; year_span: tuple[int, int] | None; cost_span: tuple[int, int]`. There is one `Edit` per tech that needs at least one change. A gun edit has both years and `year_span` set to `None`.
  - `@dataclass class Plan: edits: list[Edit]; sha256: dict[str, str]; data: dict[str, bytes]; files: list[str]; gun_file: str | None; guns: dict[str, tuple[str, str]]`. The `data` buffers and hashes are keyed by file name, for the hull files and, when `guns` is not empty, the gun file. `gun_file` is `None` when `guns` is empty. The last three fields hold the arguments `make_plan` resolved, so `apply_plan` can run the finders again.
  - `make_plan(tech_dir: Path, originals: dict[tuple[str, str], int], files: list[str] | None = None, gun_file: str | None = None, guns: dict[str, tuple[str, str]] | None = None) -> Plan`. `None` means the module value (`FILES`, `GUN_FILE`, `GUNS`), read at call time. An empty list or dict means none. It reads each file once. With `guns` empty it does not read the gun file.
    - Hulls: it raises `IncompleteHull` unless each hull has exactly one numeric year and one numeric cost. It raises `UnknownOriginalYear` for a hull with no entry in `originals`. It raises `UnexpectedYearDelta` unless every hull is already at its original year or exactly one year above it. A hull already at its original year and its own target cost, `hull_cost(name)`, makes no edit.
    - Guns: it raises `IncompleteGun` unless each name in `guns` appears exactly once at depth 1 with exactly one numeric `research_cost`. It raises `UnexpectedGunCost` unless the cost text equals today's value or the new value. A gun already at its new value makes no edit.
  - `apply_plan(tech_dir: Path, plan: Plan, manifest: Path) -> int`, returning the byte delta (it may be negative). With no edits it returns 0 and touches no file and no manifest. Otherwise it follows this order:
    1. Re-read all files in `plan.data` and raise `ChangedSinceReview` if any hash differs from `plan.sha256`. Nothing is written yet.
    2. Build the new bytes from `plan.data` by editing spans from the end toward the start. Run the finders again on them. Assert: hull and gun names and counts are unchanged; each edited hull has year `Edit.new_year` and cost `hull_cost(name)`; each edited gun has cost `Edit.new_cost`; putting the old values back at the spans reproduces the old bytes.
    3. Create the manifest's parent folder if it is missing. Create the manifest in exclusive mode; raise `ManifestExists` if it exists. Layout: `{"tech_dir": str, "files": {name: {"sha256_before": str, "sha256_after": str, "old_bytes_b64": str}}}`. It lists only the files that have edits. `tech_dir` is recorded for information only.
    4. Write the files in this order: the hull files in `files` order, then the gun file last. For each file, write a temp file named `<name>.hrtmp` in the same folder (the suffix is not `.txt`, so the game never loads it) and `os.replace` it over the original. On any exception: delete the temp files; restore each file already replaced from the in-memory old bytes, but only if its current hash equals the new hash this run wrote; leave any other file alone and name it in the message of the re-raised error; delete the manifest created in step 3; then re-raise.
  - `revert(tech_dir: Path, manifest: Path) -> int`, returning the number of files restored. It uses its own `tech_dir` argument. It checks every file first. A file at `sha256_after` is restored. A file at `sha256_before` is skipped. Any other state raises `ChangedSinceReview` before any write. It checks that `old_bytes_b64` hashes to `sha256_before`. It never deletes the manifest.
  - `main(argv: list[str], show: Callable[[str, str], bytes] | None = None, files: list[str] | None = None, gun_file: str | None = None, guns: dict[str, tuple[str, str]] | None = None) -> int`. `None` means the module value, or for `show` the function `functools.partial(git_show, git_root)`. Options: `--root` (default: the repo root derived from `__file__`), `--git-root` (default: `--root`), `--ref` (default `PRE_SHIFT_REF`), `--manifest`, and one of `--check` (default), `--apply`, `--revert`, mutually exclusive. `--apply` and `--revert` without `--manifest` end in an argparse error (`SystemExit` with code 2). `tech_dir` is `Path(root) / "common" / "technologies"`.
  - Output, on stdout. Check prints `hulls: N in M files; start_year edits: A; research_cost edits: B` and `guns: G in K files; research_cost edits: C`, and a third line `all at target` when A, B and C are all 0. N is the hulls found, M the hull files read, G the gun techs found, K 1 when `guns` is not empty and else 0. The word is "file" when the count before it is 1. A is the hull edits with `old_year != new_year`, B the hull edits with `old_cost != new_cost`, C the gun edits. Apply prints `applied: E lines in M files; bytes: +B` with E = A + B + C, M the files that have edits, and B signed (`{:+d}`). Revert prints `reverted: M files` with M the files restored. Exit code 0 on success, including a check with edits pending. On `PlanError`, `subprocess.CalledProcessError` or `OSError` it prints the message to stderr and returns 1. Any other exception shows a traceback.
  - The file starts with a docstring giving usage from the mod root, like `tools/terrain_copies/sync.py`.

- [x] **Step 2.1: Write seventeen failing tests.** Write every fixture to a temporary folder with two-tab value lines and CRLF line ends. The hull fixtures are exactly these. `NSB_X.txt` holds `t_light` (`start_year = 1937`, `research_cost = 1`), `t_medium` (`start_year = 1940 # note`, `research_cost = 2`) and the non-hull `t_motor`. `NSB_Y.txt` holds `t_light` (`start_year = 1937`, `research_cost = 1`). Use `files=["NSB_X.txt", "NSB_Y.txt"]`, `guns={}` and `originals = {("NSB_X.txt", "t_light"): 1936, ("NSB_X.txt", "t_medium"): 1939, ("NSB_Y.txt", "t_light"): 1936}`. The gun fixture is `Tank_modules.txt` with no final newline, holding `small_gun` (cost 1, with the nested decoys of Task 1), `medium_gun2` (cost 1.2), `automatic_gun` (cost 1), `rocket` (cost 0.6) and `t_radio` (cost 5). The gun tests write only that file and pass `files=[]`, `originals={}` and `guns = {"small_gun": ("1", "2"), "rocket": ("0.6", "1"), "automatic_gun": ("1", "1")}`. `medium_gun2` is not in `guns`, so it must stay untouched.
  - `test_incomplete_hull_stops_plan`: with `subTest` for no `start_year`, no `research_cost`, a duplicate `start_year`, and `start_year = @x` on `t_light` of `NSB_X.txt`. Assert `IncompleteHull` inside `assertRaises`, with `NSB_X.txt` and `t_light` in the message. Then call `main(["--root", tmp, "--apply", "--manifest", m], show=fake_show, files=[...], guns={})` and assert it returns 1, stderr contains `NSB_X.txt:t_light`, and no manifest exists.
  - `test_missing_original_year_stops_plan`: drop one key from `originals`; assert `UnknownOriginalYear`.
  - `test_year_delta_not_one_stops_plan`: set a current year two above the original; assert `UnexpectedYearDelta`.
  - `test_apply_preserves_bytes_outside_edits`: put `é` (as UTF-8) in a comment and in a quoted `name = "Gefechtsaufklärer"` inside a hull's `on_research_complete`, and drop the final newline. After apply, assert `find_hulls(after)` gives years 1936 and 1939 and cost `"3.85"` for `NSB_X.txt`; exactly 4 lines of that file differ and they are `b"\t\tstart_year = 1936\r"`, `b"\t\tstart_year = 1939 # note\r"` and two `b"\t\tresearch_cost = 3.85\r"`; putting the old values back at the spans gives `before`; `after.count(b"\r\n") == before.count(b"\r\n")`. Run it again with an LF-only fixture and assert `after.count(b"\r") == 0`.
  - `test_non_hull_untouched`: the `t_motor` item's bytes are identical after apply.
  - `test_refuses_changed_file`: make a plan for two files, change the second file, assert `ChangedSinceReview`, the first file is byte-identical to before, and no manifest exists.
  - `test_apply_failure_rolls_back`: patch `os.replace` with a wrapper that calls the real function except on call number N, where it raises `OSError`. Run it with the hull fixture and N = 2, and again with the hull and gun fixtures together and N = 3 (the gun file is written last). Assert every file equals its old bytes, no `.hrtmp` file remains, no manifest exists, and the folder listing equals the one before.
  - `test_rollback_spares_foreign_edit`: patch `os.replace` so that on its second call it first overwrites `NSB_X.txt` by hand with foreign bytes and then raises `OSError`. Assert `NSB_X.txt` still holds the foreign bytes, `NSB_Y.txt` equals its old bytes, no manifest exists, and the raised message names `NSB_X.txt`.
  - `test_idempotent`: apply, then `make_plan` again; assert `plan.edits == []`, and `apply_plan` with that plan writes no file and no manifest.
  - `test_second_apply_keeps_manifest`: apply, then `revert`, then `apply_plan` with the same first plan onto the same manifest path; assert `ManifestExists` and that the manifest bytes are unchanged. The revert must not have deleted the manifest.
  - `test_revert_restores_bytes`: apply, then `revert`; assert the bytes equal the originals, also for the gun file when it is in the plan.
  - `test_revert_partial_state`: apply, restore one file by hand to its old bytes, then `revert`; assert all files end at the old bytes.
  - `test_revert_refuses_edited_file`: apply, change one file by hand, then `revert`; assert `ChangedSinceReview` and that no file was written.
  - `test_gun_costs_applied_and_other_techs_untouched`: apply the gun fixture; assert `small_gun` costs `"2"`, `rocket` costs `"1"`, `automatic_gun` costs `"1"`; exactly 2 lines differ and equal `b"\t\tresearch_cost = 2\r"` and `b"\t\tresearch_cost = 1\r"`; the `medium_gun2` and `t_radio` items' bytes are identical; the file has no final newline before and after; the byte delta is -2.
  - `test_gun_missing_or_duplicate_stops_plan`: with `subTest` for a name in `guns` that is absent from the file, a gun key duplicated at depth 1, a gun with no `research_cost`, and a gun with `research_cost = @x`. Assert `IncompleteGun` with the file and name in the message.
  - `test_gun_unexpected_cost_stops_plan`: set `small_gun` to `research_cost = 1.5`; assert `UnexpectedGunCost`.
  - `test_main_output_and_exit_codes`: write the three fixture files to a temporary folder. Use a fake `show` that returns the pre-shift hull fixtures (years 1936, 1939 and 1936). Call `main` with `files=["NSB_X.txt", "NSB_Y.txt"]`, `gun_file="Tank_modules.txt"` and the three-gun `guns`. Assert `--check` returns 0 and prints `hulls: 3 in 2 files; start_year edits: 3; research_cost edits: 3` and `guns: 3 in 1 file; research_cost edits: 2`. Assert `--apply --manifest m` returns 0 and prints `applied: 8 lines in 3 files; bytes: +7`. Assert a second `--check` prints `start_year edits: 0; research_cost edits: 0`, `research_cost edits: 0` and `all at target`. Assert `--revert --manifest m` returns 0, prints `reverted: 3 files`, and restores all bytes. Assert `--apply` without `--manifest` raises `SystemExit` with code 2.
- [x] **Step 2.2: Run the tests; they must fail.** Same command as Step 1.2. Expected: the 17 new tests error; the 7 old tests pass.
- [x] **Step 2.3: Implement `HULL_COST`, `FILES`, `GUN_FILE`, `GUNS`, the errors, `Edit`, `Plan`, `make_plan`, `apply_plan`, `revert` and `main`** as the Interfaces block specifies.
- [x] **Step 2.4: Run all tests; they must pass.** Expected: `Ran 24 tests`, then `OK` with no `skipped` in the last line.

Note of 2026-12-03: Task 5 changed some expectations above. In the fixtures, `t_light` now gets 1.925, so `test_apply_preserves_bytes_outside_edits` expects one `research_cost = 1.925` line, and `test_main_output_and_exit_codes` expects `bytes: +9` instead of `+7`.

## Task 3 — Rehearse, apply to the MFU mod, and verify

**Files:**
- Modify: the 15 files of 1.4.

- [x] **Step 3.0: Check the tree is clean.** Run: `git status --short -- common/technologies`. Expected: no output. If any tech file shows as modified, stop and ask Adam: another session has edited it (2.4). Then create the backup folder with `mkdir -p C:/Users/adamg/Documents/hoi4-mod-backups/tank_hull_research/mfu_before` and copy the 15 files into it (this is the durable pre-change copy).
- [x] **Step 3.1: Rehearse on a scratch copy.** Copy the 15 files into `<scratchpad>/rehearsal/common/technologies/`. Run: `python -B -I tools/tank_hull_research/hull_research.py --root <scratchpad>/rehearsal --git-root . --apply --manifest <scratchpad>/rehearsal_manifest.json`. Expected: `applied: 386 lines in 15 files; bytes: +504`. Record the SHA-256 of the 15 results.
- [x] **Step 3.2: Check the real tree.** Run: `python -B -I tools/tank_hull_research/hull_research.py --root . --check`. Expected: `hulls: 183 in 14 files; start_year edits: 183; research_cost edits: 183` and `guns: 24 in 1 file; research_cost edits: 20`. If the numbers differ, stop and report.
- [x] **Step 3.3: Apply.** Run: `python -B -I tools/tank_hull_research/hull_research.py --root . --apply --manifest C:/Users/adamg/Documents/hoi4-mod-backups/tank_hull_research/manifest_mfu.json`. Expected: `applied: 386 lines in 15 files; bytes: +504`. If it fails, the script has rolled back and deleted its manifest; report the message and stop.
- [x] **Step 3.4: Check the result.** Run the Step 3.2 command again. Expected: `hulls: 183 in 14 files; start_year edits: 0; research_cost edits: 0`, `guns: 24 in 1 file; research_cost edits: 0` and `all at target`. The SHA-256 of the 15 files must equal the rehearsal values.
- [x] **Step 3.5: Check line ends and diff size, in Git Bash.** Run: `git ls-files --eol -- common/technologies/NSB_armor.txt common/technologies/NSB_BUL_armor.txt` and the other 12 hull names and `common/technologies/Tank_modules.txt`. Expected: `w/crlf` on all 15. Run: `git diff --numstat -- <the 15 files>`. Expected: the added and deleted counts are equal in each row, `Tank_modules.txt` shows `20 20`, and the total is 386 each. Run: `git diff -U0 -- <the 15 files> | grep -E "^[+-][[:space:]]" | grep -v -E "^[+-][[:space:]]+(start_year|research_cost) = "; echo "rc=$?"`. Expected: no diff line, then `rc=1`.
- [x] **Step 3.6: Check the git status.** Run: `git status --short`. Expected: the 15 files, `tools/tank_hull_research/` (two `.py` files) and this plan are ours. List every other entry in the report as not ours, by name.
- [x] **Step 3.7: Do not commit, and undo only by manifest.** To undo, run the script with `--revert --manifest C:/Users/adamg/Documents/hoi4-mod-backups/tank_hull_research/manifest_mfu.json`. Since 2026-12-03 this works only last, after the light run and the other plan are undone (2.4). Never run `git checkout -- <files>`, because it would also erase another session's uncommitted edits in the same files (2.4). When Adam asks to commit, stage the 15 files of 1.4 and the two files of 2.1 by explicit path.

## Task 4 — Record the work and hand over the in-game checks

**Files:**
- Modify: memory notes `tank-designer-start-year-shift.md` and `tank-rush-study-2026-11-29.md`, and the index `MEMORY.md`.

- [ ] **Step 4.1: Update the memory notes.** Mark the shift REVERTED with the date and the new hull cost, record the gun costs of 1.3.1, state that only MFU holds the change (Hearts of Oak 2 not touched, Adam's order), and record the open points of 1.10.
- [ ] **Step 4.2: Report.** The report states that the change sits in MFU only, the files table, the owed table and the checks below. The owed table adds three lines: scripts that read hull possession (focus gates, decisions, design company traits) need no edit, but they now see hulls earlier or later than before; Adam's usual mod, Hearts of Oak 2, does not hold the change; the other session's conversion plan must run its check again (2.4); the manifest undo works only while all 15 files stay byte-identical to the apply result; the Soviet focus bonus of 0.5 year ahead (`soviet.txt:3822`) was tuned while the shifted years were live; the Canadian and Polish "1945 Heavy Tank Chassis" are back at start year 1944 (as before the shift).
- [ ] **Step 4.3: Hand these checks to Adam.** None has been run in game. They run in MFU-Updated, so Adam has to load that mod for the test, because Hearts of Oak 2 holds none of the change. A restart or new game is assumed to be needed. The game starts on 1 Jan 1936, so the gun rows use any date from then on, where a 1934 or 1936 tech has no ahead penalty.

| Check | Expected |
|---|---|
| Hover `ger_1940_medium_tank_chassis` as Germany on 1 Jan 1936 | 4.00 years ahead, +1600% (before: 5.00, +2000%) |
| Days left shown on that hull | Note the research bonus S from the tooltip. A whole-research estimate is about 1,503 days at S = 0; an instant estimate would be 5,105 (assumed: which one the screen shows is not known) |
| A hull on 1 Jan of its own year | 300.3 days divided by (1 + S) |
| A light hull, for example `ger_1936_light_tank_chassis`, on 1 Jan of its own year | 150.15 days divided by (1 + S) (cost 1.925, 1.3.2; that the game keeps the third decimal is assumed: nobody checked) |
| The same hull with its parent hull researched, then not | Same days (assumed: `research_cost_coeff` in the `path` block has no effect; not traced) |
| `small_gun2` or `howizer` as Germany from game start (Germany starts without them; the majors start with `small_gun` and `automatic_gun` already researched, so those two show no research time) | 156 days divided by (1 + S) (cost 2) |
| `automatic_gun4` as Germany on 1 Jan 1942 | 78 days divided by (1 + S), unchanged (cost 1) |
| `automatic_gun5`, `rocket` and `rocket2` on 1 Jan of their own year | 78 days divided by (1 + S) (cost 1) |
| `error.log` after loading | No new technology lines |
| A design team finishes a hull | Funds paid grow to 1,925 per hull, 962.5 per light hull (assumed from the define comment) |
| `sov_1941_medium_tank_chassis` after the focus at `soviet.txt:3822` | The tooltip shows +75% and 0.5 year ahead bonus |
| A hull that grants a later module, for example `sov_1939_light_tank_chassis` | The module with the later year is granted on completion (measured as scripted; checks the leak in 1.10) |
| AI majors, 1937 to 1942 | Note when AI Germany, the Soviets and the USA finish their 1939 to 1942 hulls. Adam ruled on 2026-12-02 that no baseline run is needed. The point of looking is the untraced AI weighting in 1.10 (assumed: nobody checked) |

## Task 5 — Light hulls at 1.925 (Adam, 2026-12-03)

**Files:**
- Modify: `tools/tank_hull_research/hull_research.py`, `tools/tank_hull_research/test_hull_research.py`
- Modify (apply): the 14 hull files of 1.4. `Tank_modules.txt` does not change.

- [x] **Step 5.1: Tests first.** Add `test_hull_cost_rule`, `test_plan_gives_light_hulls_their_own_cost`, `test_apply_writes_light_and_other_hull_costs`, `test_main_light_run_from_hull_cost` and the read-only `test_real_tree_plan_changes_only_light_hull_costs`. Assert `LIGHT_HULL_COST == "1.925"`. Update the older tests whose `t_light` expectations change. The review fix rounds added `test_undo_runs_newest_first`: the light manifest undoes first, the main manifest refuses while a later layer sits on top, and a reused manifest name exits 1 with "already exists".
- [x] **Step 5.2: Change the tool.** Add `LIGHT_HULL_COST` and `hull_cost`; `make_plan` and the read-back check in `build` use `hull_cost(name)`. Expected: `Ran 41 tests`, then `OK` (measured on 2026-12-03).
- [x] **Step 5.3: Rehearse on scratch copies of today's 15 files.** Expected and measured: `--check` shows `research_cost edits: 55`; `--apply` prints `applied: 55 lines in 14 files; bytes: +55`; each changed line is `research_cost = 3.85` to `research_cost = 1.925` inside a light hull, CRLF kept, no other byte changed; `--revert` restores all 15 files byte for byte.
- [x] **Step 5.4: Review.** Three reviewers (code, data, intent), two skeptics per serious finding, three rounds (workflow wf_baa47ce1-1cf). Code and data: approved with minors. Intent: only this plan text was open; this edit fixes it.
- [ ] **Step 5.5: Wait for the other session.** Apply only after the tank conversion session says its checks are done, and on Adam's word on timing (2.4).
- [x] **Step 5.6: Back up and check.** Copy the 14 hull files to `C:/Users/adamg/Documents/hoi4-mod-backups/tank_hull_research/mfu_before_lights/`. Run `--check` on the real tree. Expected: `start_year edits: 0; research_cost edits: 55` and `guns: 24 in 1 file; research_cost edits: 0`. If the numbers differ, stop and report.
- [x] **Step 5.7: Apply.** Run: `python -B -I tools/tank_hull_research/hull_research.py --root . --apply --manifest C:/Users/adamg/Documents/hoi4-mod-backups/tank_hull_research/manifest_mfu_lights.json`. Expected: `applied: 55 lines in 14 files; bytes: +55`. Then `--check` prints `all at target`.
- [x] **Step 5.8: Verify.** Count 55 `research_cost = 1.925` lines, all in light hulls, and 128 hulls at 3.85. Check that the diff against the backup holds only those 55 lines and that CRLF is kept.
- Result 2026-12-05 15:47 (measured): Adam gave the go; no "checks done" message came from the conversion session, and none of the three open MFU sessions was busy. 41 tests OK before and after. Backup: `mfu_before_lights/` (14 files). Manifest: `manifest_mfu_lights.json`. `--check` after: "all at target". Diff against the backup: 110 changed lines, all `research_cost`; bytes +55; CRLF count 22887 before and after; 55 lines at 1.925, 128 at 3.85. Step 5.9 stays open.
- [ ] **Step 5.9: Tell the other session**, on Adam's yes, that 14 of its files changed, so it refreshes its undo copies.
- Undo of the light run: `--revert --manifest .../manifest_mfu_lights.json`, while nobody has edited the 14 files since. If it refuses, a forward run with `LIGHT_HULL_COST = "3.85"` puts the lights back. That route needs a one-line tool edit, which nobody has reviewed yet.

---

Production security: this plan edits mod text files only. It uses no secrets, no network, no new dependency and no software install.

Estimate: 5 tasks, about 450 lines of Python and 24 tests, 386 edited lines in 15 files plus 55 light-hull lines in 14 files, no game run by me. Built size: 634 lines of tool, 1068 lines of tests, 41 tests (the final fix wave added hash re-checks before each write, manifest keeping after a failed restore, and eleven tests; Task 5 added six).

## Appendix A. Definitions (alphabetical)

- **Ahead bonus**: a research bonus that removes years from the ahead-of-time penalty.
- **Ahead-of-time penalty**: the slowdown for researching an item before its year. It is +400% per year early here.
- **Gun tech**: a research item that unlocks a tank gun module, such as `small_gun` or `rocket`.
- **Hull**: the tank body research item that unlocks a chassis in the tank designer.
- **Light hull**: a hull whose name has `light` as a word, such as `ger_1936_light_tank_chassis` (55 hulls).
- **Manifest**: a file that records the old bytes and hashes of every file the script changed.
- **On-time length**: the days a research item takes when started on 1 January of its own year.
- **Pre-shift value**: the `start_year` a hull had before commit `595a6729d`.
- **Rusher**: a player who starts research before the item's year.
- **Shift**: the change that added one year to every hull's `start_year` on 2026-11-24.
- **Span**: the start and end byte offsets of a number inside a file's bytes, end exclusive.

## Appendix B. Acronyms

- **AI**: artificial intelligence, here the computer players.
- **CRLF**: carriage return and line feed, the Windows line end.
- **LF**: line feed, the Unix line end.
- **MFU**: the MFU-Updated mod in this repository.
- **SHA-256**: a hash that detects any change in a file.

## Follow-up 2026-12-05: Route A builds (Adam chose A)

- 2026-12-05 15:47: light hulls at 1.925 applied (Task 5 above).
- 2026-12-05: hull `start_year` restored to pre-shift + 1 on all 183 hulls (amphibious included) with `hull_research.py --year-offset 1`. Backup `mfu_before_years`, manifest `manifest_mfu_years.json`. 46 tests OK.
- 2026-12-05: `tools/tank_bonus_cut/bonus_cut.py` gave 156 tank, module and gun bonus blocks `ahead_reduction = 1.6 x bonus` (144 inserted, 12 overwritten, 3 huge bonuses and 10 mixed blocks left alone). Backup `tank_bonus_cut/mfu_before`, manifest `manifest_mfu_cut.json`. 19 tests OK.
- 2026-12-05: `tools/tank_turret_cap/turret_cap.py` capped the improved three-man turret at the Medium High-Velocity Cannon for all five countries (67 edits in 4 files). Backup `tank_turret_cap/mfu_before`, manifest `manifest_mfu_turret.json`. 7 tests OK.
- 2026-12-05: light hulls moved back to their name year (Adam: "make all light tanks their intended year tech unlike all other tanks"). `hull_research.py --year-offset 1 --light-year-offset 0` changed 55 start_year lines in 14 files; cost lines unchanged (55 at 1.925, 128 at 3.85). Backup `mfu_before_light_years`, manifest `manifest_mfu_light_years.json`. 50 tests OK. End-state check: `--year-offset 1 --light-year-offset 0 --check`.
- 2026-12-05: Smoothbore back on the improved three-man turret (Adam answered A). `turret_cap.py` now moves only `tank_high_velocity_cannon_3` to the late class and lists `medium_smoothbore_cannon` under RESTORED_GUNS; one edit in `00_tank_modules.txt` (category line 4166, bytes -5). Backup `tank_turret_cap/mfu_before_smoothbore`, manifest `manifest_mfu_smoothbore.json`. 9 turret tests OK.
- 2026-12-05: doctrine milestone tooltips now state the cut (Adam: "update the doctrine tooltips"). Four keys in `localisation/english/tooltips_l_english.yml` (lines 66, 68, 70, 3221), 8 text replacements: "Research bonus for X" became "Research bonus and 1.2 years of ahead of time penalty reduction for X" (75% lines: Armor Technology, Tank Upgrades) and "... 0.8 years ..." (50% lines: Tank Technology, Tank Guns). Backup and undo script in `hoi4-mod-backups/doctrine_tooltips` (`doctrine_tooltip_edit.py MOD_ROOT --revert`). Independent of the manifest chain.
- 2026-12-05: combined-arms research rewards added (Adam: 1x 100% tank and 1x 100% tank-upgrade bonus, each with its 1.6-year cut). Tier I: minors only, when both Spirit of Infantry and Armor tracks finish. Tier II: minors and majors, when both Armor and Infantry Tactics finish. Four `add_tech_bonus` blocks in `MFU_award_tier1_combined_arms_idea` and `MFU_award_tier2_combined_arms_idea` (`MFU_doctrine_milestone_effects.txt`), once per country by flags `MFU_tier1_combined_research_awarded` and `MFU_tier2_combined_research_awarded`; four bonus names in `ideas_l_english.yml`; seven milestone tooltips in `tooltips_l_english.yml`. Backup and undo script in `hoi4-mod-backups/combined_arms_research` (`--revert`). `bonus_cut.py` check still reads all at target (160 blocks).
- 2026-12-05: the cut came off again on every tank bonus except the doctrine rewards (Adam: "revert the a year ahead penalty on everything but the doctrine rewards"). 146 blocks in 41 files: 134 `ahead_reduction` lines removed, 12 old values put back, byte for byte the pre-cut blocks. The 8 land-doctrine blocks (1.2) and 2 milestone blocks (0.8) keep their cut, and so do the 4 combined-arms blocks (1.6). Hull cost, the +1 year, light hulls at the name year, the turret cap and the gun costs stay. Tool and before-copies: `hoi4-mod-backups/tank_uncut/` (`tank_uncut.py`, `before/`, `manifest_uncut.json`). Undo: `bonus_cut.py --revert --manifest manifest_uncut.json`. The old `manifest_mfu_cut.json` no longer matches the files. The live-tree test in `test_bonus_cut.py` now checks that the two doctrine files hold the cut.
- 2026-12-05: new hull year rule (Adam: "every 44 or more advanced tank gets their intended year", the 3 mismatched hulls get name year + 1, "also keep amphibious 1938"). `hull_research.py` gained `--late-from 1944` and `--keep-year amphibious:1938`. Target: lights = name year; other hulls = name year + 1 up to 1943 and name year from 1944; amphibious by their old year (1936 -> 1937, 1938 stays 1938). 35 `start_year` lines in 14 files, bytes +0: 27 hulls named 1944 or 1945 one year earlier (16 and 11), `slo_1939_medium_tank_chassis` 1939 -> 1940, 7 amphibious 1939 -> 1938. `can_1945_heavy_tank_chassis` and `pol_1945_heavy_tank_chassis` stay at 1945. End-state check: `--year-offset 1 --light-year-offset 0 --late-from 1944 --keep-year amphibious:1938 --check` prints "all at target". Backup `tank_hull_research/mfu_before_late_years`, manifest `manifest_mfu_late_years.json`. 68 tests OK. An own-parser check of all 183 hulls found 0 mismatches, and a code review's three gaps (name-year distance guard, silent keep-year typo, late-from range) were fixed with tests.
- 2026-12-05: doctrine cuts trimmed (Adam: "remove the ahead of time penalty bonuses everywhere in doctrine too except" three combined-arms rewards). The 8 land-doctrine 75% blocks lost `ahead_reduction = 1.2`, and the 2 blocks in `MFU_grant_tier1_infantry_research` lost `ahead_reduction = 0.8`. Combined-arms cuts now: tier I minors 1 (was 1.6); tier II majors 1 and tier II minors 1.5 (was 1.6 for both), split by an if / else on `MFU_is_combined_arms_major` inside `MFU_award_tier2_combined_arms_idea`. In `tooltips_l_english.yml` the 8 earlier replacements went back to plain "Research bonus for X", and the 7 combined-arms lines state 1 year or 1.5 years. Backup, script and manifest in `hoi4-mod-backups/doctrine_cut_trim/` (`doctrine_cut_trim.py`, `before/`, `manifest_trim.json`). Undo (corrected 2026-12-06, because the whole-file manifest `manifest_trim.json` now refuses: another session edited the tooltips file): in `hoi4-mod-backups/doctrine_cut_trim/` run `nomio_tips.py MOD_ROOT --revert`, then `tips_undo.py MOD_ROOT --revert`, then `bonus_cut.py --revert --manifest manifest_trim_code.json`; this all goes FIRST. The live-tree test in `test_bonus_cut.py` now expects the six combined-arms cuts only (1, 1, 1, 1, 1.5, 1.5). 19 tests OK.
- 2026-12-06: two tooltip keys the combined-arms edit had missed now show the Tier II research reward (the independent review found them): `doctrine_milestone_eng_no_mio_tt` (ENG) and `doctrine_milestone_engitajap_no_mio_tt` (ITA, JAP), used in the third and fourth land doctrine trees. Two lines each, word for word as in the seven fixed keys: 100% research bonus with 1 year of cut for Armor Technology and Tank Upgrades. Script `hoi4-mod-backups/doctrine_cut_trim/nomio_tips.py` (`--check`, `--apply BACKUP`, `--revert`), backup `before_nomio/`. Only lines 3224 and 3226 changed.
- 2026-12-06: Adam ordered a return to the Hearts of Oak 2 setup ("revert the base cost changes and all the extra bonuses in doctrines ... basically like in hearts of oak 2 except keep the 44-46 hulls and amphibious hull not being +1 year but also make all hulls cost 2 and lights cost 1"), then answered two questions: lights keep their name year and cost 1.5 ("keep name year and cost 1,5"); guns "do 0,8 for automatic and rockets and 1,5 for all others". Done in four steps.
- Hull costs: `hull_research.py` gained `--hull-cost`, `--light-hull-cost` and `--gun-costs AUTO:OTHER`; the read-back check now compares against each edit's own target. 128 non-light hulls 3.85 -> 2, 55 lights 1.925 -> 1.5, 7 automatic guns and rockets 1 -> 0.8, 17 other guns 2 -> 1.5. 207 lines in 15 files, bytes -446, years unchanged. End-state check: `--year-offset 1 --light-year-offset 0 --late-from 1944 --keep-year amphibious:1938 --hull-cost 2 --light-hull-cost 1.5 --gun-costs 0.8:1.5 --check` prints "all at target". Backup `tank_hull_research/mfu_before_costs`, manifest `manifest_mfu_costs.json`. 76 hull tests OK; the real-tree test now pins 2, 1.5 and the gun costs.
- Doctrine research rewards: the combined-arms rewards are gone (two research blocks in the milestone effects, four names in `ideas_l_english.yml`, combined-arms lines in 9 tooltip keys). The effects file now equals the Hearts of Oak 2 file and the 9 tooltip lines equal theirs (measured). Script, before-copies and undo in `hoi4-mod-backups/combined_arms_research/` (`combined_arms_remove.py`, `before_remove/`). The live-tree test in `test_bonus_cut.py` now expects no cut and no combined-arms name in the two doctrine files. 19 tests OK.
- Tier I mastery: the 16 `mastery = 60` lines are removed with `tier1_mastery_edit.py --revert`; the four subdoctrine files equal the committed version again.
- 2026-12-06: the turret cap is gone (Adam: the 1940 improved turret "cant hold medium high velo", "if it cant be made that all medium guns stay under one category then just revert this change and let that turret hold all medium armaments"). A cap needs a second gun class, so the answer is the revert. `turret_cap.py --remove --apply --manifest M` works by words, because the old manifests refuse (later work edited three of the four files): it deleted the 65 `tank_medium_main_armament_late` words from the gun lists and moved `tank_high_velocity_cannon_3` back to `tank_medium_main_armament`. 66 edits in 4 files, bytes -2441 (the cap's +2446 and the Smoothbore step's -5, undone). The lines that name the class equal the pre-cap backup in all four files. Backup `tank_turret_cap/mfu_before_remove`, manifest `manifest_mfu_turret_remove.json`. 17 turret tests OK (8 new).
- Undo order, newest first: turret removal manifest (`turret_cap.py --revert --manifest manifest_mfu_turret_remove.json`), costs manifest, combined-arms removal (`combined_arms_remove.py --revert`), the trim undo (nomio_tips, tips_undo, manifest_trim_code), late-years manifest, uncut manifest (puts the cut back), smoothbore manifest, light-years manifest, turret manifest, years manifest, lights manifest, conversion revert, `manifest_mfu.json`. The tier I mastery edit is independent (`tier1_mastery_edit.py --apply` puts 60 back).
- Owed: the in-game checks listed in the memory note; commit only when Adam asks.
