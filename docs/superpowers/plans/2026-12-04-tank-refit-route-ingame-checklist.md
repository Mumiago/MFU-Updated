# Tank refit route: live checklist

**Purpose.** This checklist lets Adam check the refit route build in the game.
**Applies to.** MFU-Updated, with the build plan of 2026-12-04 applied through Task 7.
**Relies on.** The build plan (`docs/superpowers/plans/2026-12-04-tank-refit-setting-route-build.md`) and the build ledger (`.superpowers/sdd/2026-12-01-tank-conversion-discount/progress.md`).
**Status.** Prices are worked out with the calculator on a dataset built from the final files. Nobody has run them in the game yet.

## 1. What is in the game files

| Part of the build | Built? |
|---|---|
| Speed setting −0.5 (base fee 0.5 × hull price) | Yes |
| Conversion bonuses removed | Yes |
| Tick price F=3 | Yes |
| Core-part removal fees, 100 IC armour fee, free turret → casemate and open-top swap | Yes |
| Secondary turrets barred on support roles; compact design removal 1.5 | Yes |
| M3 Lee as a plain tank; Bulgarian slot typo fixed | Yes |
| Four amphibious drive copies (light, medium, heavy, super-heavy) | Yes |
| Armored car terrain moves (other session) | Yes |
| Special-part fee layer (empty-slot stand-in, add fees on listed parts) | **No** (Task 6) |
| Old package: gun copies, housing clones, D19 tungsten cut | **Removed** |

## 2. Start

2.1 Quit the game fully. Start a new game as Germany, 1936. The files load only at launch.
2.2 Tell Claude when the main menu has loaded. Claude then reads the error log.
2.3 Pass: the log holds no new missing-part, missing-category, missing-text or "clamping" line.

## 3. Prices to read in the tank designer ("Conversion Cost")

3.1 Open the premade Panzer II Ausf.a. Production cost reads 13.30.

| Step | Conversion Cost | What it proves |
|---|---|---|
| Remove only the radio | 2.25 | Base fee 0.5 × hull 4.50 |
| Raise the armour upgrade by one level | 3.00 | Fee 2.25 + one level 0.75 |
| Radio 1 → radio 2 | 3.25 | Fee 2.25 + new radio 1.00 |
| Make a light tank destroyer: casemate turret, high-velocity cannon | 6.25 (production 15.80) | Casemate swap is free; the gun swap pays |
| Make a light anti-air tank: keep the turret, anti-air cannon | 5.25 | Reference for the next row |
| The same, but with the open-top turret | 5.25 | Open-top anti-air costs the same as turreted (rule 1.8) |
| Change welded armour to cast armour | about 103 (102.99) | 100 IC armour fee; red "do not refit" line on the armour text |

3.2 Open the premade Panzer III Ausf.A (medium 1936, production 25.19).

| Step | Conversion Cost | What it proves |
|---|---|---|
| Change the three-man turret to the two-man turret | 12.79 | Turret → turret pays the old turret in full plus the new one |
| Change the small cannon to the auto cannon | 6.24 | Gun swap pays removal 1.50 plus the new gun |
| Make an assault gun: early casemate, gun kept | 3.72 | Base fee only |

3.3 If any number differs by more than 0.02, send a screenshot. Do not guess the cause.

## 4. Text lines

4.1 Hover a main gun, a suspension, an engine and a sloping part. Each should end with: "In a refit, replacing this part costs its full price as a removal fee."
4.2 Hover a turret. It should end with: "In a refit, replacing this turret with another turret costs its full price as a removal fee."
4.3 Hover each armour type. It should show a red "Do not refit this part."
4.3.1 A second line should read "In a refit, changing the armour type costs 100 IC."
4.4 Casemate and open-top turrets show no new line (by design).

## 5. Amphibious drive copies

5.1 Open an amphibious design on a light, a medium and a heavy hull.
5.2 Each hull class should offer its own drive, all named "Amphibious Drive" (plain names since 2026-12-05). Prices 3, 6 and 8.5 IC.
5.3 For a super-heavy hull, start the France 1936 game and type `research amphibious_drive` in the console. That the console accepts this name is assumed (nobody checked).
5.4 Open a super-heavy design. It should offer "Amphibious Drive", 8.5 IC, armour −27.
5.5 Light 1936 unsloped, plain → amphibious: the armour value should fall by 13 (from 16.7 to 3.7).

## 6. Premade designs

6.1 Production cost of premade designs is unchanged, except the USA M3 Lee: 31.26 before, 30.59 now.
6.2 The M3 Lee shows a three-man turret, small cannon, hull-mounted support gun and additional machine guns.

## 7. Optional: the T-35A surcharge test

7.1 New game, Soviet Union, 1936. Premade T-35A: production 47.81.
7.2 Replace the MG turrets in special slots 2 and 3 with the Hull Mounted Support Gun. Production reads 54.64.
7.3 Conversion Cost 24.30 means the calculator's reading holds. 21.70 means the plain reading holds.
7.4 Pick design company Kharkov Diesel Factory: 27.05 or 23.80 means company traits count in refits. No change means they do not.
7.5 This test decides how large the company-gap leak really is (build plan 3.1). Result of 2026-12-04 (measured, Adam's run): 24.30, then 27.05 with Kharkov. So the calculator's surcharge reading holds, and company traits count in refits.

## Appendix A. Definitions (alphabetical)

- **Base fee**: the part of a refit price that depends only on the hull price (0.5 × hull price now).
- **Conversion Cost**: the refit price the tank designer shows for a changed design.
- **Core part**: a turret, main gun, suspension, armour sloping or engine part.
- **Production cost**: the price of building a new tank of that design.
- **Removal fee**: the price a refit pays to take a part out.

## Appendix B. Acronyms

- **IC**: industrial capacity.
- **MG**: machine gun.
