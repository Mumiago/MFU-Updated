# MFU Battle Line shipyards · 22 December 2026

**Choose heavy attack against old, lightly protected battleships. Choose piercing once their armor catches up to your guns.** The 1942 Armor IV research can be used on pre-dreadnoughts, BB I–IV and modern battleships. The super-heavy hull keeps its own armor. A belt upgrade on an existing ship still requires a refit.

[Early battleship calculations](MFU-Early-BB-2026-12-22.csv) · [National MIO comparisons](MFU-Battle-Line-2026-12-22.csv) · [Surface fleet balance](MFU-Naval-Balance-2026-12-22.md)

## Generic Battle Line tree

[Preview the four Battle Line layouts](MFU-Battle-Line-Layout.html) and hover over any trait to see its bonuses.

Sixteen selectable traits fit in four rows. Primary Battery Layout sits at the top. Hull Form Trials and Cruiser Battery Layout start one row lower, at the outer edges. All three are independent starting choices. The player can choose protection before the gun upgrade, and a cruiser program can advance without purchasing battleship traits.

| Step | Hull Protection | Gunnery and Support | Cruisers |
|---|---|---|---|
| Entry | Hull Form Trials | Primary Battery Layout | Cruiser Battery Layout |
| Choose one per branch | External Armor Belt, Internal Armor Belt or Watertight Compartments | Super Heavy Shells, High Velocity Guns or Secondary Fire Control | Rapid-Fire Mounts or Cruiser Armor-Piercing Shells |
| Follow-up | National perks where applicable | Combat Information Center | Cruiser Armor Scheme |
| Choose one support perk | | Anti-Air Directors, Damage Control Crews or Close Defense Batteries | |

**Heavy hulls** include BBs, BCs and SHBBs. All 27 combinations of protection, ammunition and support are reachable. The generic shipyard needs six points to take one full heavy-hull combination. Its starting research, production and reliability modifiers remain in place.

| Trait | Equipment effects |
|---|---|
| Hull Form Trials | +2.5% speed and +5% range |
| External Armor Belt | +5% armor and +5% speed on all eligible hulls. Heavy hulls also get −3% production cost |
| Internal Armor Belt | +12.5% armor, +8% HP, +4% production cost and +5% fuel use |
| Watertight Compartments | +5% armor, +5% HP and +8% torpedo damage reduction modifier |
| Primary Battery Layout | +5% heavy attack |
| Super Heavy Shells | +7% heavy attack |
| High Velocity Guns | +10% heavy piercing |
| Secondary Fire Control | +20% light attack and +5% light piercing |
| Combat Information Center | +5% reliability, offsetting the starting penalty on heavy hulls |
| Anti-Air Directors | +15% AA |
| Damage Control Crews | +10% reliability and −15% enemy torpedo critical chance modifier |
| Close Defense Batteries | +10% light attack |

**Cruisers** get +5% light attack at entry. Rapid-Fire Mounts adds +10% light attack. The alternative adds +10% light piercing. Both routes lead to +7.5% armor and +5% HP. Cruisers and heavy hulls share Hull Form Trials and one protection choice. Cruiser Armor Scheme still stacks with that choice. Gunnery and support in the middle remain exclusive to heavy hulls. National follow-ups keep their existing restrictions.

**External Armor Belt** automatically grants a hidden heavy-hull production bonus. This takes no additional selectable point. The engine counts the hidden trait in yard size. MFU credits the extra 800 funds per size step, scaled by the yard's size requirement modifier. Banked levels are settled one per day. Existing saves with External selected are checked on the first daily tick. The visible size and size-dependent unlocks can still be one level ahead. The funding and migration behavior need in-game confirmation.

See the [damage and return fire audit](MFU-Naval-Damage-2026-12-22.md) for updated matchups with the shared branch.

## National shipyards

| Yard | Traits | Differences from the generic tree |
|---|---:|---|
| Cammell Laird | 18 | Flared Bow reduces the weather penalty by 10%. Super Charges follows any support pick and adds +2.5% heavy attack, +2.5% heavy piercing and +5% light piercing on heavy hulls. |
| Norfolk | 21 | Internal gives +10.5% armor. Fast Battleship Trials grants +5% range and opens two propulsion options after the US fast battleship focus. After choosing AA or close defense, the corresponding specialist adds another 10% to that stat. |
| Kure | 19 | Bulbous Bow gives +5% speed. The focus-gated Reinforced Citadel adds +2.5% armor, +1% IC and −5% enemy torpedo critical chance at +5% resource need. Combined with Internal, armor reaches +15%. Cruiser Compartment Layout now follows cruiser armor and keeps its own focus gate. |

