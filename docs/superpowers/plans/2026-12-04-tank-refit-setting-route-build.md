# Tank refit setting route: build plan

**Purpose.** This plan builds the refit setting route: a 0.5 × hull base fee and the part rules Adam chose.
**Applies to.** The MFU-Updated mod only. Claude builds; Adam approves, tests and commits.
**Relies on.**
- The route design (`docs/superpowers/specs/2026-12-03-tank-refit-fee-setting-route-design.md`), chapters 1, 4, 5 and 8.
- The special-part fee design (`docs/superpowers/specs/2026-12-02-tank-special-module-fees-design.md`), approved 2026-12-02.
- The build ledger (`.superpowers/sdd/2026-12-01-tank-conversion-discount/progress.md`), entries of 2026-12-04.
**Status.** Approved by Adam 2026-12-04, with D19 dropped. One review round: 2 MUST FIX, 9 worth it, 5 nits, all fixed here.

## 1. What the build does

1.1 The base fee comes from the speed setting: `CONVERSION_SPEED_BONUS` = −0.5, already live (Adam's test, 2026-12-04).
1.2 The land setting stays 0.0, because the game floors it at 0 (error.log, measured).
1.3 This replaces route design 4.4 ("keep the land setting at −1.7") with "keep the speed setting at −0.5".
1.4 The old package comes out. The route's part rules (design chapter 4) go in its place.
1.5 The amphibious drive copies, the special-part fees and the armored car layer go back on top.
1.6 The speed value is one number. Adam may change it later without a rebuild (open decision 3.1).

## 2. Starting state (measured 2026-12-04, from each layer's record)

| Layer, bottom to top | Files | Undo tool |
|---|---|---|
| Hull research costs | 15 tech files | stays; not part of this build |
| Old package (`tc_apply.py`) | 57 | `tc_apply.py revert` |
| M3 Lee plain tank (`m3lee_plain.py`) | 1 (NSB_USA_armor.txt) | `m3lee_plain.py undo` |
| Amphibious drive copies v3 (`amph_flat.py`) | 16 edited + 2 new | `amph_flat.py undo` |
| Armored car terrain moves (other session, `ac_tech_moves.py`) | 22 tech files | `ac_tech_moves.py MODROOT undo` |
| Conversion bonus removal | 4 | stays |
| Speed setting −0.5 (`csb.py`) | 00_defines.lua | stays |
| Tick offset F=3 | land_upgrades.txt | stays (not in the package, measured) |

2.1 17 files belong to more than one layer. So the layers above the package come off first, top down.
2.2 The reviewer checked every layer's hashes against the next layer's record. Each undo will accept the state it meets (measured).
2.3 Warning: the files now print. Panzer II Ausf.a → light tank destroyer refits for 0.00 (worked out).
2.4 Reason: the old package's discount entries were sized for the 2.2 fee. Task 3 removes them.

## Task 1 — Surcharge test, before the build (Adam, optional)

T1.1 Why now: the test needs the 0.5 fee and no special-part fees. Task 6 changes these numbers.
T1.2 Steps: new game, Soviet Union 1936. Use the premade T-35A (production 47.81).
T1.3 Replace the MG turrets in special slots 2 and 3 with the Hull Mounted Support Gun. Production reads 54.64.
T1.4 Conversion Cost 24.30 means the calculator's reading; 21.70 means the plain reading (worked out).
T1.5 Then pick design company Kharkov: 27.05 / 23.80 means traits count; no change means they do not.
T1.6 Switch to Spain (console `tag SPR`). Its Panzer II Ausf.a should read 14.63; 13.30 makes this step void.
T1.7 Remove only the radio: 2.48 means Spain's instant spirit counts in refits; 2.25 means it is ignored.
T1.8 Undo: none; nothing changes in the files.

## Task 2 — Tools first: calculator, checkers and scan scripts

T2.1 The calculator shall read the fee from the two settings: max(0, land) − speed. Today it hard-codes 2.2 (`eng.py:17`).
T2.2 The search tools shall use the four drive keys in place of `amphibious_drive` (`eng.drive_key`).
T2.3 Ruling: `gapscan.py`, `threat.py` and `pkg.py` model the old package's discount clones. Task 3 removes that package, so they stay untaught.
T2.3.1 Done 2026-12-04: `eng.py` reads the fee (`TC_DEFINES`), `search.py` and the route scan's `search_layer.py` use `drive_key`.
T2.3.2 Done: 11 new tests (`test_calc_fee.py`); the scan chain's old-data results are unchanged (light 1934: −1.36 and +0.65).
T2.4 Copy `validate.py`, `amph_reach.py` and the 2026-12-04 scan scripts out of the session scratchpad.
T2.5 Target folder: `hoi4-mod-backups/tank_conversion/route_build_2026-12-04/tools/`.
T2.6 Why first: Tasks 4–6 check prices with the calculator. It must know the 0.5 fee and the new keys.
T2.7 Check: the calculator prices today's Panzer II radio removal at 2.25 (Adam's live reading).
T2.8 Check: the tool tests in `tools/tank_conversion/tests` pass.
T2.9 Undo: none for the mod; tools only.

