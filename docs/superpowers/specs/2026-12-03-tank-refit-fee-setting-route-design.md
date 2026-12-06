# Tank refit fee: the setting route (design, draft for Adam)

**Purpose.** This design sets every tank refit's base fee with one game setting, instead of copied parts.
**Applies to.** The MFU-Updated mod only. Claude builds; Adam approves and tests.
**Relies on.**
- The refit discount spec and plan of 2026-12-01 (`tank-conversion-discount`).
- The build log (`.superpowers/sdd/2026-12-01-tank-conversion-discount/progress.md`).
- The static study of the game's refit price (`research_2026-12-02/full_result.json`).
**Replaces.** If approved, this replaces the gun-layer removal design (`2026-12-03-tank-gun-layer-removal-design.md`).
It also replaces the D1, D2 and D3 parts of the joint fee spec (`2026-12-03-tank-refit-core-fees-spaa-design.md`).
**Status.** Draft. Nothing in chapter 4 is built. The live test in chapter 2 decides whether the route works at all.
**Status 2026-12-04.** The live test failed: the game floors the land setting at 0 (see 2.16–2.21).

## 1. What Adam asked for

1.1 Refits shall go from plain tanks to support tanks, with no visible gun copies (Adam, 2026-12-03).
1.2 No refit fee shall be a flat 100 IC, except a change of armour type.
1.3 A change of armour type shall cost 100 IC and show a red "do not refit" line.
1.4 A swap of any other core part shall pay the old part's full price as a removal fee, plus the new part's full price.
1.5 Rule 1.4 covers turret, main gun, suspension, armour sloping and engine. Armour type and radio have their own rules (1.3, 1.7).
1.6 Each part under rule 1.4 shall show a line saying a swap pays the full removal cost.
1.7 A radio swap shall pay the base fee plus the new radio's price only.
1.8 A refit to an open-top anti-air tank shall cost the same as a turreted anti-air refit that keeps the turret.
1.9 A refit that changes turret size shall cost much more: it pays the whole new turret on top.
1.10 Every conversion bonus in the mod shall be removed (done 2026-12-03, see 4.1).
1.11 What the AI does with refits does not matter (Adam: "doesnt matter").

## 2. The setting

