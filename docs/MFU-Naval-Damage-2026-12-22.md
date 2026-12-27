# MFU naval damage and return fire · 22 December 2026

**The slowdown is real and uneven.** In the no-MIO comparison the mean fleet HP lost per day fell from 11.47% to 9.08%. The median fell from 9.20% to 5.94%. BB duels, BC duels and DD gun fights became faster. Torpedo fleets against exposed capitals and heavy CA duels stand out for lost damage. A global increase would amplify several fights that already finish quickly.

[7,050 ordered matchups with weapon splits](MFU-Naval-Damage-2026-12-22.csv) · [34,000 casualty trials](MFU-Naval-Loss-Trials-2026-12-22.csv) · [Updated Battle Line layout](MFU-Battle-Line-Layout.html)

## What the exchange ratio hides

An exchange of 4× could mean a fleet removes 20% of enemy HP while losing 5%, or removes 4% while losing 1%. A ratio by itself has no time scale.

In 418 of the 1,234 matchups where the current exchange is at least 3×, the winner deals less damage than before but its exchange improved because return fire fell even further. In 177 of the 1,234, the winner deals under 5% of enemy HP per day. The earlier grid had 40 such cases out of 1,034. The 5% cutoff is a diagnostic threshold, equivalent to twenty days of uninterrupted opening fire to remove a full fleet's HP.

Of 3,456 distinct non-mirror pairings, 625 previously had both sides dealing under 5% per day. Now 1,176 do. A smaller 873-row grid with just two super-heavy fits per eligible tier gives a similar warning. Its share of distinct pairings with both sides under 5% rose from 9.5% to 30.4%.

## Why BCs hurt heavy CLs

This table reproduces the earlier Battle Line scenario. The BC has four heavy guns, a regular and a heavy secondary, Internal Armor Belt and Super Heavy Shells. The CL uses five light cruiser batteries, Cruiser Armor-Piercing Shells and Cruiser Armor Scheme, with no additional belt choice. The target is exposed. Main and secondary damage are HP per day from one BC. The two percentage columns compare equal-IC fleets.

| CL armor module | Armor | Heavy hit chance | Main shell damage factor | Main HP/day | Secondary HP/day | CL fleet loses | BC fleet loses | BC exchange |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| I | 10.97 | 2.80% | 0.455× | 19.6 | 14.1 | 5.20% | 2.45% | 2.12× |
| II | 12.79 | 3.72% | 0.814× | 46.7 | 10.4 | 9.17% | 2.35% | 3.90× |
| III | 15.05 | 4.82% | 1.200× | 89.3 | 7.6 | 15.95% | 2.29% | 6.95× |

Against Armor III the BC's 34 piercing divided by 15.05 armor gives 2.26, near the peak of MFU's shell damage curve. The BC also has +138% heavy gun hit chance before the target profile. Its heavy attack is 200.93 with the two gunnery bonuses. This gives about 77.2 HP per successful main battery attack before random rolls and criticals. The slower, more visible heavy CL gets hit more often. A torpedo DD facing the same BC takes only 1.75% per day while dealing 16.74% in this equal-positioning setup. These examples assume the BC can fire on the specified target. They do not model target selection in a mixed fleet.

### Updated cruiser options

All cruisers now share Hull Form Trials and one protection choice with heavy hulls. Cruiser Armor Scheme remains available. The only production discount from External applies to BBs, BCs and SHBBs. Each column holds the heavy hull's build fixed and changes only the cruisers' protection package.

| Tier III matchup or damage rate | Scheme only | External | Internal | Watertight |
|---|---:|---:|---:|---:|
| BC → heavy CL I exchange | 2.12× | 2.14× | 2.58× | 2.14× |
| BC → heavy CL II exchange | 3.90× | 4.14× | 5.13× | 4.19× |
| BC → heavy CL III exchange | 6.95× | 6.26× | 6.67× | 6.38× |
| Heavy CA III → heavy CL III exchange | 3.69× | 4.12× | 4.64× | 4.12× |
| Heavy CA III mirror HP loss/day | 12.71% | 11.76% | 9.61% | 11.22% |
| Heavy CL III mirror HP loss/day | 16.99% | 15.33% | 12.66% | 14.66% |

