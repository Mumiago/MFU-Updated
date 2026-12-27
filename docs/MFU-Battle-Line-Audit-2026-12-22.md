# MFU Battle Line audit · 22 December 2026

> **Later change.** Battle Line now shares Hull Form Trials and its protection choice with cruisers. Only heavy hulls receive the External production discount. The comparisons below record the earlier setup. See the [updated damage audit](MFU-Naval-Damage-2026-12-22.md).

> The cruiser results below predate the visibility and cost adjustments. See the [updated armor comparison and torpedo trials](MFU-Cruiser-Armor-2026-12-22.md) for current values.

**Applied in MFU.** Battlecruiser Armor I to III lost five points of surface detection. Damage Control Crews now grants +10% reliability and a −15% enemy torpedo critical chance modifier. Cruiser Armor Scheme and all equipment restrictions remain unchanged. The [current tree](MFU-Battle-Line-Layout.html) shows the live values.

[1,896 cruiser comparisons](MFU-Cruiser-Access-2026-12-22.csv) · [Current trait values](MFU-Battle-Line-2026-12-22.md)

## Should Cruiser Armor Scheme stay?

**Keep the scheme.** If the protection branch opens to cruisers, test it first with the existing cruiser gunnery options. The previous proposal replaced the scheme to limit how far Battle Line could pull ahead of other cruiser designers. The larger 1.44× and 1.84× results below also included offensive perks. Neither is the effect of Cruiser Armor Scheme alone.

### What the scheme adds on top of a belt

Both fleets get Hull Form Trials, the same protection choice, the same guns and the same ship design. Only one fleet gets Cruiser Armor Scheme (+7.5% armor and +5% HP). Across the 1,896 cases in the linked grid, the scheme gives a median **1.17×** opening HP exchange at equal IC. The largest result is **1.29×** on a tier IV DD-gun CL with Armor IV, Rapid-Fire Mounts and External. Armor alone accounts for 1.23× there. The additional HP accounts for the rest. On tier III Armor III designs with Internal and cruiser AP, the full scheme gives 1.18× on a heavy CL and 1.19× on a heavy CA.

If both sides take the same upgrades, the mirror exchange stays even. Adding the scheme to Internal lowers opening losses by 15.2% on heavy CLs and 16.1% on heavy CAs. The larger slowdown below compares the current scheme with the full protection branch added.

### Would BCs still counter gun cruisers?

Yes in the tested configurations. Against a same-tier generic BC with Hull Form Trials, Internal, Primary Battery Layout, Super Heavy Shells, Combat Information Center and Damage Control Crews, the best stacked heavy CA achieved 0.39×. The best single-gun CA reached 0.55×. Each group covers 216 combinations across tiers II to IV, including repeated national values. Torpedo CAs remain a separate threat.

The following tier III examples use the generic cruiser AP branch throughout. Each row keeps the opponent fixed. BBs and BCs have the heavy-hull perks listed above. DDs have no MIO. Higher values favor the cruiser. Internal and External include Hull Form Trials.

| Cruiser vs opponent | Current scheme | Internal without scheme | Internal with scheme | External with scheme |
|---|---:|---:|---:|---:|
| Five-gun CA, Armor III vs BB | 0.19× | 0.16× | 0.13× | 0.19× |
| Five-gun CA, Armor III vs BC | 0.12× | 0.12× | 0.14× | 0.15× |
| One-gun CA, Armor I vs BB | 1.29× | 1.34× | 1.48× | 1.61× |
| Five-gun CL, Armor I vs BC | 0.51× | 0.46× | 0.44× | 0.54× |
| Five-gun CA, Armor III vs heavy DD | 0.94× | 0.97× | 1.04× | 1.12× |
| Five-gun CA, Armor III vs torpedo DD | 0.28× | 0.28× | 0.29× | 0.33× |

The five-gun CA's extra armor moves it out of severe BB overpenetration. BC main shells instead deal 6.5% less per hit. A five-gun CL with Armor I moves from 10.75 to 12 armor with Internal, so the BC overpenetrates less and its main shells do 47.3% more per hit. This translates to 10.9% more opening fleet HP lost to that BC after including secondaries, speed, HP and cost.

The one-gun CA stays below the 22.37 armor needed to leave the BB's lowest overpenetration multiplier at 85 piercing. It can gain protection against secondaries and DDs without a main-gun penalty. External also adds speed and lowers cost. Watch these inexpensive cruisers and the longer mirror fights first if protection is opened to cruisers.

## BB and BC damage by cruiser armor

