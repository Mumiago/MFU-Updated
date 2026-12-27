# MFU naval rebalance · 21 December 2026

**Battleships again counter battlecruisers at all three tested tiers.** The average fraction of starting HP lost per day across the same 225 tier II pairings moved from 7.12% to 7.22%.

[All 7,281 matchups](MFU-Naval-Rebalance-2026-12-21.csv) compare the working tree immediately before these six decisions with the edited files. The [earlier audit](MFU-Naval-Audit-2026-12-21.md) lists the original designs. At equal IC, 3× means the first fleet removes three times the fraction of enemy HP it loses. The comparison assumes exposed targets and equal positioning. The CSV also gives absolute rates, one-on-one exchanges and the earlier positioning scenario.

## Changes in the equal-cost exchange

| First fleet vs target | Tier II before → after | Tier III before → after | Tier IV before → after |
|:---|---:|---:|---:|
| BB mixed vs BC mixed | 3.57× → 3.57× | 2.49× → 3.78× | 0.85× → 3.70× |
| BB regular vs BC regular | 3.60× → 3.60× | 2.50× → 3.80× | 0.84× → 3.72× |
| BC mixed vs Heavy CA | 3.72× → 3.81× | 5.19× → 4.96× | 6.87× → 5.43× |
| SHBB (7) vs BB mixed | 3.90× → 3.90× | 2.88× → 2.66× | 2.13× → 2.34× |
| SHBB (7) vs BC mixed | 4.56× → 4.56× | 10.71× → 4.14× | 6.50× → 3.88× |
| Heavy CA vs Heavy CL | 4.07× → 4.07× | 3.61× → 3.61× | 2.60× → 2.76× |
| Heavy CL vs Gun CL I | 3.70× → 3.70× | 5.12× → 5.12× | 7.26× → 7.26× |
| Gun CL I vs Gun DD | 3.92× → 3.92× | 3.75× → 3.75× | 3.85× → 3.85× |
| Gun DD vs Torp DD | 3.37× → 3.41× | 4.98× → 4.98× | 7.42× → 7.51× |
| Gun DD vs Heavy DD | 7.23× → 6.18× | 9.63× → 7.44× | 12.81× → 9.32× |
| Heavy DD vs Gun CL I | 2.29× → 2.90× | 1.68× → 2.27× | 1.38× → 1.89× |
| Heavy DD vs Heavy CL | 1.82× → 2.22× | 0.89× → 1.15× | 0.75× → 1.03× |
| Torp DD vs Heavy CL | 2.43× → 2.43× | 1.95× → 1.95× | 1.82× → 1.82× |
| Torp DD vs BB regular | 4.35× → 4.35× | 4.73× → 4.73× | 6.15× → 6.15× |
| Torp DD vs BB mixed | 12.42× → 12.42× | 11.81× → 11.81× | 13.74× → 13.74× |

Mixed BBs and BCs carry one ordinary and one heavy secondary. Regular ships use two ordinary secondaries. Main battery counts increase with the hull tier. Heavy CAs and CLs use four, five and six turrets. The SHBB retains seven guns.

## Piercing and armor

- Naval damage and critical chance now use 30 aligned entries. The ten added piercing ratios are 65%, 75%, 85%, 95%, 105%, 115%, 127.5%, 275%, 285% and 295%. All prior endpoints remain in effect.
- Heavy battery III now has 42.5 piercing. Heavy IV and the standard autoloader have 44.5. BB armor III raises heavy piercing by 100%. Guns III and IV on that armor give 85 and 89 piercing. On BC armor they give 28.1 and 29.4.
- BC armor is now 31.5, 32 and 34. SHBB armor gives +86% heavy piercing, keeping its 102.3 piercing in the same overpenetration band against all three BC belts. Additional bonuses can still move a ship across a threshold.

| BB tier | Against BC armor I | Against BC armor II | Against BC armor III | Against matching BC with bulges |
|:---|---:|---:|---:|---:|
| 2 | 3.57× | 3.57× | 3.57× | 4.64× |
| 3 | 3.78× | 3.78× | 3.78× | 4.89× |
| 4 | 2.44× | 2.78× | 3.70× | 4.78× |

## Torpedoes and destroyers

Bulges trade eight percentage points of the HP modifier for torpedo protection, replacing the armor penalty. The 5% cost modifier and protection formula are unchanged. The HP modifier stacks additively, so the percentage loss of final HP varies. A tier II mixed BB drops from 588 to 554.4 HP, stays at 55 armor and gains protection from 55% to 72.5%. The heavy CL keeps 13.2 armor and gains 45% protection.

Two aft launcher slots on the dedicated torpedo cruiser are required. The default fit already fills both. Existing designs that leave those specific slots empty may need the launchers moved into them. Standard cruisers have no new requirement.

Heavy destroyer mounts now add a 2% cost modifier and subtract 3% from the HP modifier per mount, down from 5% and 4% respectively. The piercing and armor values are unchanged. Ordinary gun DDs still have a pronounced advantage, especially at tier IV.

## Verification and limits

The model reproduced every pre-edit ratio in the audit CSV to its stored precision. After the edits, all 111 loadouts passed slot and module checks. The dedicated torpedo hull passed tests with two through seven launchers and failed tests with zero, one or a CA battery. Screening, positioning and Lone Wolf are unchanged.

The figures use MFU’s full-strength gun and torpedo calculations with the audit’s basic technology assumptions. They exclude critical rolls, damage randomness, admirals, doctrines, project rewards, MIO modifiers, aircraft and screening. The positioning scenario uses the original fleet size and detection assumptions. No fresh in-game battles were run.