## Task 3 — Lift the top layers and revert the old package

T3.1 Adam's approval of this plan covers running the other session's documented undo here and its apply in Task 7.
T3.2 Steps, in order: `ac_tech_moves.py MODROOT undo`, `amph_flat.py undo`, `m3lee_plain.py undo`, `tc_apply.py revert`.
T3.3 The three hash tools refuse and write nothing if a file holds neither of their hashes.
T3.4 The armored car tool matches text instead; it refuses when its text is missing. Any refusal stops the build.
T3.5 Check: ac status 0 of 30; amph_flat 16 "not applied" and 2 "missing"; tc_apply all 57 "untouched".
T3.6 Check: the 15 hull-research files hash as that layer's after-hashes.
T3.7 Check, expected lines: `restore.py status` shows the 4 bonus files as "edited (as left)".
T3.8 It shows `00_defines.lua` as "CHANGED BY SOMEONE ELSE". That is expected: the speed test edited it later.
T3.9 `csb.py status` shows "applied | CONVERSION_SPEED_BONUS = -0.5,". The tick-offset file keeps its F=3 hash.
T3.10 Lost on purpose with the package: gun copies, housing clones, their names and icons, and AI template edits.
T3.11 Also lost: decision D19's tungsten cut on light housings. Adam dropped it on 2026-12-04 (decision 3.4).
T3.12 Undo: `tc_apply.py apply` (with guns), then m3lee, amph_flat and ac apply, in that order.

## Task 4 — Route tool: core-part fees, housings, guards, M3 Lee, typo

T4.1 New tool `tools/tank_conversion/route_apply.py`: status / preview / apply / undo, hash-guarded, re-runnable.
T4.2 It writes a manifest and byte backups to `hoi4-mod-backups/tank_conversion/route_build_2026-12-04/`.
T4.3 Part files: 00_tank_modules.txt (76 parts), zzz_oak_vickers_modules.txt (5), zzz_oak_alkett_modules.txt (1).
T4.4 Tech files: NSB_USA_armor.txt (M3 Lee) and NSB_BUL_armor.txt (typo).
T4.5 Text files: every loc file that defines a core part's description.
T4.6 That includes at least `tank_modules_l_english.yml` and `MFU_zz_998_restored_vanilla_loc_l_english.yml` (measured).
T4.7 Rules (design 4.5–4.14):

