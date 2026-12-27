# MFU naval balance audit · 21 December 2026

**The tier II gun counters and overall damage rate hold up. The biggest problems appear when piercing bonuses or armor loss move a target into the overpenetration penalty.** At tier IV, BBs lose the BC matchup. Bulges sometimes improve survival against shells as well as torpedoes. The dedicated torpedo cruiser can also take its hull bonuses into a build with no launchers.

This is a review of the current working tree. No gameplay values were changed during the audit. [The comparison file](MFU-Naval-Audit-2026-12-21.csv) contains 7,281 directed matchups. Filter by module tier, attacker and target. The last section lists the loadouts.

**How to read the numbers**
A 4× exchange means the first fleet removes four times the fraction of enemy starting HP it loses at equal production cost. A 1× exchange is even. The intended main counters are roughly 3–4× at equal positioning. The two HP columns show whether the fighting is fast or slow. The primary tables hold positioning equal and give both fleets access to their target. A separate scenario estimates the effect of unequal fleet sizes. These opening damage rates do not predict win probabilities.

## Smaller piercing steps · proposal only

I recommend **30 thresholds** in place of the current 20. Add halfway steps from 65% piercing through 127.5%, plus three in the existing overpenetration range. Keep all existing damage and critical multipliers at their breakpoints. The 135% to below 270% damage plateau stays intact, as do the exposed-carrier and zero-armor rules. The lower bound keeps very weak guns from gaining too much damage against armor.

The last two CSV columns show equal-IC exchange ratios under both proposals. The 36-threshold version adds a midpoint to every interval from 0% to 135% and from 270% to 300%. The 30-threshold version skips the six new entries below 65%. The original HP rates and all other CSV columns still refer to the current balance or their labeled historical comparison.

| Equal IC, tier II | Current | All 36 | Selected 30 |
|:---|---:|---:|---:|
| BB mixed vs BC mixed | 3.57× | 2.95× | 3.57× |
| BC mixed vs CA 4 | 3.72× | 3.75× | 3.72× |
| CA 4 vs Heavy CL | 4.07× | 3.41× | 4.07× |
| Heavy CL vs Gun CL I | 3.70× | 3.70× | 3.70× |
| Gun CL I vs Gun DD | 3.92× | 3.48× | 3.92× |
| Gun DD vs Torp DD | 3.37× | 3.41× | 3.41× |
| CA 4 vs CA 1 | 2.28× | 2.10× | 2.28× |
| BB specialist vs CA 4 | 3.42× | 2.74× | 3.42× |
| Average HP lost per day across 225 pairings | 7.12% | 7.29% | 7.23% |

The selective trial changes 40 out of 3,403 unique tier II exchanges by more than 10% in the CSV’s alphabetical direction. The broader trial changes 372. The selective trial shifts 14 through parity, all within 10% of even on both sides. The tier IV BB vs BC result stays at 0.85× under both proposals.

At 27.06 piercing against 55 armor, a BC sits at 49.2%. A heavy CL reaches 49.9% against a heavy CA. Adding a 45% step raises the table multiplier for both from 0.35 to 0.425. That increases their gun damage by 21.4% even though the absolute multiplier change looks small.

### Suggested new entries

The first column is piercing divided by target armor. The second gives the damage entry. The third includes the additional armor reduction below full piercing. The last column is a multiplier on critical chance, not the chance of a critical hit. Neither proposal includes critical damage in the exchange ratios.

| Piercing ratio | Damage entry | Direct damage after armor | Critical chance multiplier |
|---:|---:|---:|---:|
| 65.0% | 65.0% | 44.5% | 0.650× |
| 75.0% | 75.0% | 58.1% | 0.750× |
| 85.0% | 85.0% | 73.5% | 0.850× |
| 95.0% | 95.0% | 90.7% | 0.950× |
| 105.0% | 105.0% | 105.0% | 1.100× |
| 115.0% | 115.0% | 115.0% | 1.300× |
| 127.5% | 125.0% | 125.0% | 1.500× |
| 275.0% | 97.5% | 97.5% | 0.975× |
| 285.0% | 72.5% | 72.5% | 0.725× |
| 295.0% | 50.0% | 50.0% | 0.500× |

A 105% piercing ratio would now deal 105% damage instead of 100%, with 110% still dealing 110%. Under full piercing, the extra armor formula already rewards small changes inside a tier. At 95% piercing, the new rule raises effective damage from 86.0% to 90.7%. Above 270%, higher piercing remains a penalty, now in smaller steps. Neither trial changes torpedo damage directly.

## Gun counters across tiers