Internal makes the heavy CA look more dominant against the heavy CL even as its damage falls from 23.84% to 22.14% per day. The CL's return damage falls further, from 6.46% to 4.78%. Across the whole grid, putting Internal on all eligible cruisers reduces mean opening damage from 9.05% to 8.15% with the heavy hull MIO setup held fixed.

## Historical damage comparison

The following comparisons have no MIO on either side. The original baseline is the local Git revision `b8d5e5e16` before the uncommitted naval rebalance. Both versions use the same legal modules, their own equipment stats and their own damage curves. Percentages are fractions of starting fleet HP lost per day at equal cost and equal positioning. BB and BC use the mixed secondary build unless specified.

### Mean damage by firing and target class

Rows fire at columns. Each cell gives the original and current values in percentage points of target fleet HP per day. The CL category includes dedicated torpedo cruisers.

| Shooter | DD | CL | CA | BB | BC | SHBB |
|---|---:|---:|---:|---:|---:|---:|
| DD | 9.9 → 17.3 | 16.5 → 10.3 | 16.0 → 4.6 | 17.6 → 8.4 | 11.7 → 8.0 | 21.6 → 6.0 |
| CL | 8.8 → 13.9 | 13.8 → 18.3 | 12.4 → 6.6 | 9.6 → 5.3 | 6.7 → 5.7 | 12.1 → 3.7 |
| CA | 7.4 → 3.9 | 18.0 → 17.0 | 19.4 → 11.1 | 10.9 → 3.9 | 11.7 → 5.3 | 11.9 → 2.6 |
| BB | 3.4 → 2.3 | 7.4 → 2.4 | 9.6 → 2.7 | 19.3 → 23.5 | 13.7 → 25.9 | 26.7 → 13.1 |
| BC | 4.7 → 3.1 | 11.4 → 5.9 | 17.6 → 15.6 | 12.0 → 7.1 | 13.5 → 25.7 | 13.4 → 3.7 |
| SHBB | 1.5 → 2.0 | 3.0 → 1.3 | 4.0 → 1.7 | 8.8 → 22.8 | 6.2 → 4.5 | 10.4 → 15.6 |

### Selected tier III matchups

| Firing fleet vs target | Original damage | Current damage | Original return | Current return | Original exchange | Current exchange |
|---|---:|---:|---:|---:|---:|---:|
| BB vs BB | 18.92% | 22.72% | 18.92% | 22.72% | 1.00× | 1.00× |
| BB regular vs BB regular | 18.86% | 22.69% | 18.86% | 22.69% | 1.00× | 1.00× |
| BB vs BC | 14.20% | 25.10% | 10.34% | 6.62% | 1.37× | 3.79× |
| BC vs BC | 11.18% | 22.73% | 11.18% | 22.73% | 1.00× | 1.00× |
| BC vs Heavy CL I | 14.07% | 5.00% | 3.04% | 2.52% | 4.63× | 1.98× |
| BC vs Heavy CL III | 13.39% | 15.02% | 3.04% | 2.36% | 4.41× | 6.37× |
| BC vs Heavy CA III | 27.95% | 29.26% | 15.17% | 3.96% | 1.84× | 7.38× |
| BB vs Heavy CA III | 15.33% | 6.17% | 10.59% | 1.63% | 1.45× | 3.80× |
| Heavy CA III vs Heavy CL III | 28.62% | 23.86% | 9.12% | 5.95% | 3.14× | 4.01× |
| Heavy CA III vs Heavy CA III | 32.52% | 12.49% | 32.52% | 12.49% | 1.00× | 1.00× |
| Heavy CL III vs Heavy CL III | 9.81% | 16.18% | 9.81% | 16.18% | 1.00× | 1.00× |
| Heavy CL III vs Mixed CL I | 19.20% | 22.52% | 3.95% | 9.73% | 4.87× | 2.32× |
| Gun DD vs Torpedo DD | 17.88% | 23.44% | 5.74% | 4.77% | 3.11× | 4.92× |
| Torpedo DD vs Heavy CL III | 12.50% | 10.20% | 7.82% | 3.44% | 1.60× | 2.96× |
| Torpedo DD vs Heavy CA III | 27.28% | 10.94% | 9.50% | 2.98% | 2.87× | 3.67× |
| Torpedo DD vs BB regular | 37.61% | 16.81% | 3.68% | 2.94% | 10.23× | 5.72× |
| Torpedo DD vs BB with bulges | 24.46% | 11.14% | 3.04% | 2.05% | 8.04× | 5.44× |
| Torpedo DD vs BC | 25.36% | 18.01% | 4.91% | 1.72% | 5.17× | 10.45× |
| Torpedo DD vs Five-gun SHBB | 53.20% | 15.63% | 1.62% | 1.94% | 32.94× | 8.04× |
| Torp CL II vs BB regular | 21.90% | 11.23% | 4.50% | 1.93% | 4.87× | 5.81× |
| Torpedo cruiser II vs BB regular | 28.73% | 13.83% | 7.13% | 1.69% | 4.03× | 8.18× |
| Torp CA II vs BB regular | 16.77% | 8.30% | 5.24% | 1.31% | 3.20× | 6.32× |
| Five-gun SHBB vs BB | 9.89% | 25.75% | 23.68% | 7.41% | 0.42× | 3.47× |
| Five-gun SHBB vs BC | 7.40% | 4.99% | 10.07% | 2.00% | 0.74× | 2.50× |

