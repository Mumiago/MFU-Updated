# MFU naval balance • 22 December 2026

> The MIO numbers below describe the first balance pass. [The subsequent Battle Line redesign](MFU-Battle-Line-2026-12-22.md) supersedes the trait comparisons. The surface matchups without MIOs still apply.

**A 1940 battleship can now mount Armor IV without researching the 1944 hull.** In an equal-cost BB III duel the upgrade cuts incoming opening damage by 12.3% and leaves outgoing fire unchanged. A five-gun super-heavy now has its larger advantage against battleships. Battlecruisers remain the stronger heavy-cruiser hunters.

[All 7,050 ordered matchups](MFU-Naval-Matchups-2026-12-22.csv) · [88 Battle Line comparisons](MFU-Naval-MIO-2026-12-22.csv) · [Proposed MIO redesign](MFU-Naval-MIO-Proposal-2026-12-22.md)

## Rushing the belt

| Research | Year | Base cost | BB armor | Requirement |
|---|---:|---:|---:|---|
| Heavy Armor II | 1936 | 1.25 | 70 | Earlier armor branch |
| Heavy Armor III | 1940 | 1.25 | 80 | Heavy Armor II |
| Heavy Armor IV | 1942 | 1.00 | 88 | Heavy Armor III |
| BB IV hull | 1944 | 1.30 | Separate belt choice | BB III hull |

The new research is two years earlier and costs 23.1% less at base than the hull. It accepts a 50 naval XP boost. Actual days depend on timing and bonuses. The separate tech unlocks the BB belt only. Armor I comes with the early heavy hull and provides 67 armor. The 67 floor prevents a 162-piercing super-heavy from overpenetrating the oldest BB belt and rewarding a downgrade.

The test ship has four Battery III mounts, one regular and one heavy secondary, fire control III, radar III, AA III, a floatplane and engine III. Both new builds cost **14,322 IC** and have **616 HP**. Armor III and IV have the same resource requirements, speed and HP modifiers. Existing ships keep their own modules. The new III-to-IV conversion costs 3,000 IC at the module level. No refit discount was added.

| BB III facing | Armor III exchange | Armor IV exchange |
|---|---:|---:|
| BB III with Armor III | 1.00× | **1.14×** |
| BB IV with Armor IV | 0.74× | **0.81×** |
| BC III | 3.79× | **4.77×** |
| SHBB with five guns and bulges | 0.332× | **0.337×** |

Against another BB III, 85 piercing clears 80 armor and falls short of 88. Incoming daily HP loss falls from 22.72% to 19.93% while outgoing stays at 22.72%. The ratio is 22.72 / 19.93 = 1.14. A generic High Velocity Guns upgrade takes piercing to 93.5 and restores full penetration. With Primary Battery Layout, Internal Armor Belt and High Velocity Guns on **both** ships, the rushed design leads 1.17×. Against a five-gun SHBB the extra belt alone barely helps. Piercing is the more useful purchase there.

## What to pick at the shipyard

Each percentage is the **change in equal-IC exchange** from adding one trait to a generic BB III with Primary Battery Layout and External Armor Belt. The armor column replaces External with Internal. The target has no MIO. These are relative improvements over the same baseline for each row.

| Target | Super Heavy Shells | High Velocity Guns | Internal Armor Belt | Internal + High Velocity |
|---|---:|---:|---:|---:|
| BB II | **+6.6%** | 0.0% | +20.6% | +20.6% |
| BC III | **+6.6%** | 0.0% | +18.0% | +18.0% |
| Heavy CA III | **+6.2%** | −19.0% | +11.3% | −9.8% |
| Light CA III | **+3.0%** | 0.0% | +7.0% | +7.0% |
| BB III | +6.6% | **+9.5%** | +18.1% | +29.4% |
| BB III with Armor IV | +6.6% | **+14.0%** | +18.1% | +34.7% |
| BB IV | +6.6% | **+14.0%** | +11.4% | +27.0% |
| Five-gun SHBB with bulges | +6.6% | **+20.6%** | +4.7% | +26.3% |

The target's actual belt matters more than the hull year. BB IV gains 0% from extra piercing against an ordinary BB III and 9.5% against a BB III with Armor IV. Extra piercing against heavy CAs can push the shell farther into overpenetration. At tier IV that costs 24.3% for the generic MIO. The US, Japanese and British variants still lose about 6.2% against BC IV with the piercing choice.