The main comparison uses tier II modules and the earlier test designs. The later columns increase modules and main battery counts together. The heavy CA and heavy CL carry four, five and six main batteries respectively across tiers II, III and IV. The BB and BC carry three, four and five main batteries, one regular secondary, one heavy secondary and a catapult. The SHBB keeps seven guns.

| First fleet vs target | II | III | IV |
|:---|---:|---:|---:|
| SHBB (7) vs BB mixed | 3.90× | 2.88× | 2.13× |
| SHBB (7) vs BC mixed | 4.56× | 10.71× | 6.50× |
| BB mixed vs BC mixed | 3.57× | 2.49× | 0.85× |
| BC mixed vs Heavy CA | 3.72× | 5.19× | 6.87× |
| BC mixed vs CA 1 | 1.54× | 2.03× | 1.54× |
| Heavy CA vs Heavy CL | 4.07× | 3.61× | 2.60× |
| Heavy CL vs Gun CL I | 3.70× | 5.12× | 7.26× |
| Heavy CL vs Gun CL II | 4.69× | 6.93× | 10.51× |
| Gun CL I vs Gun DD | 3.92× | 3.75× | 3.85× |
| Gun DD vs Torp DD | 3.37× | 4.98× | 7.42× |
| Gun DD vs Heavy DD | 7.23× | 9.63× | 12.81× |
| Heavy DD vs Gun CL I | 2.29× | 1.68× | 1.38× |
| Heavy DD vs Gun CL II | 2.57× | 1.97× | 1.72× |
| Torp DD vs Heavy CL | 2.43× | 1.95× | 1.82× |
| Torp DD vs Heavy CA | 2.52× | 1.92× | 1.65× |

Across the original 15 designs, the earlier model gives **7.12%** starting HP lost per day and the current model gives **7.12%**. The earlier controlled report measured 7.08%. Each directed pairing has equal weight. This does not imply the same pace at higher tiers. BB mirror damage rises from 14.7% per day to 38.6% at tier IV.

### BB vs BC is the first fix to investigate

At tier IV, 55 base heavy piercing becomes 99 on a BB. Against 34 BC armor the ratio is 2.91, which cuts the damage multiplier to 0.60. A further 5% piercing drops it to 0.40. With tier II fire control and hulls held fixed, upgrading the same three guns from III to IV cuts the heavy hit on armor II BC from 40.9 to 13.9 HP. The issue also occurs with two regular secondaries.

| Tier | BB piercing | BC armor | HP per heavy hit | With bulges | BB vs BC | Vs bulged BC | Vs trial bulges |
|:---|---:|---:|---:|---:|---:|---:|---:|
| 2 | 73.8 | 31.0 | 36.6 | 16.9 | 3.57× | 2.08× | 4.64× |
| 3 | 82.8 | 34.0 | 60.0 | 18.5 | 2.49× | 0.96× | 3.23× |
| 4 | 99.0 | 34.0 | 40.6 | 27.0 | 0.85× | 0.70× | 1.09× |

The last column tries replacing the bulge module’s −20% armor with −8 percentage points of the HP modifier. Everything else stays fixed. It restores the expected tradeoff against guns, with a smaller torpedo benefit. At tier II, the torpedo DD exchange against a bulged mixed BC moves from 5.48× to 5.83×. It does little to restore the late BB counter on its own.

A separate trial reducing heavy battery IV piercing from 55 to 50 gives BBs about 1.8× against armor III BCs. It still leaves armor I BCs favored. Both classes use that battery. Test class-specific adjustments against all three BC armor tiers, heavy CAs and SHBBs before adopting a value. Moving the global penalty would also affect DD and cruiser counters.

### What changed since the earlier benchmark

The model below uses the same assumptions on both sides of the comparison. The earlier fit had a different heavy secondary and a larger HP penalty on torpedo launchers. The current three-launcher DD has 124.4 HP, up from 116.3. The ordinary three-launcher torpedo CL goes from 222.8 to 239.3 HP. The mixed BB’s torpedo protection drops from 60% to 55%.

| Fleet exchange | Earlier fit | Current fit |
|:---|---:|---:|
| BB mixed vs BC mixed | 3.60× | 3.57× |
| BC mixed vs Heavy CA | 3.71× | 3.72× |
| BB mixed vs CA 1 | 0.56× | 0.75× |
| BB mixed vs Heavy CA | 2.37× | 2.40× |
| Gun DD vs Torp DD | 3.53× | 3.37× |
| Torp DD vs Heavy CL | 2.27× | 2.43× |
| Torp DD vs BB mixed | 4.44× | 12.42× |
| Torp DD vs BC mixed | 2.47× | 7.22× |
| Torp CL 3 II vs BB mixed | 2.01× | 1.72× |

### Cruiser protection and heavy secondaries

All values below use the tier II benchmark. A low rate in both directions can produce a large ratio. The specialist BB has one main gun and two heavy secondaries, with the fixed secondary slot empty.