These are tier III designs. The light CA has one heavy cruiser gun and four extra AA modules. The heavy CA has five heavy cruiser guns. The heavy CL has five light cruiser guns. The Roman numeral after each cruiser is its armor module. Each BB or BC has four heavy batteries and one each of regular and heavy secondaries.

**HP per hit** measures one successful main-battery attack before critical hits. **HP per day** measures expected opening damage from one attacker firing both gun types at one exposed target. **Fleet loss** measures the fraction of the cruiser fleet’s starting HP removed per day at equal IC. These initial rates exclude attrition during the day. The last two columns are one-way damage, with no credit for return fire.

### Current Battle Line choices

The generic BB and BC use Hull Form Trials, Internal, Primary Battery Layout, Super Heavy Shells, Combat Information Center and Damage Control Crews. Their respective heavy piercing values are 85 and 34. Cruisers use their actual three-trait AP route including Cruiser Armor Scheme.

| Cruiser and armor | Armor | BB HP per hit | BC HP per hit | BB HP per day | BC HP per day | Fleet loss to BB | Fleet loss to BC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Light CA I | 17.20 | 13.1 | 76.8 | 10.2 | 43.4 | 1.16% | 5.51% |
| Light CA II | 19.35 | 13.1 | 75.5 | 14.0 | 73.8 | 1.75% | 10.33% |
| Light CA III | 21.50 | 13.1 | 74.3 | 13.1 | 74.1 | 1.65% | 10.36% |
| Heavy CA I | 23.65 | 16.4 | 73.9 | 18.4 | 91.1 | 3.08% | 17.07% |
| Heavy CA II | 25.80 | 20.6 | 73.9 | 34.5 | 147.1 | 6.31% | 30.08% |
| Heavy CA III | 27.95 | 26.4 | 73.9 | 45.2 | 153.4 | 8.28% | 31.37% |
| Heavy CL I | 10.75 | 13.1 | 27.5 | 20.3 | 31.6 | 2.77% | 4.83% |
| Heavy CL II | 12.90 | 13.1 | 55.9 | 22.0 | 75.4 | 3.26% | 12.51% |
| Heavy CL III | 15.05 | 13.1 | 77.2 | 20.0 | 101.5 | 2.97% | 16.85% |

#### Why a BC hits the Armor II heavy CL so much harder

With the current cruiser tree, Armor I to II raises visibility from 15 to 20 and lowers speed from 27.72 to 26.93 knots. The BC hits more often and overpenetrates less. The improvement in the CL’s resistance to secondaries only offsets a small part of this.

| Heavy CL armor | BC piercing / armor | Heavy multiplier | BC main gun hit chance | Main HP per day | Secondary HP per day | Total HP per day |
|---|---:|---:|---:|---:|---:|---:|
| I | 3.16 | 0.427 | 2.62% | 17.3 | 14.4 | 31.6 |
| II | 2.64 | 0.869 | 4.86% | 65.1 | 10.3 | 75.4 |
| III | 2.26 | 1.200 | 5.07% | 93.9 | 7.6 | 101.5 |

Armor II takes 103.5% more per main hit, 138.6% more total HP damage per ship per day and 159.3% more fleet HP damage per day at equal cost than Armor I. The previous 47.3% increase compared two Armor I ships with different MIO access. In that case the hypothetical Internal route raises armor from 10.75 to 12, leaves module visibility unchanged and increases opening fleet losses to the BC by 10.9%.

The Armor I heavy CL still loses the direct exchange. With the current choices the BC removes 1.95 times the fraction of starting fleet HP it loses against Armor I, 5.50 times against Armor II and 7.40 times against Armor III. Against another heavy CL with Armor III, the opposite happens. Opening losses to that cruiser drop from 25.18% to 22.31% to 17.01% as the target moves through the armor levels.

### No MIO bonuses

Both sides keep their baseline equipment and tech.

| Cruiser and armor | Armor | BB HP per hit | BC HP per hit | BB HP per day | BC HP per day | Fleet loss to BB | Fleet loss to BC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Light CA I | 16.00 | 11.7 | 68.9 | 10.6 | 40.5 | 1.32% | 5.61% |
| Light CA II | 18.00 | 11.7 | 68.0 | 13.6 | 67.6 | 1.85% | 10.32% |
| Light CA III | 20.00 | 11.7 | 67.2 | 12.8 | 68.1 | 1.76% | 10.40% |
| Heavy CA I | 22.00 | 11.7 | 66.0 | 14.3 | 82.1 | 2.61% | 16.80% |
| Heavy CA II | 24.00 | 14.6 | 66.0 | 25.6 | 132.0 | 5.11% | 29.47% |
| Heavy CA III | 26.00 | 18.4 | 66.0 | 32.3 | 137.5 | 6.47% | 30.71% |
| Heavy CL I | 10.00 | 11.7 | 19.3 | 21.9 | 28.9 | 3.26% | 4.82% |
| Heavy CL II | 12.00 | 11.7 | 36.1 | 22.1 | 53.9 | 3.58% | 9.76% |
| Heavy CL III | 14.00 | 11.7 | 64.6 | 19.8 | 87.4 | 3.21% | 15.85% |