The damage and critical hit tables share 91 piercing thresholds. Between piercing equal to armor and 15% above it, damage improves in 2.5-point steps. The damage multiplier then stays at 1.15 through a ratio of 1.5 and reaches 1.20 at 2.0. Overpenetration begins at 2.422 and falls to a 0.24 multiplier at 3.8. The carrier and zero-armor breakpoints stay separate. This explains why 85 piercing against a BC III's 42.5 armor is already enough, while the same gun still gains from more piercing against 80 or 88 armor.

All 88 gun comparisons passed across the generic, US Norfolk, Japanese Kure and British Cammell Laird trees. The British comparison keeps Super Charges constant on both gun branches. Its baseline without a branch is hypothetical. The tests isolate equipment bonuses and exclude national production bonuses. Internal Armor Belt beats External in all 88 tests. This is the main reason to redesign the defensive choice.

## Before and after

Each multiplier compares the fraction of opposing starting HP removed per day with the fraction lost by the first fleet at equal IC. For example, the new SHBB removes 24.66% of a BB III fleet's HP while losing 8.18% of its own. That is a 3.02× exchange. It does not imply a tripling of the ship's attack, a win probability or a time to sink.

| First fleet vs opponent | Tier II before → after | Tier III before → after | Tier IV before → after |
|---|---:|---:|---:|
| BB vs BC | 3.57 → 2.95 | 4.65 → 3.79 | 4.07 → 3.87 |
| SHBB, five guns and bulges vs BB | — | 1.62 → **3.02** | 1.31 → **2.38** |
| SHBB, five guns and bulges vs BC | — | 3.23 → **2.17** | 2.94 → **1.79** |
| BB vs minimum one-gun SHBB | — | 0.61 → **1.97** | 0.67 → **1.96** |
| BC vs heavy CA | 5.50 → 5.94 | 5.88 → 7.81 | 5.33 → 7.29 |
| BB vs heavy CA | 2.11 → 2.66 | 3.25 → 4.01 | 3.90 → 5.17 |
| Heavy CA vs heavy CL | 3.31 → 3.27 | 3.37 → 4.00 | 3.39 → 4.21 |
| Heavy CL vs DD-gun CL with Armor I | 3.76 → 2.06 | 5.18 → 2.79 | 5.82 → 3.09 |
| Heavy CL vs heavy DD | 2.36 → 1.22 | 4.34 → 1.75 | 6.09 → 2.29 |
| DD-gun CL with best armor vs heavy DD | 0.89 → 1.06 | 1.20 → 1.59 | 1.51 → 2.32 |
| Heavy DD vs DD-gun CL with Armor I | 1.42 → 1.19 | 1.50 → 1.14 | 1.49 → 1.07 |
| Heavy DD vs gun DD | 1.91 → 2.07 | 2.28 → 2.59 | 2.39 → 2.57 |
| DD-gun CL with Armor I vs gun DD | 3.48 → 3.12 | 3.75 → 3.53 | 3.85 → 3.61 |
| Gun DD vs torpedo DD | 3.41 → 3.32 | 4.98 → 4.92 | 7.51 → 7.50 |

**Two CL builds now beat heavy DDs in different ways.** At tier III and Armor III the DD-gun CL deals 21.89% and loses 13.73% per day. The medium-light battery CL deals 15.20% and loses 8.69%. The former costs 4,935 IC, the latter 6,906 IC. A full heavy CA costs 8,160 IC. The one-gun CA with Armor I is deliberately cheaper at 4,822 IC. BB III trades at 0.85× against that light CA, while BC III trades at 2.56×.

**Main guns matter for SHBB protection.** The current hull requires a main battery. The cheapest one-gun test has 76.5 armor. Five guns bring that to 122.5. More batteries add armor and HP while cutting torpedo protection and speed. The modeled BB III advantage versus a one-gun SHBB with AA and bulges reaches 2.93×.