| First fleet vs target | Inflicted per day | Lost per day | Exchange |
|:---|---:|---:|---:|
| BB mixed vs BB mixed | 14.7% | 14.7% | 1.00× |
| BB mixed vs BC mixed | 14.8% | 4.1% | 3.57× |
| BB mixed vs CA 1 | 1.0% | 1.3% | 0.75× |
| BB mixed vs CA 2 | 1.2% | 1.4% | 0.85× |
| BB mixed vs Heavy CA | 3.2% | 1.3% | 2.40× |
| BC mixed vs Heavy CA | 15.0% | 4.0% | 3.72× |
| BB specialist vs CA 1 | 1.8% | 0.7% | 2.61× |
| BB specialist vs Heavy CA | 2.8% | 0.8% | 3.42× |
| BB specialist vs Heavy CL | 4.5% | 0.9% | 5.19× |
| BB specialist vs Gun CL I | 3.9% | 0.5% | 7.21× |
| BB specialist vs BB mixed | 6.2% | 9.3% | 0.66× |
| Heavy CA vs CA 1 | 8.2% | 3.6% | 2.28× |
| Heavy CA vs CA 2 | 9.3% | 5.7% | 1.63× |
| Heavy CA vs Heavy CA | 8.1% | 8.1% | 1.00× |
| Heavy CA vs Heavy CL | 16.5% | 4.0% | 4.07× |
| Heavy CA vs Gun CL I | 13.1% | 1.8% | 7.37× |
| Heavy CA vs Gun DD | 2.2% | 3.2% | 0.69× |
| CA 1 vs Gun DD | 1.5% | 1.2% | 1.30× |
| Heavy CL vs Heavy CA | 4.0% | 16.5% | 0.25× |

- The CA-only armor works. One, two and four CA turrets yield 16.0, 17.5 and 22.5 armor in the benchmark. A four-gun CL has 13.2. The heavy CA still deals 8.1% per day against itself. If the goal is near immunity, this is too high. It is about half its rate against heavy CLs.
- The specialist BB has a strong exchange because of low losses. Against a heavy CA it deals 2.8% per day, compared with 15.0% for the BC. Its advantage against light gun CLs is large. It retains 70% torpedo protection with two heavy secondaries because it only has one main gun.
- Against a 2.1-armor DD, regular II secondaries at 3.6 piercing deal 130% of base light damage. Mixed regular and heavy II at 8.55 and pure heavy II at 13.5 both deal 40%. Mixing costs 69.2% of the light damage per hit at equal attack. It also reduces torpedo protection by five points per heavy secondary.
- A gun CL with four DD guns and a regular secondary has 5.46 piercing. Its light damage multiplier against the same DD goes from 1.30 to 1.10 with +5% piercing and 0.40 with +20%. Holding all other bonuses fixed, the exchange falls from 3.92× to 3.32× and 1.22×. The escort ship MIO has +5% and +15% piercing traits. Check the actual design bonus before investing in piercing for anti-DD ships.
- The heavy gun DD works against lightly armored CLs, but its loss to regular gun DDs is extreme. Each heavy battery removes 0.1 armor. Three mounts bring armor to 1.8, enough for the gun CL to overpenetrate. A regular gun DD still penetrates normally.

## Torpedoes, bulges and positioning

Both exchange columns use the same fit. The scenario applies the MFU ship-count penalty, detection difference and damage penalty to two equal-cost, single-design fleets. Fleet size is proportional to the inverse IC cost. In mixed fleets the count and detection differences can be much smaller. Screens, coordination and the specific ships under fire will also matter.