| Item | Change |
|---|---|
| Core parts (turret, main gun, suspension, sloping, engine) | removal fee = own price; "full removal cost" line |
| 32 core-part conversion entries of clean data | removed |
| 3 armour types | removal fee 100 IC; red "do not refit" line |
| Radio | removal stays 0 |
| 17 casemate and open-top housings | removal fee = own price; free entry from every turreted turret category |
| Guards | secondary turrets barred on 5 support roles; compact removal 1.5 |
| M3 Lee | plain tank: three-man turret, `tank_small_cannon`, Hull Mounted Support Gun and Additional Machineguns |
| Bulgarian typo | 3 lines `armor_bulping_slot` → `armor_sloping_slot` (Adam's yes, ledger line 385) |

T4.8 The tool shall leave the amphibious drive block untouched, so Task 5 can find it.
T4.9 Check: the validator passes (braces, BOM, CRLF) on every written file.
T4.10 Check: new-build IC and resources of all premade designs are unchanged.
T4.11 Check: calculator prices equal design chapter 3's route column (Tiger casemate 13.67, Panzer III assault gun 5.75).
T4.12 Check: tests in `tools/tank_conversion/tests` cover each rule row above.
T4.13 Undo: `route_apply.py undo`.

## Task 5 — Put the amphibious drive copies back

T5.1 Run `amph_flat.py preview DIR`, the validator and the reach check, then `amph_flat.py apply`.
T5.2 Order reason: amph_flat needs the original drive block and refuses if a drive copy key already exists.
T5.3 So it runs before Task 6, which adds drive keys to other parts.
T5.4 The reviewer ran its transforms on the clean texts in memory: all accept them (measured, nothing written).
T5.5 Check: validator PASS; 4 drive copies defined once each; every buildable hull reaches only its own copy.
T5.6 Undo: `amph_flat.py undo`.

## Task 6 — Special-part fee layer (its own design)

T6.0 Superseded 2026-12-05 by `docs/superpowers/plans/2026-12-05-tank-special-part-fee-layer.md`. Lines T6.1–T6.14 below are history.

T6.1 This task builds the 2026-12-02 fee design as written. It gets its own short task list first.
T6.2 Its live gate (fee design 13.1) runs before the generator. Adam runs it in a new game.
T6.3 Added per route design 8.5.14: each listed part gets exact entries for all four drive copies.
T6.4 Keys: `amphibious_drive_light`, `_medium`, `_heavy`, `_super_heavy`.
T6.5 Each such entry costs the part's add fee plus that drive's price (3, 6, 8.5, 8.5 IC), per 8.5.15.
T6.6 This amends fee design 13.2.7 ("Amphibious Drive unchanged") for these entries only.
T6.7 Compact design's removal fee goes from Task 4's 1.5 to 2.0 by value replacement (fee design 12.5).
T6.8 Riveted armour keeps Task 4's 100 IC fee. Route design 4.8 and 4.13.3 override fee design 3.8 (1.5).
T6.9 Re-price at fee 0.5 the fee design's checks priced at 2.2: chapter 10, 13.2.9 and 13.3.4 (Crusader).
T6.10 Check: fee design 13.2 static checks, plus one calculator check per drive copy.
T6.11 Undo: the fee layer's own undo, right after Task 7's undo. The armored car layer edits the same 13 tech files later.
T6.12 Ruling 2026-12-04 (Claude): Task 6 needs its own task list and your live gate, so it may start long after Task 5.
T6.13 Claude shall therefore run Task 7 right after Task 5, so the armored car work is back in the game meanwhile.
T6.14 When Task 6 starts, its first step lifts the armored car layer again and its last step re-applies it. Both are tested undo and apply.

## Task 7 — Put the armored car layer back

T7.1 Run `ac_tech_moves.py MODROOT dry`, then `apply`.
T7.2 Order reason: it edits text in place; the whole-file hash tools below must finish first.
T7.3 Its tooltip text stays through the build; its backups hold tech files only (measured).
T7.4 Its `before/` copies go stale after this build. Restoring them whole would undo the route.
T7.5 Claude shall add that warning to the armored car layer's memory note.
T7.6 Check: ac status 30 of 30. Undo: `ac_tech_moves.py MODROOT undo`.

## Task 8 — Loophole scan, final checks and Adam's live checklist

T8.1 Run the scans on a dataset built from the final files: no gap, five one-sided gaps, three combined gaps.
T8.2 Report the worst gains next to the earlier ones: +0.65, +3.13, +9.84, +17.84 (calculator reading).
T8.3 Static: every layer's status reads applied; validator PASS on all touched files.
T8.4 The checklist opens with a built / not-built table. It prices each item on the final dataset.
T8.5 Price checks use premade designs from the history files. The drive check needs a new design.

| Live check | Expected |
|---|---|
| error.log | no new missing-part, category, text or "clamping" lines |
| Panzer II Ausf.a, radio removed | 2.25 |
| Panzer II Ausf.a → light tank destroyer, casemate, high-velocity cannon | at least 2.50 (15.80 − 13.30); exact value from T8.4 |
| A premade tank, armour type changed | about 100 IC more; red "do not refit" line |
| Open-top anti-air vs turreted anti-air keeping the turret | the same Conversion Cost |
| A premade tank, turret swapped for another turret | pays the old turret's full price as removal |
| France 1936, console research of the drive tech, super-heavy design + drive | "(Super-Heavy)" copy, 8.5 IC, armour −27 |
| Premade designs | none in empty special slots; production cost unchanged |
| AI after about a year | England, Germany, Soviet Union, USA still build tanks |

T8.6 Undo of the whole build: Task 7, 6, 5 and 4 undos in that order, then Task 3's undo.

## 3. Open decisions for Adam (not blockers)

3.1 Fee level versus the company-gap leak: at 0.5, combined gaps gain per tank:
- +3.13 IC with a 35-point gap,
- +9.84 IC with a 55-point gap,
- +17.84 IC with the extreme stack.
3.2 Task 1 decides how big that leak really is. Changing the speed value needs no rebuild.
3.3 Trait-only refits cost 19–36% of a new tank at the 0.5 fee. Keep, or raise the fee?
3.4 Decided by Adam, 2026-12-04: drop D19. Light housings keep their normal tungsten.

## 4. Rules for the build

4.1 Claude shall not commit. Adam commits on his word.
4.2 Claude shall stop and ask Adam when any tool refuses or any check fails.
4.3 Claude shall keep other sessions' processes alone, and run Python in the background at idle priority only.

Production security: the tools make no network calls and read no secrets. They write only to the mod and backups folders, each write guarded and undoable.

Estimate:
- Tasks: 8 (Task 1 and two live gates need Adam)
- New code: one route tool with tests, calculator edits (size assumed, about 600 lines)
- Live runs by Adam: up to 3

## Appendix A. Definitions (alphabetical)

- **Base fee**: the hull-price part of every refit; 0.5 × hull with the speed setting at −0.5.
- **Combined gap**: different design-company cost percents on both the old and the new design.
- **D19**: the 2026-12-02 decision that cut tungsten by 2 on light 1934/1936 housings.
- **Housing**: a casemate or open-top part that replaces a turret on a support tank.
- **Layer**: one tool's set of edits, with its own undo.
- **Printing**: a refit whose price is below the new tank's price minus the old tank's price.
- **Removal fee**: the price a refit pays to take a part out (`dismantle_cost_ic`).
- **Surcharge reading**: how the game charges a rise in the cost percent; the calculator's and the plain reading differ.

## Appendix B. Acronyms

- **AI**: artificial intelligence (the computer players).
- **BOM**: byte order mark.
- **CRLF**: carriage return and line feed, the Windows line ending.
- **IC**: industrial capacity.
- **MG**: machine gun.