### Hypothetical cruiser protection branch

Cruisers add Hull Form Trials and Internal on top of Cruiser Armor Scheme. BB and BC choices stay the same as in the first table. This access is disabled in MFU.

| Cruiser and armor | Armor | BB HP per hit | BC HP per hit | BB HP per day | BC HP per day | Fleet loss to BB | Fleet loss to BC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Light CA I | 19.20 | 13.1 | 75.5 | 8.9 | 40.2 | 0.97% | 4.93% |
| Light CA II | 21.60 | 13.1 | 74.3 | 12.4 | 68.9 | 1.50% | 9.31% |
| Light CA III | 24.00 | 16.4 | 73.9 | 14.7 | 70.7 | 1.78% | 9.55% |
| Heavy CA I | 26.40 | 21.8 | 73.9 | 22.1 | 87.3 | 3.59% | 15.82% |
| Heavy CA II | 28.80 | 30.1 | 73.9 | 47.1 | 141.4 | 8.34% | 27.95% |
| Heavy CA III | 31.20 | 41.5 | 69.1 | 66.9 | 138.1 | 11.84% | 27.28% |
| Heavy CL I | 12.00 | 13.1 | 40.4 | 17.6 | 36.3 | 2.32% | 5.35% |
| Heavy CL II | 14.40 | 13.1 | 77.2 | 19.6 | 95.0 | 2.82% | 15.24% |
| Heavy CL III | 16.80 | 13.1 | 77.2 | 18.3 | 96.9 | 2.62% | 15.54% |

### Current choices with High Velocity Guns

BBs and BCs take High Velocity Guns instead of Super Heavy Shells. Heavy piercing rises to 93.5 and 37.4 respectively. Cruisers keep their current three-trait AP route.

| Cruiser and armor | Armor | BB HP per hit | BC HP per hit | BB HP per day | BC HP per day | Fleet loss to BB | Fleet loss to BC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Light CA I | 17.20 | 12.2 | 72.3 | 9.9 | 41.2 | 1.12% | 5.23% |
| Light CA II | 19.35 | 12.2 | 71.7 | 13.4 | 70.4 | 1.67% | 9.84% |
| Light CA III | 21.50 | 12.2 | 70.5 | 12.5 | 70.5 | 1.57% | 9.86% |
| Heavy CA I | 23.65 | 12.2 | 69.6 | 14.4 | 85.9 | 2.42% | 16.11% |
| Heavy CA II | 25.80 | 14.5 | 69.3 | 25.1 | 138.0 | 4.59% | 28.23% |
| Heavy CA III | 27.95 | 18.2 | 69.3 | 31.8 | 143.9 | 5.82% | 29.43% |
| Heavy CL I | 10.75 | 12.2 | 19.2 | 19.8 | 26.4 | 2.71% | 4.04% |
| Heavy CL II | 12.90 | 12.2 | 35.5 | 21.2 | 51.7 | 3.15% | 8.57% |
| Heavy CL III | 15.05 | 12.2 | 63.6 | 19.2 | 85.0 | 2.85% | 14.11% |

## What extra armor buys

The tier III tests below compare one upgraded ship design against a fleet using the **same hull, modules and current three cruiser perks**. Both fleets use Cruiser Armor-Piercing Shells. An exchange of 1.24× means the upgraded fleet removes 24% more of the opponent's starting HP than it loses, at the same total IC. A 1.00× result is even.