| Torp DD against | Torpedo protection | HP per torpedo hit | Equal positioning | Positioning scenario |
|:---|---:|---:|---:|---:|
| Gun CL I | 0.0% | 39.2 | 0.22× | 0.17× |
| Gun CL II | 0.0% | 39.2 | 0.44× | 0.29× |
| CL 2 I | 0.0% | 39.2 | 1.32× | 0.89× |
| CL 2 II | 0.0% | 39.2 | 2.81× | 1.63× |
| Mixed CL I | 0.0% | 39.2 | 0.85× | 0.55× |
| Mixed CL II | 0.0% | 39.2 | 1.82× | 1.00× |
| Heavy CL | 0.0% | 39.2 | 2.43× | 1.07× |
| Heavy CL + bulges | 45.0% | 21.5 | 1.63× | 0.71× |
| CA 1 | 20.0% | 31.3 | 1.19× | 0.72× |
| CA 2 | 30.0% | 27.4 | 1.06× | 0.44× |
| CA 4 | 50.0% | 19.6 | 2.52× | 0.54× |
| CA 4 + bulges | 70.0% | 11.8 | 1.83× | 0.40× |
| BB regular | 60.0% | 15.7 | 4.35× | 1.71× |
| BB regular + bulges | 75.0% | 9.8 | 3.35× | 1.32× |
| BC regular | 60.0% | 15.7 | 2.66× | 0.48× |
| BC regular + bulges | 75.0% | 9.8 | 2.07× | 0.38× |
| BB mixed | 55.0% | 17.6 | 12.42× | 4.89× |
| BB mixed + bulges | 72.5% | 10.8 | 9.38× | 3.69× |
| BC mixed | 55.0% | 17.6 | 7.22× | 1.32× |
| BC mixed + bulges | 72.5% | 10.8 | 5.48× | 1.00× |
| BB one heavy secondary | 55.0% | 17.6 | 15.30× | 6.02× |
| BB specialist | 70.0% | 11.8 | 4.95× | 1.95× |
| BB specialist + bulges | 80.0% | 7.8 | 4.06× | 1.60× |
| SHBB (3) + bulges | 75.0% | 9.8 | 1.87× | 0.74× |
| SHBB (5) | 40.0% | 23.5 | 5.54× | 2.18× |
| SHBB (5) + bulges | 65.0% | 13.7 | 4.04× | 1.59× |
| SHBB (7) | 20.0% | 31.3 | 8.78× | 3.46× |
| SHBB (7) + bulges | 55.0% | 17.6 | 6.20× | 2.44× |

The extreme 12.42× against a mixed BB is primarily lost return fire. A torpedo DD takes 1.02% per day against that BB compared with 2.52% against one using two regular secondaries. The DD’s inflicted damage changes from 10.95% to 12.71%. With positioning included, the estimate against the mixed BB drops to 4.89×. The mixed BC has the same detection as the DD, so the DD gains no detection advantage. A global torpedo nerf would also reduce its already marginal performance against heavy CLs in the positioning scenario.

Bulges reduce individual torpedo hits by 38.9% on a mixed BB or BC, 40.0% on a heavy CA, and 45.0% on a heavy CL. The unbulged heavy CL has a 1.65× exchange against its bulged twin. The armor cost can backfire elsewhere. A heavy CA’s light hit against an armor I gun CL falls from 35.9 to 11.0 HP when that CL adds bulges.

### Torpedo ship choices

Ratios at equal positioning include all weapons and return fire. Torpedo attack per 1,000 IC isolates torpedo output before accuracy and target defenses. A TC is the dedicated torpedo cruiser hull. The ordinary torpedo CL and CA use the 1936 cruiser hull. Roman numerals in their names show armor.

| Ship | Torp attack per 1,000 IC | Gun CL I | Gun CL II | Heavy CL | Heavy CA | Mixed BC | Mixed BB | Regular BB | Bulged SHBB (5) |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Torp DD | 62.1 | 0.22× | 0.44× | 2.43× | 2.52× | 7.22× | 12.42× | 4.35× | 4.04× |
| Torp CL 4 I | 39.6 | 0.64× | 0.86× | 0.40× | 0.33× | 1.33× | 2.01× | 4.97× | 3.63× |
| Torp CL 4 II | 35.9 | 0.85× | 1.15× | 0.35× | 0.27× | 0.85× | 1.69× | 3.06× | 2.01× |
| Torp CL 3 I | 37.5 | 0.75× | 0.98× | 0.44× | 0.34× | 1.36× | 2.02× | 5.10× | 3.74× |
| Torp CA I | 34.9 | 4.46× | 6.38× | 1.62× | 0.60× | 1.60× | 5.53× | 8.54× | 5.43× |
| Torp CA II | 31.7 | 3.31× | 4.73× | 1.48× | 0.59× | 0.81× | 3.66× | 4.07× | 2.52× |
| TC 7 I | 56.3 | 0.73× | 1.07× | 0.57× | 0.50× | 2.21× | 3.41× | 8.78× | 6.50× |
| TC 7 III | 51.1 | 1.21× | 1.78× | 0.51× | 0.31× | 0.82× | 2.99× | 4.71× | 3.11× |
| TC 6 I | 59.6 | 0.91× | 1.31× | 0.68× | 0.59× | 2.60× | 3.98× | 10.26× | 7.59× |
| TC 6 III | 54.1 | 1.45× | 2.09× | 0.58× | 0.35× | 0.95× | 3.39× | 5.46× | 3.61× |
| TC hybrid I | 39.5 | 2.34× | 3.25× | 0.89× | 0.49× | 1.52× | 3.51× | 7.89× | 5.48× |