| SHBB with tier III support | Armor | Torpedo protection | SHBB vs BB | SHBB vs BC | Torpedo DD vs SHBB |
|---|---:|---:|---:|---:|---:|
| One gun, AA and bulges | 76.5 | 82.5% | 0.34× | 0.22× | 2.30× |
| Three guns and bulges | 110.5 | 72.5% | 1.70× | 1.24× | 3.65× |
| Five guns and bulges | 122.5 | 62.5% | 3.02× | 2.17× | 5.35× |
| Five guns without bulges | 122.5 | 35.0% | 3.47× | 2.50× | 8.04× |
| Seven guns and bulges | 129.0 | 52.5% | 3.33× | 2.56× | 8.28× |
| Seven guns without bulges | 129.0 | 15.0% | 4.39× | 3.37× | 11.23× |

The last column measures the DD's advantage. The seven-gun ship gives up its floatplane to fit bulges. The other bulged designs can retain theirs.

## Torpedo exposure

| Torpedo DD vs target | Tier II before → after | Tier III before → after | Tier IV before → after |
|---|---:|---:|---:|
| BB with two regular secondaries | 4.35 → 5.15 | 4.73 → 5.72 | 6.15 → 7.58 |
| BB with regular and heavy secondaries | 12.75 → 11.73 | 11.80 → 14.89 | 13.74 → 20.63 |
| BB with regular secondary and bulges | 4.21 → 5.10 | 4.39 → **5.44** | 5.42 → **6.88** |
| SHBB with five guns and bulges | — | 2.68 → **5.35** | 2.42 → **4.84** |
| BC with regular and heavy secondaries | 8.06 → 7.89 | 8.01 → 10.45 | 9.34 → 14.17 |
| BC with regular secondary and bulges | 2.76 → 3.40 | 3.00 → 3.80 | 3.83 → 4.98 |
| Heavy CA | 3.02 → 4.79 | 2.43 → 3.89 | 2.04 → 3.28 |
| Heavy CL | 2.40 → 3.98 | 1.90 → 3.16 | 1.75 → 2.79 |

Bulges bring the tier III BB and five-gun SHBB close in exchange. They still take different amounts of damage. The DD removes 11.14% of BB HP and 9.97% of SHBB HP per day. Tier IV remains farther apart. The heavy secondary overpenetrates DDs. Replacing it with bulges also changes return fire, so the exchange difference includes both effects.

The opposite happens against the seven-launcher torpedo cruiser with Armor I. At tier III replacing the heavy secondary with bulges cuts incoming damage from 16.56% to 9.76% per day, but return damage falls from 3.18% to 1.11%. The cruiser advantage grows from 5.21× to 8.78×. Test this in a screened mixed fleet before changing shared torpedo launchers. Their stats and fleet positioning were left alone.

## Pace, scope and reproducibility

Mean opening HP loss across the entire grid rose from 8.75% to 9.16% per day, a **4.7% relative increase**. By tier the relative changes are −0.02%, +6.94% and +3.96%. Each ordered pairing has equal weight. More variants at later tiers give those tiers more weight. Tier IV mirror duels moved in different directions. BBs slowed from 37.13% to 32.68% per day, BCs accelerated from 27.80% to 38.07% and heavy DDs from 20.49% to 32.52%.

The comparison uses a snapshot of the working files immediately before this pass. It covers 25 tier II, 52 tier III and 61 tier IV loadouts, including reverse matchups and mirrors. The pre-edit tier IV BB uses its then-best belt, Armor III. The current standard tier IV BB assumes separate Armor IV research. The five-gun SHBB uses the same hull across tiers with updated support modules. A label such as A3 indicates Armor III. Heavy cruisers and heavy CLs in the tables carry a full main battery and same-tier armor unless specified.

The [calculator](../tools/naval_balance/check_matchups.py) reads module slots, equipment stats, basic gunnery and torpedo tech, hit profiles, cooldowns and the damage curve. It checks slot compatibility and count limits. It uses expected opening direct damage on exposed targets at equal positioning. It excludes critical rolls, damage accumulation, screening, target allocation, weather, doctrines, aircraft, admirals and retreat. Mixed fleet outcomes and in-game UI rendering remain untested.

Run `python tools/naval_balance/check_matchups.py --check` from the mod root to check the current tech path, BB III upgrade, gun choices and capital counters. Add `--mio results.csv` for current MIO data. For a fresh before/after comparison, save the pre-edit common folder under a separate root, then supply `--before PATH_TO_ROOT --csv matchups.csv`. The two included CSVs preserve this pass's comparison.