| Design | Current armor → stacked Internal | Add External | Add Internal | Add Watertight | Add Internal and Close Defense | Replace scheme with Internal and half Close Defense |
|---|---:|---:|---:|---:|---:|---:|
| Heavy CL, Armor III | 15.05 → 16.80 | 1.18× | **1.24×** | 1.16× | 1.36× | 1.10× |
| Heavy CA, Armor III | 27.95 → 31.20 | 1.15× | **1.22×** | 1.13× | 1.34× | 1.07× |
| Mixed CL, Armor II | 9.46 → 10.56 | 1.18× | **1.25×** | 1.16× | 1.37× | 1.11× |
| DD-gun CL, Armor I | 6.45 → 7.20 | **1.31×** | 1.27× | 1.20× | 1.39× | 1.14× |
| Torpedo cruiser, Armor III | 10.75 → 12.00 | **1.17×** | 1.10× | 1.10× | 1.14× | 1.02× |
| Three-launcher CA, Armor III | 21.50 → 24.00 | **1.19×** | 1.14× | 1.15× | 1.20× | 1.06× |

Holding every other stat fixed, the extra armor alone increases the heavy CL's mirror exchange by 24.5% and the heavy CA's by 22.7%. The complete Internal choice also changes speed, HP and cost. The stronger gun cruisers benefit more from armor than torpedo cruisers do.

**When both players upgrade**, the mirror exchange stays 1.00×. The ships simply last longer. Both heavy CL fleets lose 17.01% of starting HP per day today and 12.68% with the additional Internal branch. For heavy CAs those figures are 12.72% and 9.62%. With full Close Defense added on both sides, the losses are 13.85% and 10.51%. These are initial damage rates, before withdrawals, critical hits and declining ship counts.

Across all 1,896 rows, stacking the left branch and full Close Defense reaches **1.44×** against the current mirror. Extending Secondary Fire Control as well reaches **1.84×**. Replacing the existing armor scheme with the left branch and limiting Close Defense to +5% gives **0.95–1.16×**. These ranges compare the same gun choice on both sides. The extra perks require additional investment.

### Where armor backfires

A heavy CA III with the current cruiser tree has 27.95 armor. A BB III with 85 piercing reaches a piercing-to-armor ratio of 3.04 and a 0.486 damage multiplier. With Internal stacked on top, 31.2 armor drops the ratio to 2.72. The BB overpenetrates less and the multiplier rises to 0.763. That increases the heavy-shell multiplier by **57%**. The CA's overall equal-IC exchange against the BB falls from 0.245× to 0.165×, even after the additional HP.

A heavy CA facing a heavy CL sees the opposite. If both use their current armor-piercing branch the CA leads 3.68×. If both add Internal, the CA leads 4.62×. Armor can widen a class advantage even when both sides invest equally.

## Every mutually exclusive choice

The examples use the generic tier III yard unless specified. Each opponent in this section has no MIO. Each comparison holds the other attacker perks fixed. The 52 opponents include 16 super-heavy variants. Counts describe this sample, not the frequency of each opponent in multiplayer.

### Main guns

| Mixed BB III against | Super Heavy Shells | High Velocity Guns | Secondary Fire Control |
|---|---:|---:|---:|
| BB III | 1.12× | **1.15×** | 1.05× |
| Five-gun SHBB with bulges | 0.371× | **0.420×** | 0.348× |
| BC III | **4.24×** | 3.98× | 3.98× |
| Heavy CA III | **4.45×** | 3.40× | 4.27× |
| Light CA with Armor I | 0.90× | 0.87× | **1.02×** |
| Heavy CL III | 2.39× | 2.30× | **2.59×** |

All three have a purpose. The mixed BB has one regular and one heavy secondary. Secondary Fire Control gets more value from a ship with enough secondary firepower. On a five-gun SHBB, High Velocity Guns wins none of the 52 matchups. Its 162 base piercing already clears the heaviest test belts. Super Heavy Shells wins 39 and Secondary Fire Control wins 13. The piercing option is useful on regular BBs and BCs.

### Hull protection

| Best direct exchange in the tier III grid | External | Internal | Watertight |
|---|---:|---:|---:|
| BB | 16 | 6 | 30 |
| BC | 40 | 12 | 0 |
| Five-gun SHBB with bulges | 16 | 6 | 30 |
| Heavy CL with cruiser AP and left branch added | 39 | 13 | 0 |
| Heavy CA with cruiser AP and left branch added | 37 | 15 | 0 |

Internal is the gun-duel choice. External combines speed and lower cost, especially useful on BCs and cruisers. Watertight is the torpedo specialist on already protected hulls. Its +8% modifier is modeled as a relative change to existing protection. That gives nothing extra on a CL starting at zero. If the engine adds eight percentage points instead, a heavy CA III's exchange against torpedo DDs rises from 0.332× to 0.362× with Watertight, overtaking External at 0.334×. Verify the designer's displayed stat before tuning this branch for cruisers.

### Cruiser guns