- The six-launcher TC with catapult II has 302.2 torpedo attack for 5,066.6 IC in armor I. Seven launchers give 291.0 for 5,164.6 IC. The catapult also improves gun damage and frees the ship from one launcher’s HP and speed penalties. The module bonus remained at +20%.
- The ordinary four-launcher CL struggles against capitals. The dedicated hull succeeds more often. A three-launcher CA has lower raw torpedo output per IC, but its armor, smaller hit profile and return fire keep it competitive. The dedicated hull cannot mount CA batteries.
- The four aft torpedo slots on the dedicated hull are all optional. A build with three CL batteries, catapult II, armor I and no launchers still gets the hull’s 290 base HP and 17 base visibility, plus 15 base torpedo attack. It exchanges at about 1.22× against the standard heavy CL and 4.32× against Gun CL I. Consider requiring at least two actual launchers if this is meant to stay a specialist hull.
- A three-launcher torpedo DD has about 1.0% hit chance per torpedo attack against a standard gun DD. A successful salvo deals 15.7 HP. A three-launcher submarine II deals 21.0 HP. They can sink DDs, especially via critical hits. The 1% floor applies to torpedoes here. Light gun accuracy against the same target is about 4.0% and still falls with less visibility or more speed.
- The SHBB magazine still has a 50× damage multiplier on a rare component roll. On a five-gun SHBB the DD torpedo hit is 23.5 HP before that roll or 13.7 with bulges. Only the first multiplied hit exceeds 1,050 HP at the benchmark damage. Shells can also trigger it.

## Other checks

- **Carrier screening.** The current settings require two screens per capital or carrier and two capitals per carrier before modifiers. The capital screening bonus lists +20% retreat speed and +10% sortie efficiency. It adds no gun immunity. At 0.3 carrier armor the special 5× damage and 20× critical chance tier starts at 22.5 piercing. A mixed BB’s heavy hit is about 140.8 HP and a seven-gun SHBB’s is 415.4 HP before crits or screening effects. An exposed carrier is still vulnerable.
- **Early destroyers.** The −95% weapon penalty is gone. Using the same tier II modules costs 1,390 IC on a 1922 gun DD and 1,710 on a 1936 gun DD. The early ship has 1,200 range versus 1,400. It exchanges at 1.13× with equal positioning and about 1.00× in the positioning scenario. The UK has 110 early DDs out of 128 and Italy has 44 out of 82 in the starting deployments. None of the 15 British or two Italian starting heavy hulls carry heavy secondary modules. The mixed secondary result does not describe these starting fleets.
- **Doctrines.** Capital Hunters has two +5% torpedo screen penetration bonuses and −5% cooldown. Light Task Forces gives DDs +5% light attack, +5% speed and +10% detection. Anti-Aircraft Cruisers has +10% DD light attack and +5% CA speed. The New School gives CAs +10% light attack. The remaining concern is the way piercing bonuses interact with the global thresholds. No change to positioning or Lone Wolf was applied.
- **Project rewards.** The SHBB and modern BB anti-torpedo rewards set enemy torpedo critical chance to +15%, opposite the bulge module’s −20%. Check the intended sign before changing it. The modern carrier anti-torpedo reward also has a negative damage reduction. These are existing settings outside the latest balance changes.
- **Designer.** The existing game log shows five missing module window errors for heavy secondaries I and II in mid slots 1 and 2. The vanilla heavy hull interface has no matching heavy secondary window and MFU lacks a replacement at that path. The module category still fits the slots. The log shows a display lookup failure and gives no evidence that the guns fail to fire. The log predates the last piercing edit.

## Method and limits

The calculation reads hulls, modules, unit hit profiles and combat values from the working tree. It includes the CA’s 0.90 hit profile multiplier, the early capital and cruiser damage techs and basic torpedoes. It applies the piercing table and the partial armor penalty to gun damage. Torpedoes bypass gun armor. No dedicated torpedo cruiser project rewards are assumed. Damage rates assume full strength, air-free, exposed surface targets with no weather, experience, extra shell research, admiral, MIO, special-project or doctrine modifiers. Crit rolls, damage randomness, retreats and targeting are excluded.

The [earlier controlled data](MFU-Naval-Balance-2026-12-21.csv) contains 415 directed pairs. Reconstructing its older loadouts reproduces all three listed per-hit components within 0.001 HP. For the 225 original pairings the median absolute relative difference in exchange ratio versus that benchmark is 1.5%. Individual differences can be larger. No new in-game battles were run.

The positioning scenario starts at 80%, deducts 35 points per 100% excess ships up to 58 points and adds three points per extra detection up to 18 points. Damage scales by 1 − 1.1 × (1 − positioning), floored at zero. This is a sensitivity test. It excludes reinforcements, initial attack penalties and screen interception.