2.1 Every tank refit pays a base fee: the hull price times a factor.
2.2 The game will work out that factor as `BASE_LAND_EQUIPMENT_CONVERSION_IC_COST_FACTOR` minus the refit speed.
2.3 The refit speed is the global speed setting (`CONVERSION_SPEED_BONUS`, −2.2) plus country and design-company bonuses.
2.4 The game will never let the factor drop below 0.
2.5 Today the land setting is 0.0, so the factor is 0 − (−2.2) = 2.2.
2.6 So today every tank refit pays 2.2 × the hull price, before any part costs.
2.7 With the land setting at −1.7, the factor becomes −1.7 + 2.2 = 0.5.
2.8 Every tank refit would then pay half the hull price as its base fee.
2.8.1 The game will scale the base fee and new-part prices by (1 + the new design's cost percent).
2.8.2 Example: the Tiger's ergonomics part adds 2%, so its base fee is 0.5 × 26.8 × 1.02 = 13.67.
2.8.3 Removal fees are never scaled (worked out, calculator).
2.9 The land setting is used only in the land price term of the game's code (worked out, static study).
2.10 Ships use a separate naval setting; planes have no refit button (Adam's screen).
2.11 In the mod's equipment files, the only refit-enabled land equipment is tanks (measured, `is_convertable` search).
2.12 Unknown: whether the game accepts a negative value. Adam's live test in 2.13 decides this.
2.13 Live test: new game, premade Tiger, no design company. Change only radio 1 to radio 2.
2.14 The designer's "Conversion Cost" will read 14.69 if the setting works and 61.16 if it is ignored.
2.15 The test setting is live now, on top of the old package (see 4.2).
2.16 Result 2026-12-04: the setting does NOT work. No premade Tiger exists, so Adam used the premade Panzer II Ausf.a.
2.17 Removing its radio showed Conversion Cost 9.90 = 2.2 × hull 4.50, the "ignored" price (Adam's screen, measured).
2.18 Cause (measured, error.log): "Value -1.7000 is too small; clamping to minimum value 0.0000."
2.19 The game floors this setting at 0 when it loads, so 2.7 and 2.8 cannot happen. The test value is reverted to 0.0.
2.20 The 2.2 part of the factor comes from `CONVERSION_SPEED_BONUS` (−2.2). The exe holds no range warning for it (not found in the string list).
2.21 Open for Adam: test `CONVERSION_SPEED_BONUS` = −0.5, which would give the same 0.5 factor, or drop the setting route.
2.22 Adam chose the test ("test speed"). The speed setting is −0.5 in the game files now; the land setting stays 0.0.
2.23 Live test: the Panzer II radio removal reads 2.25 if the setting works and 9.90 if it is ignored.
2.24 Result 2026-12-04: the speed setting works (Adam's screen). The route uses it in place of the land setting.
2.25 Ship refit prices did not change (Adam's screen), so ships do not read the speed setting.
2.26 Warning: with the old package still installed, its discount entries exceed the 0.5 fee. Some support-tank refits then cost 0 and print.
2.27 Example (worked out): Panzer II Ausf.a → light tank destroyer refits for 0.00; the new destroyer costs 15.80, the tank 13.30.

## 3. Expected prices (calculator, clean data, worked out)

3.1 These prices come from `fee_route.py` on the clean data set (`before.json`).
3.2 "Clean game" means no mod package: fee 2.2 and the clean game's own conversion entries.
3.3 "Setting route" means fee 0.5 plus the rules of chapter 1, with free turret-to-housing entries (4.10).

| Refit | Clean game | Setting route | New target tank |
|---|---|---|---|
| Tiger: heavy cannon → heavy cannon II | 69.32 | 28.33 | 58.70 |
| Tiger: casemate destroyer, gun kept | 64.22 | 13.67 (old package: 13.73) | 53.60 |
| Tiger: turreted anti-air, same turret | 62.69 | 22.72 | 53.09 |
| Tiger: open-top anti-air | 66.77 | 22.72 | 49.52 |
| Tiger: three-man → four-man turret | 68.81 | 29.84 | 58.19 |
| Tiger: radio 1 → radio 2 | 61.16 | 14.69 | 57.68 |
| Tiger: petrol → diesel engine | 63.20 | 20.73 | 56.15 |
| Tiger: welded → cast armour | 65.86 | 117.11 | 59.97 |
| Panzer III 1940: small cannon II → high-velocity cannon | 29.30 | 11.25 | 28.25 |
| Panzer III 1940: casemate assault gun, small cannon II kept | 27.80 | 5.75 (old package: 5.8) | 24.75 |
| Panzer III 1940: anti-air, same turret | 28.80 | 10.75 | 27.75 |
| Panzer III 1940: open-top anti-air | 31.30 | 10.75 | 24.75 |
| Panzer III 1940: radio 1 → radio 2 | 26.30 | 6.75 | 28.25 |

3.4 Under a literal reading of rule 1.4, housing refits would also pay the old turret and the housing (see 8.1).
3.4.1 Tiger casemate, gun kept: 25.25 instead of 13.67 (worked out by the independent check).
3.4.2 Panzer III 1940 casemate assault gun, gun kept: 13.75 instead of 5.75.

## 4. What the build changes

4.1 Done 2026-12-03 (uncommitted): every active conversion bonus was removed from 4 files.
4.1.1 The German dynamic modifiers lost 4 conversion-speed lines.
4.1.2 The French and Yugoslav conversion spirits lost their bonus.
4.1.3 The generic tank design company lost its two +0.15 conversion-speed traits.
4.2 Done 2026-12-03 for the test only: the land setting is −1.7 (`00_defines.lua:804`).
4.3 To build: undo the M3 Lee hand edit, then revert the whole old package with its own tool.
4.4 To build: keep the land setting at −1.7.
4.5 To build: give every core part a removal fee equal to its own price.
4.6 To build: remove the 32 conversion entries that core parts carry in clean data.
4.7 Reason for 4.6: those entries make a swap cheaper than rule 1.4 allows (my reading; Adam may overrule).
4.8 To build: give the 3 armour types a removal fee of 100 and a red "do not refit" line.
4.9 To build: keep radio removal at 0 (it is 0 in clean data).
4.10 To build: give the 17 casemate and open-top housings two things.
4.10.1 A removal fee equal to their own price.
4.10.2 A free conversion entry from every turreted turret category.
4.11 Reason for 4.10: a turret-to-housing refit then pays only the base fee, as the old package did.
4.11.1 This is my reading. Rule 1.8 exempts only open-top anti-air; question 8.1 asks Adam.
4.12 To build: add the "full removal cost" line to every core part's description.
4.13 To build: keep the old package's guards, unless the scan in chapter 5 shows them unneeded.
4.13.1 Secondary turrets barred on the 5 support roles (anti-tank, artillery, assault gun, anti-air, flame).
4.13.2 Compact design removal fee 1.5 (the special-part fee design raises it to 2.0).
4.13.3 The old package's riveted-armour fee of 1.5 is replaced by the armour-type fee of 100 (4.8).
4.13.4 Amphibious drive is already barred on assault guns in clean data, so it needs no build step (measured).
4.14 To build: redo the M3 Lee as a plain tank with `tank_small_cannon`, on the clean file.
4.15 The part changes touch 82 parts in 3 files (measured on clean data).
4.15.1 `00_tank_modules.txt`: 76 parts.
4.15.2 `zzz_oak_vickers_modules.txt`: 5 parts.
4.15.3 `zzz_oak_alkett_modules.txt`: 1 part.

## 5. Loophole scan

5.1 A loophole means: building tank A and refitting it to B costs less than building B.
5.2 The gain is new price of B − new price of A − refit price.
5.3 The scan searched 36 chassis shapes, which cover all 74 reachable hulls; hulls of one shape give equal results.
5.4 It searched all 49 role pairs among plain, amphibious, anti-air, anti-tank, artillery, flame and assault gun.
5.5 It allowed up to 20 engine and armour upgrade levels.
5.6 It ran six design-company cases: none, target +10% or +22%, old design −5%, −8% or −13%.
5.6.1 That case list is reused from the earlier package scan (`pkg.py`); which companies give +22% is not checked.
5.7 Self-checks:
5.7.1 The search's best value equalled the price function's value on every result (0 mismatches, measured).
5.7.2 64,000 random design pairs on the medium 1940 hull (Panzer III) never beat the search (measured).
5.7.3 With the fee layer, the search used a safe low estimate of fees; no exact price beat it (0 cases, measured).
5.7.4 An independent read of the code found no pair the search could miss (worked out, read only).
5.8 Results (measured, scan runs of 2026-12-04; scripts and results in `C:/Users/adamg/Documents/hoi4-mod-backups/tank_conversion/route_scan_2026-12-04/`):

| Setup | Worst gain, no company gap | Worst gain with a gap | Where the worst gap case sits |
|---|---|---|---|
| Rules of chapter 1 only | +0.76 IC (3 shapes) | +3.53 IC (old −13%) | light 1934, plain → amphibious |
| + old guards (4.13) | none (worst −0.11) | +2.35 IC (old −13%) | light 1934, plain → amphibious, drive + support gun |
| + guards, secondaries also barred on amphibious | none (worst −0.72) | +1.42 IC (old −13%) | light 1934, plain → plain, autoloader II + support gun |
| + guards + special-part fee layer (2026-12-02 design) | none (worst −0.72) | +1.42 IC (old −13%) | light 1934, plain → amphibious, autoloader II + drive |
| + guards + fee layer + 100 IC to add amphibious drive | none (worst −1.36) | +0.65 IC (target +22%) | light 1934, plain → casemate destroyer |

5.9 Heavy and super-heavy hulls never gain in any guarded setup.
5.10 Every leftover gain needs a design-company gap between the old and the new design.
5.11 Cause (worked out): the game scales the cost-percent surcharge by (1 + old design's percent) and skips kept upgrades.
5.11.1 On a light hull, the 0.5 base fee is too small to absorb a large percent jump.
5.12 Adam rejected the 100 IC amphibious fee (8.2) and asked for a refit that is possible but never a gain.
5.12.1 Without any amphibious fee, the worst case is +1.42 IC per light tank, with a −13% company on the old design.
5.12.2 Proposed instead: a 3 IC fee for adding amphibious drive in a refit (question 8.5).
5.12.3 Scan of every refit into amphibious tanks, all 36 shapes, 6 company cases (measured, `route_amph_fee.py`, 1,529 s):

| Drive add fee | Worst gain, safe estimate | Worst gain, exact price |
|---|---|---|
| 0 IC | +1.42 | +1.42 (8 shapes gain with −13%) |
| 2 IC | +0.10 | −0.90 |
| 3 IC | −0.56 | −0.97 |
| 4, 6 or 8 IC | −0.97 | −0.97 |

5.12.4 From 3 IC up, no refit into an amphibious tank gains, in any company case (proven by the safe estimate).
5.12.5 With that fee, the worst gain of any refit is +0.65 IC (light 1934 → casemate destroyer, +22% company on the new design).
5.12.6 Refit prices with the 3 IC fee (worked out, calculator; the old tank keeps its parts and adds the drive):

| Refit into amphibious | Old tank | New amphibious tank | Refit, no fee | Refit, 3 IC fee |
|---|---|---|---|---|
| Light 1934, 20 upgrades | 32.50 | 37.38 | 6.12 | 9.57 |
| Panzer III 1940, 20 upgrades | 33.00 | 37.95 | 10.51 | 13.96 |
5.13 Example (worked out, calculator): light 1934 tank, 20 upgrades, only amphibious drive added (+15%).
5.13.1 Same company: a new amphibious tank costs 4.88 more; the refit costs 6.12. Refit loses 1.25.
5.13.2 Old design −13%: the new tank costs 9.10 more; the refit costs 8.51. Refit gains 0.59.

## 6. Risks and unknowns

6.1 The game may reject a negative setting. The live test decides this.
6.2 Design-company cost bonuses differ between designs. A refit can then gain a little (chapter 5).
6.3 Upgrade levels kept in a refit are free. The scan includes up to 20 levels.
6.4 AI refits are not checked, by Adam's choice.
6.5 Two-step turret swap: plain → casemate → plain with another turret can skip the old turret's removal fee.
6.5.1 It saves at most about 1 IC on light 1934-1938 and medium 1934-1936 hulls (worked out by the independent check).
6.5.2 It costs two refits' time, and it is cheaper than the rule-1.4 minimum, not cheaper than a new tank.
6.6 A part's removal fee is its flat price only. The petrol-electric engine's +5% share is not in its fee.
6.6.1 This makes some refits cheaper, never a gain over a new tank (worked out by the independent check).
6.7 The scan tools may print a design with a part in the wrong special slot.
6.7.1 The maximum gain is still right: moving that part to a legal slot gives the same price (worked out).

## 7. Order of work after the test

7.1 If the test reads 61.16, Claude shall restore the define with the backup tool, and the route ends.
7.2 If the test reads 14.69, Claude shall write a short plan from chapter 4 for Adam's approval.
7.3 Undo of this turn's edits: `python -B C:/Users/adamg/Documents/hoi4-mod-backups/tank_conversion/conv_bonus_and_fee_2026-12-03/restore.py define` (or `bonuses`, or `all`).

## 8. Questions for Adam

8.1 Should every casemate and open-top refit keep the free turret-to-housing entry (4.10)?
8.1.0 Answered by Adam, 2026-12-04: "yes swap to opentop or casemate from turret is free. only turret to turret pays full dismantle cost and the new turret cost."
8.1.0.1 Open: does "free" skip the housing's own price too (my draft), or pay it? See 8.3.
8.1.1 Recommendation: yes, because cheap plain-to-support refits were the goal of the whole project.
8.1.2 Yes: Tiger casemate destroyer, gun kept, costs 13.67, as the old package did.
8.1.3 No (only open-top anti-air free): the same refit costs 25.25.
8.1.4 Either answer is a small data change in the 17 housing parts, and both can be undone.
8.2 Should adding amphibious drive in a refit cost 100 IC, with a red "do not refit" line?
8.2.0 Answered by Adam, 2026-12-04: "honestly no". No amphibious fee will be built.
8.2.1 My recommendation was yes. The 2026-12-02 fee design records Adam saying refits into amphibious tanks "should be impossible".
8.2.2 Yes: the worst leftover gain drops from +1.42 IC to +0.65 IC (chapter 5).
8.2.3 No: plain → amphibious refits can gain up to +1.42 IC per light tank, with a −13% company gap.
8.2.4 The fee needs the special-part fee layer's empty-slot stand-in. Without it, an empty slot cannot carry a fee.
8.3 Should a turret-to-housing swap skip the housing's price (fully free) or pay it?
8.3.0 Answered by Adam, 2026-12-04: "make casemate/opentop swap cost nothing". Fully free, as in 4.10.
8.3.1 Recommendation: fully free, because only that keeps rule 1.8 (open-top anti-air = keep-turret anti-air).
8.3.2 Prices (worked out, calculator, `housing_paid.py`):

| Refit | Fully free | Housing price paid |
|---|---|---|
| Tiger → casemate destroyer, gun kept | 13.67 | 17.75 |
| Tiger → open-top anti-air | 22.72 | 26.80 |
| Tiger → turreted anti-air, same turret | 22.72 | 22.72 |
| Panzer III 1940 → casemate assault gun, gun kept | 5.75 | 8.25 |
| Panzer III 1940 → open-top anti-air | 10.75 | 13.25 |
| Panzer III 1940 → turreted anti-air, same turret | 10.75 | 10.75 |

8.3.3 Paying the price also makes the two-step trick of 6.5 cost more than a direct turret swap, in the light 1934 example (worked out).
8.3.4 Either way the loophole scan stays valid: paying only raises refit prices.
8.4 Design-company lock: no game route found (static study 2026-12-02, never tested live). The leftover in 5.12 stays.
8.5 Should adding amphibious drive in a refit cost a fixed 3 IC?
8.5.1 Recommendation: yes. It is the smallest tested fee that proves no refit into an amphibious tank can gain.
8.5.2 The game will scale it by (1 + the new design's cost percent): 3.45 IC with the drive's own +15%.
8.5.3 Removing the drive (amphibious → plain) stays free. That refit cannot gain, because the new tank loses the +15%.
8.5.4 It needs the special-part fee layer's empty-slot stand-in, as in 8.2.4.
8.5.5 The drive's description would get one line: "In a refit, adding it costs about 3 IC extra." (my call).
8.5.6 Superseded 2026-12-04. Adam chose a flat-price drive instead, one copy per hull class: light 3, medium 6, heavy and super-heavy 8.5 IC (prices my call).
8.5.7 A refit charges an added part's full flat price, so no add fee is needed. The copies are applied as a separate layer (amph_flat.py in the backups folder); the route build shall undo it first and re-run it after.
8.5.8 The drive now cuts armour by 50% instead of reliability by 10%.
8.5.9 Replaced the same day (Adam): the cut is a flat armour loss per copy: light 13, medium 17, heavy 23 points.
8.5.10 Each value is half of the class's middle hull armour plus sloped plates (8), so a middle design loses about 50%.
8.5.11 A flat loss takes the same share on every armour type and tick count, if percents add up (assumed).
8.5.12 Removing the drive in a refit pays its full price (dismantle cost 3 / 6 / 8.5 IC, Adam). This only raises refit prices.
8.5.13 Amphibious tanks take any gun the hull or turret allows, as plain tanks do (Adam's play). No gun tags are needed.
8.5.14 The special-part fee layer shall give each listed part exact entries `module = amphibious_drive_light / _medium / _heavy / _super_heavy`.
8.5.15 Each such entry shall cost add(X) plus the drive's price, so a drive → listed part swap still pays the removal.
8.5.16 Scan result (2026-12-04, flat prices, worked out): with no design-company gap, no refit gains on any of 36 hulls.
8.5.17 With design-company gaps, refits into or out of amphibious tanks gain at most +0.11 IC (was +1.42 with the +15% drive).
8.5.18 Added the same day (Adam): a fourth copy for super-heavy hulls, price 8.5 IC, armour −27, removal 8.5 IC.
8.5.19 −27 is half of the super-heavy middle hull (46.2) plus sloped plates (8); shares run 42–63%.
8.5.20 Prices did not change, so the scan results in 8.5.16 and 8.5.17 still hold (worked out).

## Appendix A. Definitions (alphabetical)
- **Base fee**: the part of a refit price that depends only on the hull price.
- **Core part**: a part in a non-special slot: turret, main gun, suspension, armour type, armour sloping, engine, radio. Rule 1.4 covers five of them (1.5).
- **Housing**: a casemate or open-top turret, used by support variants.
- **Hull price**: the chassis's own build cost in IC.
- **Loophole**: a refit pair where build-then-refit costs less than building the target.
- **Removal fee**: what a refit pays to take an old part out (`dismantle_cost_ic`).

## Appendix B. Acronyms
- **AI**: artificial intelligence.
- **IC**: industrial capacity, the game's production cost unit.