| Attacker and target | Rapid-Fire Mounts | Cruiser AP |
|---|---:|---:|
| Mixed CL with Armor II vs gun DD | **3.54×** | 2.35× |
| Mixed CL with Armor II vs same unmodified CL | 1.37× | **1.49×** |
| Heavy CA vs heavy CL | **5.47×** | 5.00× |
| Heavy CA vs same unmodified CA | 1.37× | **1.46×** |

Rapid fire usually wins when piercing is already sufficient or increasing it would cause excessive penetration. AP wins when an additional threshold is worth more than the attack increase. Their best uses differ even on the same ship.

### Bottom support choices

- **Anti-Air Directors** helps ships individually. MFU sets the fleet AA contribution to incoming damage reduction to zero. At 5.4 AA the +15% perk reduces remaining incoming air damage by about 3.9%. At 20 AA the relative reduction is 25.9%. An AA-heavy light CA starting at 27 crosses the 30-AA cap and takes about 59% less remaining damage. Ships already at 30 get no further incoming damage reduction. Aircraft kills are outside this calculation.
- **Close Defense Batteries** helps ships whose damage comes from light attack. With Super Heavy Shells, it improves a mixed BB III's exchange by 5.9% against a gun DD, 4.0% against a heavy CL and just 0.03% against another BB. A full cruiser AP build instead gains about 9.2% in the heavy CA mirror. Norfolk's linked AA or secondary follow-up adds another 10% to the chosen stat on heavy hulls.
- **Damage Control Crews** provides +10% reliability and a separate −15% enemy torpedo critical chance modifier. It is most attractive for capital duels with little air threat, where additional light attack contributes almost nothing. The torpedo modifier affects the critical roll. Ordinary torpedo damage stays the same.

### Reliability

The modeled four-gun BB III and full battery CL and CA III start at 66.5% reliability. The yard's −5% modifier takes that to 63.18%. Combat Information Center restores 66.5% on heavy hulls. Damage Control Crews now takes the BB to 73.15%, up from 69.83% with the old perk. The five-gun SHBB starts lower at 59.5%.

For an illustrative gun hit at a 1.0 critical chance multiplier, use the [naval combat reliability model](https://stratemgames.space/en/hearts-of-iron-iv/clusters/everything-about-navy/complete-navy-guide/navy-basics/how-does-naval-combat-work) with MFU's own defines. The calculation uses a 5% base chance multiplied by the unreliable fraction and a critical multiplier of one plus five times that fraction. The change from 66.5% to 73.15% takes critical chance per landed hit from 1.68% to 1.34% and critical damage from 2.68× to 2.34×. That cuts mean direct gun damage by about 1.0%, excluding component damage, fires and magazine explosions. Piercing changes the critical roll. Torpedoes use a separate base chance of 12% and a 2× multiplier. The game has not been run to verify these estimates.

### Norfolk propulsion

**Lengthened Waterline wins every equal-IC surface exchange in 1,167 comparisons.** High-Output Turbines gives the faster ship, but it costs an additional 5% IC and 10% production resources. Both give −3% reliability. With External and Fast Battleship Trials, the BB III reaches 26.52 knots with turbines versus 25.39 with the longer hull. This can matter when a fleet needs a minimum speed. The extra cost outweighs the direct evasion benefit in every tested case.

Reducing the turbine surcharge to **1.5% IC** while keeping the resource cost lets turbines win 505 of 1,167 comparisons, especially on BCs. The sample covers BBs and BCs at tiers II–IV, five-gun SHBBs at III–IV, three protection choices and all same-tier targets. No turbine change has been applied.

## Scope of the calculations

The CSV covers 79 cruiser designs, two cruiser gunnery choices, three protection options and four shipyards. National rows use the national base gun and belt values. Additional national follow-ups are excluded. External, Internal and Watertight include Hull Form Trials. The support test includes Combat Information Center and Close Defense. The replacement variant removes Cruiser Armor Scheme and uses the selected belt in its place. The final five sets of opponent columns use same-tier targets without an MIO.

The direct calculations use [the existing MFU ship model](../tools/naval_balance/check_matchups.py) at equal IC and equal positioning. Those calculations omit critical rolls, aircraft, weather, doctrines, screens, retreats and national production modifiers. AA, reliability and detection are assessed separately. Removing the BC bonus leaves the direct exchange grid unchanged. With Radar III, the test BC now has 4 surface detection against a DD's 9. At MFU's 3 positioning points per point of detection, that restores 15 positioning points to the DD fleet in the isolated comparison.