Norfolk and Kure receive +8% attack or +12.5% piercing in the main battery choice and +15% cruiser piercing in the cruiser choice. Their internal belts cost 5% more production resources in place of extra fuel. The US turbine upgrade gives +10% speed at +5% IC and +10% resource need. Lengthened Waterline gives +5% speed with no extra IC. Both cost 3% reliability. Britain's and America's longest routes finish in row five.

## BB I and BB II

Both ships carry three main batteries of their own tier. BB I carries two ordinary secondaries and BB II carries one regular and one heavy secondary. The attacker has the generic Primary Battery Layout and the indicated gun choice. The target has no MIO. Each percentage compares that gun choice to Primary Battery Layout alone. The exchange columns show the attacking fleet's share of enemy HP removed per day divided by its own share lost, assuming equal production cost. Values above 1 favor the attacker.

| Attacker | Target and belt | Attack gain | Piercing gain | Attack exchange | Piercing exchange |
|---|---|---:|---:|---:|---:|
| BB I | BB II, Armor I | +6.6% | **+13.9%** | 0.88× | 0.94× |
| BB I | BB II, Armor II | +6.6% | **+15.8%** | 0.83× | 0.90× |
| BB I | BB II, Armor III | +6.6% | **+18.9%** | 0.61× | 0.68× |
| BB I | BB II, Armor IV | +6.6% | **+19.9%** | 0.51× | 0.57× |
| BB II | BB I, Armor I | **+6.6%** | +4.5% | 1.52× | 1.49× |
| BB II | BB I, Armor II | +6.6% | **+9.5%** | 1.45× | 1.49× |
| BB II | BB I, Armor III | +6.6% | **+19.4%** | 0.97× | 1.09× |
| BB II | BB I, Armor IV | +6.6% | **+18.6%** | 0.82× | 0.91× |

BB I starts with 64.8 piercing and reaches 71.28. That clears Armor II's 70, while Armor III and IV still reduce damage. BB II starts with 73.8 and reaches 81.18. Against the 67 armor of stock BB I, the gun already clears the 1.10 damage threshold. Against 70 armor it starts in a lower band, giving the piercing upgrade more room to help.

The armor choice itself can reverse this result. Even the external belt perk takes BB I's starting armor to 70.35. When both ships buy the external belt, BB II gains 12.1% from piercing against that ship and 6.6% from attack. With both ships using Internal, piercing gives BB I +22.3% against BB II with Armor II.

An early hull with upgraded modules also gets more out of its own guns. In MFU, the Armor III and IV modules double the main battery's base piercing, while I and II multiply it by 1.8. With Armor III, BB I therefore has 72 piercing before MIO bonuses. Against a standard BB II with no MIO, that ship trades at 1.29× with attack and 1.32× with piercing. The comparison uses new-build cost and excludes the cost of upgrading an existing hull.

## How the protection choice performs

In the 88 generic and national gun comparisons, Internal beats External in 55 cases. The previous version favored Internal in all 88. That two-way comparison leaves out Watertight Compartments. The following generic BB III uses Primary Battery Layout, Hull Form Trials and one protection perk. BB and SHBB columns measure the BB's advantage. The last column measures the torpedo DD's advantage against a BB fitted with bulges.

| Protection | BB vs BB III | BB vs five-gun SHBB with bulges | Torpedo DD vs bulged BB |
|---|---:|---:|---:|
| External | 1.17× | **0.373×** | 4.93× |
| Internal | **1.25×** | 0.354× | 5.38× |
| Watertight Compartments | 1.16× | 0.369× | **4.17×** |

When all three options compete, External leads against 16 of the 52 tier III targets for a mixed BB III. All 16 are super-heavy variants. It leads by just 1.2% over Watertight in those fights. The same perk leads in 40 of the 52 cases on a mixed BC III. The benchmarks count each loadout separately, so a group with more designs gets more weight. These counts describe the sample, not the likelihood of winning a naval battle.

Compartment protection is modeled as an 8% relative increase to the existing torpedo protection stat. The exact stacking with bulges still needs an in-game check. The model covers exposed ships at equal positioning, without critical rolls, aircraft, weather or retreats. It measures opening exchange rates, so it cannot rank AA or damage-control choices in actual mixed fleets.

The national comparison uses External and Primary Battery Layout as the baseline, including Hull Form Trials. The British calculation holds Super Charges and its support prerequisites constant to isolate the two gun choices. The British baseline without a gun choice is hypothetical.

Run `python tools/naval_balance/check_matchups.py --check --early early.csv --mio battle-line.csv` in the mod root to reproduce the tables and test all four trees. The checks assume national focus conditions have been fulfilled. The game has not been launched for this pass.