## BB torpedo protection

Before the naval changes, unbulged BBs had no module protection and bulges gave 35%. Today's 90% armor bonus loses 10 points per main battery and 5 points per heavy secondary. Bulges add 90 points to the remaining value and halve the sum. A regular four-gun BB therefore has 50% or 70% with bulges. A four-gun BB with a heavy secondary has 45% without bulges. The discussed 80% base is a trial only.

The level III DD launcher changed from 30 to 38 attack. A four-launcher DD went from 144 attack for 2,250 IC to 182.4 for 2,850 IC, exactly 64 attack per 1,000 IC in either case. Protection made gun count and bulges meaningful and kept capital damage in check. Higher hull HP and reduced minimum hit chance also matter. The effect on screens varies. Equal-IC torpedo-only damage to a heavy CL III fell from 11.56% to 9.89% per day, to a heavy CL I from 10.61% to 5.37%, and to a gun DD from 1.83% to 1.33%.

| BB armor base | Four-gun protection | With bulges | Torpedo DD damage/day | With bulges | With fleet-size positioning, bare / bulged |
|---|---:|---:|---:|---:|---:|
| Original equipment | 0% | 35% | 37.61% | 24.46% | 11.55% / 7.51% |
| 90% current | 50% | 70% | 16.81% | 11.14% | 5.16% / 3.42% |
| 80% trial | 40% | 65% | 20.16% | 12.99% | 6.19% / 3.99% |
| 70% trial | 30% | 60% | 23.51% | 14.83% | 7.22% / 4.55% |

These rows use the BB with regular secondaries. The bulged variant replaces one regular secondary. The damage rate includes the DD's small amount of light gunfire. The original and current fleets have different costs and HP. The two trials change only the BB armor protection value.

## Casualties after 72 hours

Each row compares an approximately equal-IC attacking fleet against ten exposed defenders. Values show old → current. The focused fraction is 25% on both sides. “No losses” means neither side lost a ship. A zero in a sample does not rule out a sinking. The design counts change with price.

