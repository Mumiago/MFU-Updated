# Naval MIO redesign • proposal for MFU

> **Implemented later on 22 December.** See [the final Battle Line tree](MFU-Battle-Line-2026-12-22.md) for the actual prerequisites, national variants and updated comparisons. This document preserves the original proposal.

**Start with Battle Line shipyards.** Give the player three decisions at equal cost within each row. Choose what to shoot, what to survive and what support the fleet needs. The current patch implements the gun split and updates the existing armor perks. The replacement tree below is a design proposal only.

## What changed in the playable files

| Trait | Generic Battle Line | National variations |
|---|---|---|
| Super Heavy Shells | +7% heavy attack | Norfolk and Kure get +8% |
| High Velocity Guns | +10% heavy piercing | Norfolk and Kure get +12.5% |
| Semi-Armor-Piercing Shells | Existing +20% light attack and +5% light piercing | Existing secondary specialization retained |
| Internal Armor Belt | +12.5% armor, +8% HP, +2% IC and +5% fuel use | Norfolk gets +10.5% armor. Norfolk and Kure pay +5% production resources in place of extra fuel |
| External Armor Belt | +5% armor | Existing alternative |
| Cruiser Armor-Piercing Shells | +10% light piercing for cruisers after Secondary Battery Layout | Norfolk and Kure get +15% |
| Super Charges | Cammell Laird only | +2.5% heavy attack, +2.5% heavy piercing and +5% light piercing |

The two main-gun upgrades have no IC surcharge. They remain mutually exclusive with each other and the secondary specialization. The separate cruiser perk cannot increase BB secondary piercing. The current armor perks still cover cruisers as well as heavy hulls. The national gun comparison is in [MFU-Naval-MIO-2026-12-22.csv](MFU-Naval-MIO-2026-12-22.csv).

## Proposed Battle Line tree

Retain the yard's starting industrial and research bonuses. Move the current +5% heavy attack from Primary Battery Layout to the common entry trait for the heavy-hull branch. Each of the next three rows costs one point, with the three alternatives mutually exclusive within that row. Any choice opens the entire next row. No individual choice changes how quickly the next one unlocks. Keep cruiser bonuses on their own branch. The values in this tree replace overlapping perks, including the later free armor and HP stacks.

| Row | Choice | Effect on heavy hulls | When to pick it |
|---|---|---|---|
| 1 · Main battery | High Velocity Guns | +10% heavy piercing | Enemy BBs carry comparable or thicker belts, or the opponent has SHBBs |
| 1 · Main battery | Super Heavy Shells | +7% heavy attack | Enemy BBs carry thinner belts, or the fleet must kill BCs and CAs |
| 1 · Main battery | Secondary Fire Control | +20% light attack, +5% light piercing | A specialist ship carries heavy secondaries to fight cruisers |
| 2 · Protection | Internal Armor Belt | +12.5% armor, +8% HP, +4% IC, +5% fuel use | A line of full-sized BBs has to hold against gunfire |
| 2 · Protection | External Armor Belt | +5% armor, +5% speed, −3% IC | The fleet needs more hulls or must keep up with BCs |
| 2 · Protection | Compartmentation | +5% armor, +5% HP, +8% to existing torpedo protection | Torpedoes are reaching the battle line despite escorts |
| 3 · Fleet support | Anti-Air Directors | +15% AA | Enemy bombers threaten the capital line |
| 3 · Fleet support | Close Defense | +10% light attack | The ship needs a better answer to screens without buying more piercing |
| 3 · Fleet support | Damage Control | +5% reliability, −5% chance of receiving a torpedo critical hit | Long deployments or critical damage matter more than extra guns |

Use the same heavy-hull equipment group for the three rows, including BBs, BCs and SHBBs. Avoid further heavy attack, piercing or armor bonuses below these choices. Otherwise players can eventually buy their way out of the tradeoff. Leave the 1942 Armor IV tech independent so a BB III player can pair the belt with any design route.

### Why change the protection row?

In the current patch Internal wins every modeled gun comparison against External, including fights with CAs. In this alternative I raised Internal's IC surcharge from 2% to 4% and gave External a cost and speed advantage. Compartmentation scales existing torpedo protection, so a four-gun mixed BB III goes from 45% to 48.6% in the test. Verify how the game stacks the equipment modifier with bulges before implementing it.

| Unmodified mixed BB III facing | External | Internal | Compartmentation |
|---|---:|---:|---:|
| BB III | +11.6% | **+19.3%** | +10.2% |
| BB IV | +11.1% | **+12.0%** | +9.8% |
| BC III | +19.8% | **+27.9%** | +18.3% |
| SHBB with five guns and bulges | **+7.2%** | +1.6% | +5.9% |
| Torpedo DD III | +6.3% | −0.1% | **+12.3%** |
| Torpedo cruiser III with Armor I | +6.3% | −0.1% | **+12.3%** |

These are isolated **proposed** trait changes in equal-IC exchange over a ship with no MIO. Each column varies only the second row. IC affects the number of ships firing and the fleet HP available, so cost reductions have a strong effect. Even +12.3% leaves a mixed BB highly vulnerable to exposed torpedoes. The third row needs live tests with critical damage and aircraft.

### Example decisions

- **Fight peer BBs.** Rush Armor IV for the 1940 hull, then take High Velocity Guns, Internal Armor Belt and Damage Control. When the opponent buys the same armor, piercing pays again.
- **Hunt older capitals and BCs.** Take Super Heavy Shells, External Armor Belt and Anti-Air Directors. If the fleet can afford slower ships, Internal still gives the best direct exchange against BCs.
- **Fight an SHBB fleet on a budget.** Take High Velocity Guns and External Armor Belt. The 162-piercing SHBB already clears either belt. Use the extra production for more guns and keep screens with the line.
- **Protect carriers from cruisers and destroyers.** Take Secondary Fire Control, Compartmentation and Close Defense. Keep regular secondaries for DDs. Heavy secondaries favor cruisers and leave the ship more exposed to torpedoes.

### National variants

Keep Norfolk and Kure at their current +8% attack or +12.5% piercing in row one. Preserve Norfolk's two-point armor disadvantage on Internal, Kure's industrial identity and the US and Japanese resource tradeoff. Keep the current British Super Charges as a national follow-up during testing. The combined British piercing route already loses 6.2% against BC IV. Do not add a further automatic piercing bonus. Country-specific paths should cost the same number of trait points to reach an equivalent specialization.

## Other naval designers

| Designer | First choice to build around | Guardrail |
|---|---|---|
| Cruiser branch | DD hunting with light attack, cruiser duels with light piercing, or torpedo delivery with speed and protection | Keep the current cruiser-only piercing node. Prevent a torpedo bonus meant for CLs from multiplying the three-launcher CA's output |
| Escort | Gun DD, torpedo DD or ASW | Prioritize survivability for torpedo DDs. Their direct damage per IC is already high. Keep positioning unchanged |
| Task Force | Carrier flight operations, deck protection or escort AA | Tie aircraft perks to carriers and keep escort bonuses separate. Test with actual aircraft and engagement ranges |
| Raider | Speed and range, concealment or surface gunnery | Avoid stacking all three with low-cost production on the same raider |
| Submarine | Convoy damage, evasion or range | Test against convoys and escorted routes separately. Keep damage tuning independent of surface launchers |

Before replacing the live trees, compare complete builds at equal trait points, verify cruiser and capital scopes in the designer, check that existing national trees inherit each node once, and test a screened fleet against torpedoes and naval bombers. Use [the current balance report](MFU-Naval-Balance-2026-12-22.md) as the baseline.
