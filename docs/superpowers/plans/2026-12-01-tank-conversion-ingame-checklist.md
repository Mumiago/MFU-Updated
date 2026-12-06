# Tank conversion discount: in-game checklist

**Purpose.** This checklist lists what Adam checks in the game after the tank conversion package was applied on 2026-12-03.
**Applies to.** Adam's test run of MFU-Updated, and Claude, which reads the error log and records the results.
**Relies on.** The spec ([2026-12-01-tank-conversion-discount-design.md](../specs/2026-12-01-tank-conversion-discount-design.md)), sections 4.1, 9.3 and 13, and the plan's Task 11 Step 7.

All prices below are worked out from the applied files with the project's calculator, unless an item says otherwise.
Report each item as pass, fail or the number you see. Screenshots help.

## 1. Setup

1.1 Adam shall restart Hearts of Iron IV and start a new game, because old saves lack the new parts.
1.2 Only MFU-Updated is enabled (measured, launcher mod list, 2026-12-03).
1.3 Germany suits chapters 2 to 4, as in the gun test.
1.4 To unlock a hull fast, type `research_on_icon_click` in the console, then click the research.
1.5 To stock old tanks, type `ae <amount> <equipment name>` in the console.
1.6 Mark the old design obsolete, so it shows as a refit source.
1.7 The table below shows what is in the game now and what is not built yet (2026-12-03).

| Part | State |
|---|---|
| Superstructure clones, gun discount copies, variant bans, riveted/compact removal fee, upgrade tick offset | Built |
| M3 Lee as a plain tank | Built |
| Special-part refit fees (add 2x, removal 1x, "None" stand-in) | Not built |
| Core-part removal fee of 100 IC (D1) and superstructure removal fee (D2) | Not built |
| Anti-air turret copies (option A with A-ext) | Not built |

1.8 So core-part and special-part refits still show today's prices, as items 3.6 to 3.8 expect.

## 2. Tank designer

2.1 Each hull lists one casemate and one open-top superstructure, not two of each.
2.2 A tank destroyer cannot take a secondary turret or the amphibious drive.
2.3 A plain tank lists each gun once. That entry is the discount copy, with the gun's normal name.
2.4 Exception: on 22 heavy and super-heavy hulls, a heavy gun can show twice with the same name.
2.5 Open the 1941 heavy hull with the four-man turret, and note what the gun list shows.
2.5.1 This twin listing is an open decision for Adam: accept it, or rename one twin.
2.6 A tank destroyer, artillery, assault gun, anti-air, flame or amphibious design lists each gun once.
2.7 In a plain tank's gun list, each gun shows its normal icon (not a "?"), name and description.
2.8 Each gun group shows its header and icon.
2.9 The four-man turret on the 1934 to 1942 heavy hulls and the 1934 super-heavy hull shows "Very Heavy Armament".
2.10 The Close Support Gun copies show no description, like the originals.
2.11 On a plain tank with the Small Cannon, "Upgrade All Modules" switches it to the Improved Small Cannon.
2.12 Each engine level adds 0.10 IC to a new tank's price, and each armor level adds 0.25 IC, as before.
2.13 The level tooltips read "0.30, -0.40 (averaged)" for engine and "0.75, -1.00 (averaged)" for armor (measured in the files).
2.14 Optional: type `tag USA`, then research "1940 Medium Tank Chassis" (`usa_1940_medium_tank_chassis`).
2.15 The premade "M3 Lee" appears as a plain tank, not a tank destroyer.
2.16 It carries the Three Man Turret, Small Cannon, Hull Mounted Support Gun and Additional Machineguns.
2.17 Its new-build price reads 30.59 IC, if no US tank cost bonus is active.

## 3. Refit prices

3.1 Read each price in the production line's "Convert from Stockpile" popup, or as "Conversion Cost" in the designer.
3.2 Keep the new design at the old tank's upgrade levels. The Panzer III Ausf.H has engine 8 and armor 6.

| No. | Old tank | New design | Refit IC | New-build IC |
|---|---|---|---|---|
| 3.3 | Panzer III Ausf.H | Tank destroyer, "Casemate", Medium High-Velocity Cannon | 11.02 | 31.42 |
| 3.4 | Panzer III Ausf.H | Tank destroyer, "Casemate", Improved Medium High-Velocity Cannon | 12.04 | 32.44 |
| 3.5 | 1940 medium hull, Improved Three Man Turret, Medium Cannon | Same tank with Improved Medium High-Velocity Cannon | 16.22 | 35.50 |
| 3.6 | Panzer III Ausf.H | Same tank, plus Hull Mounted Support Gun in the third special slot | 35.41 or 35.31 | 37.40 |
| 3.7 | Panzer III Ausf.H with Riveted Armor | Same tank with Welded Armor | 28.44 | 31.93 |
| 3.8 | Panzer III Ausf.H with Compact Design in the third special slot | Same tank, third slot empty | 28.71 | 31.93 |

3.9 Item 3.4 shows the stack ban. The old tank's gun is a discount copy, so the casemate takes the full-price original.
3.10 For item 3.5, Adam first builds and stocks the old design himself.
3.11 Item 3.6 shows which surcharge reading the game uses: 35.41 means the calculator's reading, 35.31 the plain one.
3.12 Neither reading lets a refit pay back more than it costs.
3.13 Items 3.7 and 3.8 each include the 1.50 IC removal fee.
3.14 A refit that adds 10 engine and 10 armor levels costs 10.50 IC more than the same refit at equal levels.
3.15 An own old design shows as a refit source only after it is marked obsolete.

## 4. Production lines

4.1 Tank production lines show the convert button.
4.2 A fighter line and an infantry line show no convert button.
4.3 Note what one ship line shows.

## 5. Research tooltips

5.1 Hover "Improved Small Cannon" (`small_gun2`) and "Improved Close Support Guns" (`support_gun2`).
5.2 Note whether "Enables" repeats one gun name many times; one research now unlocks up to 37 copies.
5.3 If you play Bulgaria, also hover its "1939 Medium Tank Chassis" (`bul_1939_medium_tank_chassis`).

## 6. Error log

6.1 Adam only needs to say when the new game has loaded.
6.2 Claude reads `error.log` itself.
6.3 Claude expects no missing-module line and no "equipment category is not allowed" line.
6.4 Claude expects no "Failed to find GFX_EMI_" line and no raw `_p` name.

## Appendix A. Definitions

- **Casemate**: a fixed superstructure without a turning turret, used by tank destroyers and assault guns.
- **Discount copy**: a twin of a gun with the same name and stats; refits between copies of one gun family get the discount.
- **Plain tank**: a design with a turret and the normal "Tank" role.
- **Stack ban**: the rule that one refit cannot collect both the superstructure discount and the gun discount.
- **Surcharge**: the extra refit cost when the new design's cost multipliers are higher than the old one's (spec 4.1).
- **Twin copy**: two discount copies of one gun on one hull, one from the hull and one from the turret.
- **Variant design**: a design with a special role (tank destroyer, artillery, assault gun, anti-air, flame or amphibious).

## Appendix B. Acronyms

- **IC**: industrial capacity, the production cost unit.