| Attacker vs defender | Attacker count | Defender HP lost | Attacker HP lost | Mean defenders sunk | No losses |
|---|---:|---:|---:|---:|---:|
| Torpedo DD vs BB regular | 62 → 49 | 32.7% → 14.7% | 7.7% → 6.3% | 0.65 → 0.00 | 11.7% → 76.0% |
| Torpedo DD vs BB with bulges | 63 → 51 | 20.8% → 9.5% | 6.4% → 4.4% | 0.00 → 0.00 | 47.8% → 96.0% |
| Torpedo DD vs Five-gun SHBB | 112 → 60 | 46.6% → 13.8% | 3.3% → 4.2% | 1.08 → 0.00 | 0.2% → 92.6% |
| Torpedo DD vs Heavy CA III | 36 → 28 | 14.6% → 5.9% | 20.0% → 6.5% | 0.00 → 0.00 | 5.8% → 98.9% |
| Torpedo DD vs Heavy CL III | 28 → 24 | 9.8% → 10.9% | 16.4% → 7.4% | 0.00 → 0.00 | 29.8% → 99.4% |
| Torpedo cruiser II vs BB regular | 26 → 23 | 16.1% → 12.5% | 15.6% → 3.6% | 0.00 → 0.00 | 38.5% → 100.0% |
| Torp CL II vs BB regular | 28 → 26 | 10.9% → 6.3% | 9.6% → 4.1% | 0.00 → 0.00 | 74.7% → 100.0% |
| Torp CA II vs BB regular | 25 → 24 | 13.1% → 7.5% | 11.4% → 2.8% | 0.00 → 0.00 | 70.8% → 100.0% |
| BB vs BC | 9 → 9 | 31.3% → 52.4% | 23.2% → 12.5% | 0.53 → 1.47 | 46.9% → 1.2% |
| BB vs BB | 10 → 10 | 38.8% → 45.6% | 38.2% → 45.7% | 0.84 → 1.11 | 3.7% → 0.2% |
| BC vs Heavy CL I | 5 → 5 | 33.0% → 10.4% | 3.4% → 2.9% | 0.67 → 0.00 | 41.7% → 100.0% |
| BC vs Heavy CL III | 5 → 5 | 31.6% → 29.5% | 3.4% → 2.9% | 0.56 → 0.48 | 51.1% → 53.9% |
| BC vs Heavy CA III | 7 → 6 | 63.2% → 56.8% | 22.8% → 7.1% | 2.62 → 1.99 | 2.1% → 3.9% |
| Heavy CA III vs Heavy CL III | 8 → 8 | 66.9% → 51.6% | 15.2% → 11.2% | 3.00 → 1.54 | 0.5% → 5.1% |
| Heavy CA III vs Heavy CA III | 10 → 10 | 61.5% → 25.7% | 61.3% → 25.6% | 2.28 → 0.20 | 0.0% → 63.8% |
| Heavy CL III vs Heavy CL III | 10 → 10 | 20.2% → 32.9% | 20.3% → 32.4% | 0.02 → 0.59 | 95.0% → 14.6% |
| Gun DD vs Torpedo DD | 10 → 12 | 37.2% → 42.6% | 12.3% → 9.9% | 0.84 → 1.03 | 26.9% → 14.6% |

## How to interpret the trials

Each of 17 tier III fights ran 1,000 times per version. The [trial model](../tools/naval_balance/torpedo_trials.py) updates ship counts and positioning every six hours and includes approximate direct critical hits and random damage. It assumes 25% of successful hits concentrate on a selected ship until it sinks. Other hits pick live targets at random. Real focus patterns are unknown. This is a sensitivity test. It excludes retreats, component damage, screening, weather, organization, air power, admirals and mixed fleet composition. The prior [targeting sensitivity analysis](MFU-Cruiser-Armor-2026-12-22.md) shows how the results vary with concentration.

The full opening grid uses the [ship calculator](../tools/naval_balance/check_matchups.py) at tiers II–IV. It excludes critical and random rolls. The two positioning columns per version estimate penalties from relative counts and detection. The four MIO variants use current generic Battle Line heavy hulls with Internal and Super Heavy Shells, cruiser AP and Cruiser Armor Scheme, and no DD designer. Watertight is treated as a relative change to existing protection. The smaller grid uses three DD fits, four CLs, three CAs, three BBs and two BCs per tier, adding one torpedo cruiser and two five-gun SHBBs at III and IV. These are design comparisons, not estimates of multiplayer fleet frequency.

**Recommendation.** Keep the global strength damage setting. Test an 80% BB armor base first, alongside a 70% comparison if more lethality is wanted. Neither affects cruisers or fixes all slow torpedo fights. Keep the low heavy CA mirror damage under review because it was an explicit design goal. No torpedo or global damage changes were made in this audit.