The CSV’s previous-model column reconstructs the earlier December 21 benchmark for the same fit where available. The next column uses that report’s controlled ratio. A blank means the fit was outside that comparison. The one-on-one column uses one ship per side instead of equal production budgets.

## Designs in the comparison file

Tier II uses matching equipment levels where possible. Early DDs, dedicated torpedo cruisers and SHBBs use their own hulls. Five-main-gun BBs and BCs require hull IV. Later tests upgrade the hull, armor, engines, radar and weapons together, adding main guns as slots permit. Gun CL I and II keep their specified armor. The one-gun CA and torpedo CA keep armor I. The later torpedo CAs use four and five launchers. Tier III uses heavy secondary II and heavy DD battery II, with the respective tier III modules reserved for the tier IV hull tests. Standard secondaries remain at II. Fire control caps at III. All 83 tier II fits and both sets of 14 later fits passed the module slot and incompatibility checks.

The tier II list omits the standard engine, fire control and radar. TC hybrid uses CL guns and TC cheap uses DD guns. Each carries four launchers. CL 2 has two CL batteries and two spare AA modules. Mixed CL has two CL batteries and two DD guns. Cheap DDs omit fire control, radar and the AA module. The main battery counts on higher-tier CAs appear in the CSV labels.

| Tier II design | IC | HP | Armor | Modules |
|:---|---:|---:|---:|---:|
| SHBB (7) | 19,320.0 | 1140.0 | 88.5 | AA, SHBB, 7× SH gun, Catapult, Regular secondary |
| SHBB (8) | 20,720.0 | 1185.0 | 90.0 | AA, SHBB, 8× SH gun, Regular secondary |
| BB mixed | 11,560.5 | 588.0 | 55.0 | AA, BB 2, 3× Main gun, Regular secondary, Heavy secondary, Catapult |
| BC mixed | 9,909.0 | 546.0 | 31.0 | AA, BC 2, 3× Main gun, Regular secondary, Heavy secondary, Catapult |
| CA 1 | 3,988.6 | 271.4 | 16.0 | 4× AA, CRUISER 1, Regular secondary, CA gun, Catapult |
| CA 2 | 4,575.3 | 285.6 | 17.5 | 3× AA, CRUISER 1, Regular secondary, 2× CA gun, Catapult |
| CA 4 | 6,376.5 | 292.4 | 22.5 | AA, CRUISER 2, Regular secondary, 4× CA gun, Catapult |
| Heavy CL | 4,878.9 | 252.0 | 13.2 | AA, CRUISER 2, Regular secondary, 4× CL gun, Catapult |
| Gun CL I | 3,657.5 | 246.6 | 6.0 | AA, CRUISER 1, Regular secondary, 4× DD gun, Catapult |
| Gun CL II | 4,042.5 | 246.6 | 8.0 | AA, CRUISER 2, Regular secondary, 4× DD gun, Catapult |
| CL 2 I | 3,928.9 | 258.0 | 8.6 | 3× AA, CRUISER 1, Regular secondary, 2× CL gun, Catapult |
| CL 2 II | 4,317.9 | 258.0 | 10.6 | 3× AA, CRUISER 2, Regular secondary, 2× CL gun, Catapult |
| Mixed CL I | 4,050.1 | 252.7 | 8.6 | AA, CRUISER 1, Regular secondary, 2× CL gun, 2× DD gun, Catapult |
| Mixed CL II | 4,451.1 | 252.7 | 10.6 | AA, CRUISER 2, Regular secondary, 2× CL gun, 2× DD gun, Catapult |
| Torp CL 3 II | 4,665.6 | 239.2 | 9.3 | AA, CRUISER 2, Regular secondary, CL gun, 3× Torpedo, Catapult |
| Gun DD | 1,710.0 | 133.9 | 2.1 | AA, 3× DD gun, Torpedo |
| Torp DD | 1,970.0 | 124.4 | 2.1 | AA, DD gun, 3× Torpedo |
| SHBB (7) + bulges | 20,128.5 | 1140.0 | 70.8 | AA, SHBB, 7× SH gun, Regular secondary, Bulges |
| BB mixed + bulges | 11,946.0 | 588.0 | 44.0 | AA, BB 2, 3× Main gun, Regular secondary, Heavy secondary, Bulges |
| BC mixed + bulges | 10,317.0 | 546.0 | 24.8 | AA, BC 2, 3× Main gun, Regular secondary, Heavy secondary, Bulges |
| CA 4 + bulges | 6,466.0 | 292.4 | 18.0 | AA, CRUISER 2, Regular secondary, 4× CA gun, Bulges |
| Heavy CL + bulges | 4,904.4 | 252.0 | 10.6 | AA, CRUISER 2, Regular secondary, 4× CL gun, Bulges |
| CA 1 + bulges | 4,130.3 | 271.4 | 12.8 | CRUISER 1, Regular secondary, CA gun, 3× AA, Catapult, Bulges |
| Gun CL I + bulges | 3,700.0 | 246.6 | 4.8 | AA, CRUISER 1, Regular secondary, 4× DD gun, Bulges |
| Heavy DD | 2,415.0 | 147.9 | 1.8 | AA, 3× Heavy DD gun, Torpedo |
| DD one heavy gun | 1,932.0 | 138.8 | 2.0 | AA, Heavy DD gun, 2× DD gun, Torpedo |
| DD two heavy guns | 2,167.0 | 143.5 | 1.9 | AA, 2× Heavy DD gun, DD gun, Torpedo |
| Early gun DD | 1,390.0 | 129.4 | 2.1 | AA, 3× DD gun, Torpedo |
| Early torp DD | 1,650.0 | 119.9 | 2.1 | AA, DD gun, 3× Torpedo |
| Cheap early DD | 890.0 | 129.4 | 2.1 | 3× DD gun, Torpedo |
| Cheap early torp DD | 1,150.0 | 119.9 | 2.1 | DD gun, 3× Torpedo |
| Cheap torp DD | 1,470.0 | 124.4 | 2.1 | DD gun, 3× Torpedo |
| Heavy CL I | 4,461.9 | 252.0 | 11.2 | AA, CRUISER 1, Regular secondary, 4× CL gun, Catapult |
| Heavy CL III | 4,878.9 | 252.0 | 15.2 | AA, CRUISER 3, Regular secondary, 4× CL gun, Catapult |
| Gun CL III | 4,042.5 | 246.6 | 10.0 | AA, CRUISER 3, Regular secondary, 4× DD gun, Catapult |
| CA 4 armor III | 6,376.5 | 292.4 | 24.5 | AA, CRUISER 3, Regular secondary, 4× CA gun, Catapult |
| CA 4 no secondary | 6,236.1 | 292.4 | 22.5 | AA, CRUISER 2, 4× CA gun, Catapult |
| CL 1 I | 3,675.0 | 255.7 | 7.3 | 4× AA, CRUISER 1, Regular secondary, CL gun, Catapult |
| CL 1 II | 4,050.0 | 255.7 | 9.3 | 4× AA, CRUISER 2, Regular secondary, CL gun, Catapult |
| 1 mixed I | 3,851.4 | 250.5 | 7.3 | AA, CRUISER 1, Regular secondary, CL gun, 3× DD gun, Catapult |
| 1 mixed II | 4,244.4 | 250.5 | 9.3 | AA, CRUISER 2, Regular secondary, CL gun, 3× DD gun, Catapult |
| TC 7 I | 5,164.6 | 248.9 | 7.3 | AA, CRUISER 1, Regular secondary, CL gun, 7× Torpedo |
| TC 6 I | 5,066.6 | 255.2 | 7.3 | AA, CRUISER 1, Regular secondary, CL gun, 6× Torpedo, Catapult |
| TC hybrid I | 5,272.8 | 259.1 | 9.9 | AA, CRUISER 1, Regular secondary, 3× CL gun, 4× Torpedo, Catapult |
| TC cheap I | 4,588.5 | 260.3 | 6.0 | AA, CRUISER 1, Regular secondary, 3× DD gun, 4× Torpedo, Catapult |
| Torp CA I | 4,547.2 | 253.7 | 16.0 | AA, CRUISER 1, Regular secondary, CA gun, 3× Torpedo, Catapult |
| Torp CA 4 I | 4,645.2 | 247.8 | 16.0 | AA, CRUISER 1, Regular secondary, CA gun, 4× Torpedo |
| Torp CL 4 I | 4,331.6 | 233.8 | 7.3 | AA, CRUISER 1, Regular secondary, CL gun, 4× Torpedo |
| TC 7 II | 5,691.6 | 248.9 | 9.3 | AA, CRUISER 2, Regular secondary, CL gun, 7× Torpedo |
| TC 6 II | 5,583.6 | 255.2 | 9.3 | AA, CRUISER 2, Regular secondary, CL gun, 6× Torpedo, Catapult |
| TC hybrid II | 5,779.8 | 259.1 | 11.9 | AA, CRUISER 2, Regular secondary, 3× CL gun, 4× Torpedo, Catapult |
| TC cheap II | 5,071.5 | 260.3 | 8.0 | AA, CRUISER 2, Regular secondary, 3× DD gun, 4× Torpedo, Catapult |
| Torp CA II | 5,011.2 | 253.7 | 18.0 | AA, CRUISER 2, Regular secondary, CA gun, 3× Torpedo, Catapult |
| Torp CA 4 II | 5,119.2 | 247.8 | 18.0 | AA, CRUISER 2, Regular secondary, CA gun, 4× Torpedo |
| Torp CL 4 II | 4,773.6 | 233.8 | 9.3 | AA, CRUISER 2, Regular secondary, CL gun, 4× Torpedo |
| TC 7 III | 5,691.6 | 248.9 | 11.3 | AA, CRUISER 3, Regular secondary, CL gun, 7× Torpedo |
| TC 6 III | 5,583.6 | 255.2 | 11.3 | AA, CRUISER 3, Regular secondary, CL gun, 6× Torpedo, Catapult |
| TC hybrid III | 5,779.8 | 259.1 | 13.9 | AA, CRUISER 3, Regular secondary, 3× CL gun, 4× Torpedo, Catapult |
| TC cheap III | 5,071.5 | 260.3 | 10.0 | AA, CRUISER 3, Regular secondary, 3× DD gun, 4× Torpedo, Catapult |
| Torp CA III | 5,011.2 | 253.7 | 20.0 | AA, CRUISER 3, Regular secondary, CA gun, 3× Torpedo, Catapult |
| Torp CA 4 III | 5,119.2 | 247.8 | 20.0 | AA, CRUISER 3, Regular secondary, CA gun, 4× Torpedo |
| Torp CL 4 III | 4,773.6 | 233.8 | 11.3 | AA, CRUISER 3, Regular secondary, CL gun, 4× Torpedo |
| Torp CL 3 I | 4,233.6 | 239.2 | 7.3 | AA, CRUISER 1, Regular secondary, CL gun, 3× Torpedo, Catapult |
| Torp CL 3 III | 4,665.6 | 239.2 | 11.3 | AA, CRUISER 3, Regular secondary, CL gun, 3× Torpedo, Catapult |
| SHBB (3) | 13,120.0 | 960.0 | 82.5 | AA, SHBB, 3× SH gun, Regular secondary, Catapult |
| SHBB (3) + bulges | 13,618.5 | 960.0 | 66.0 | AA, SHBB, 3× SH gun, Regular secondary, Bulges |
| SHBB (5) | 16,220.0 | 1050.0 | 85.5 | AA, SHBB, 5× SH gun, Regular secondary, Catapult |
| SHBB (5) + bulges | 16,873.5 | 1050.0 | 68.4 | AA, SHBB, 5× SH gun, Regular secondary, Bulges |
| BB two mains and two heavy secondaries | 10,636.5 | 588.0 | 55.0 | AA, BB 2, 2× Main gun, 2× Heavy secondary, Catapult |
| BB three mains and two heavy secondaries | 11,739.0 | 588.0 | 55.0 | AA, BB 2, 3× Main gun, 2× Heavy secondary |
| BB specialist + bulges | 9,724.0 | 588.0 | 44.0 | 2× AA, BB 2, Main gun, 2× Heavy secondary, Bulges |
| BB regular | 11,224.5 | 588.0 | 55.0 | AA, BB 2, 3× Main gun, 2× Regular secondary, Catapult |
| BB regular + bulges | 11,594.0 | 588.0 | 44.0 | AA, BB 2, 3× Main gun, 2× Regular secondary, Bulges |
| BB one heavy secondary | 11,434.5 | 588.0 | 55.0 | AA, BB 2, 3× Main gun, Heavy secondary, Catapult |
| BB specialist | 9,439.5 | 588.0 | 55.0 | 2× AA, BB 2, Main gun, 2× Heavy secondary, Catapult |
| BB five mains | 14,343.0 | 644.0 | 55.0 | AA, BB 2, 5× Main gun, Regular secondary, Heavy secondary, Catapult |
| BB five mains + bulges | 14,861.0 | 644.0 | 44.0 | AA, BB 2, 5× Main gun, Regular secondary, Heavy secondary, Bulges |
| BC regular | 9,621.0 | 546.0 | 31.0 | AA, BC 2, 3× Main gun, 2× Regular secondary, Catapult |
| BC regular + bulges | 10,013.0 | 546.0 | 24.8 | AA, BC 2, 3× Main gun, 2× Regular secondary, Bulges |
| BC one heavy secondary | 9,801.0 | 546.0 | 31.0 | AA, BC 2, 3× Main gun, Heavy secondary, Catapult |
| BC specialist | 8,091.0 | 546.0 | 31.0 | 2× AA, BC 2, Main gun, 2× Heavy secondary, Catapult |
| BC five mains | 12,294.0 | 598.0 | 31.0 | AA, BC 2, 5× Main gun, Regular secondary, Heavy secondary, Catapult |
| BC five mains + bulges | 12,834.5 | 598.0 | 24.8 | AA, BC 2, 5× Main gun, Regular secondary, Heavy secondary, Bulges |
