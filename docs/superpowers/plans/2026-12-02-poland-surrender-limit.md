# Poland Surrender Limit and Warsaw Hub Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** In the MFU-Updated folder, Poland capitulates at 60% lost land value even while it holds Warsaw, and the supply hub on province 13347 is gone.

**Architecture:** Three small data edits in the Clausewitz script files. A static check script (kept in the scratchpad, not the repo) proves each edit. The engine's own surrender progress does the work, so no new script logic exists.

**Tech Stack:** HOI4 script files (CRLF line endings), Python 3 check script run by path.

**Spec:** [2026-12-02-poland-surrender-limit-design.md](../specs/2026-12-02-poland-surrender-limit-design.md)

## Global Constraints

- Mod root: `C:\Users\adamg\Documents\Paradox Interactive\Hearts of Iron IV\mod\MFU-Updated`.
- Limit variable: `POL_max_surrender_limit_offset_modifier`, new start value `-0.2` (limit 0.8 - 0.2 = 0.6).
- Delete decision `POL_eight` (instant_effects.txt lines 187 to 218, 32 lines). Keep `POL_one` to `POL_seven`, `POL_nine`, `POL_ten`.
- Delete line 799 of `map/supply_nodes.txt` (`1 13347 `, 10 bytes). Keep CRLF and the trailing space on every other line.
- Do not touch railways.txt, buildings.txt, state files, tools or localisation.
- Never use `cd`. Run Python only as a script file by path (`python -I <path>`), never through a stdin pipe or heredoc.
- Edit the text files with the Edit tool or a Python script file, never through PowerShell Get-Content or Set-Content.
- Do not commit. Adam commits when he asks.
- The Edit tool must preserve CRLF. The check script proves it.

## Review Focus

- Edit tool turns CRLF into LF in a big file: the check compares bare-LF counts to the baseline.
- Deleting `POL_eight` leaves a broken brace: the check requires exactly 32 lines lost and the next decision still present.
- Another script still writes the limit variable: the check lists every file that names it.
- The spirit no longer reads the variable (typo): the check reads the `surrender_limit =` line in the dynamic modifier.
- Hub edit drops a neighbour or breaks ordering: the check keeps 402, 3544, 13288 and 13349 and the ascending order.

## Task 1: Surrender limit and Warsaw rule

**Files:**
- Modify: `history/countries/POL - Poland.txt:73`
- Modify: `common/decisions/instant_effects.txt:187-218`
- Check script: `C:\Users\adamg\AppData\Local\Temp\claude\0afd38b5edfc2fa5\d193438f-5180-4ef6-84c1-ac7680b6c6f6\scratchpad\check_poland.py` (already written)

**Interfaces:**
- Consumes: nothing.
- Produces: baseline file `C:\Users\adamg\AppData\Local\Temp\claude\0afd38b5edfc2fa5\d193438f-5180-4ef6-84c1-ac7680b6c6f6\scratchpad\poland_baseline.json`, which Task 2 also reads.

- [ ] **Step 1: Record the baseline**

Run: `python -I <scratchpad>\check_poland.py "<mod root>" baseline <scratchpad>\poland_baseline.json`
Expected: prints "baseline written" with sizes, line counts and CRLF counts for the three files.

- [ ] **Step 2: Run the limit checks and see them fail**

Run: `python -I <scratchpad>\check_poland.py "<mod root>" limit <scratchpad>\poland_baseline.json`
Expected: `FAIL limit_var_is_minus_0_2`, `FAIL no_POL_eight_block`, `FAIL instant_effects_lost_32_lines`, and `RESULT: FAILED`.

- [ ] **Step 3: Change the start value**

In `history/countries/POL - Poland.txt` line 73, change `value = 0` to `value = -0.2` in `set_variable = { var = POL_max_surrender_limit_offset_modifier value = 0 }`.

- [ ] **Step 4: Delete the decision**

In `common/decisions/instant_effects.txt`, delete the whole `POL_eight = { ... }` block (line 187 `POL_eight = {` through line 218 `}`). Line 186 closes `PAR_china_supply_bonus3` and line 219 starts `PAR_reset_ledo_road_construction = {`. Both stay.

- [ ] **Step 5: Run the limit checks and see them pass**

Run: the Step 2 command.
Expected: every line `PASS`, and `RESULT: ALL PASSED`.

## Task 2: Remove the hub on province 13347

**Files:**
- Modify: `map/supply_nodes.txt:799`

**Interfaces:**
- Consumes: `poland_baseline.json` from Task 1, Step 1.
- Produces: nothing.

- [ ] **Step 1: Run the hub checks and see them fail**

Run: `python -I <scratchpad>\check_poland.py "<mod root>" hub <scratchpad>\poland_baseline.json`
Expected: `FAIL no_13347_hub`, `FAIL line_count_812`, `FAIL size_7475`, `RESULT: FAILED`.

- [ ] **Step 2: Delete the hub line**

Delete only the line `1 13347 ` (line 799, between `1 13288 ` and `1 13349 `). The Edit tool may match it as `1 13288 \r\n1 13347 \r\n1 13349 ` replaced by `1 13288 \r\n1 13349 `. If the Edit tool cannot match the CRLF text, write a Python script file that removes the 10 bytes `31 20 31 33 33 34 37 20 0d 0a` and run it by path.

- [ ] **Step 3: Run the hub checks and see them pass**

Run: the Step 1 command.
Expected: every line `PASS`, and `RESULT: ALL PASSED`.

- [ ] **Step 4: Show the diff to Adam**

Run: `git -C "<mod root>" diff --numstat -- "history/countries/POL - Poland.txt" common/decisions/instant_effects.txt map/supply_nodes.txt`
Expected: `1 1` for the POL history file, `0 32` for instant_effects.txt, `0 1` for supply_nodes.txt.

## Out of scope

- Adam dropped the port to Hearts of Oak 2 - Updated on 2026-12-02. Nothing in that folder changes.

## Owed to Adam (live checks, not done by the plan)

- Start a NEW game, because both edits change start-of-game files.
- After launch, the error log must show no "likely crash" and no "BUILDING IGNORED" lines.
- In a German test game, watch Poland's surrender percentage on the war screen after day 28.

## Appendix A. Definitions (alphabetical)

- **Baseline file**: a JSON file of sizes and line counts taken before any edit.
- **CRLF**: the Windows line ending (carriage return, line feed).
- **Hub**: a supply hub, a province listed in `map/supply_nodes.txt`.
- **Limit variable**: the script variable that feeds Poland's surrender limit.

## Appendix B. Acronyms

- **CRLF**: carriage return and line feed.
