# MFU naval damage, return fire and losses

22 December 2026

**A torpedo DD fleet now takes 26.5% off ten exposed five-gun super-heavies over three days, up from 13.7%.** The DDs also take more damage. A five-gun SHBB with bulges loses 16.4% over the same period. Heavy secondaries now decide how well battlecruisers fight armored light cruisers.

[8,814 directional comparisons](MFU-Exposure-Matchups-2026-12-22.csv) · [288,000 simulated engagements](MFU-Exposure-Trials-2026-12-22.csv)

The comparison starts from the working MFU balance immediately before this pass. The previous report used an older baseline. No historical damage rate was used as a target.

## What a 2× advantage means

Divide the daily share of enemy fleet HP removed by the daily share of friendly fleet HP lost. A fleet dealing 4% and taking 2% gets the same 2× as one dealing 20% and taking 10%. The second fight causes five times as much damage in both directions. At equal IC, ship cost determines how many hulls and how much total HP each fleet brings.

These are tier III opening rates with the fleet-size and detection effects on positioning. All targets are exposed and there is no designer. Read each row from the first fleet's perspective.

| First fleet vs opponent | Enemy HP lost/day | Own HP lost/day | Exchange |
|---|---:|---:|---:|
| Dedicated torpedo cruiser II vs heavy CL III | 7.0% | 22.7% | 0.31× |
| Three-launcher torpedo CA II vs heavy CL III | 9.9% | 7.8% | 1.27× |
| Torpedo DD vs heavy CL III | 3.8% | 2.7% | 1.41× |
| Torpedo DD vs heavy CA III | 2.7% | 2.3% | 1.17× |
| Heavy CA III vs heavy DD | 3.3% | 0.9% | 3.82× |
| Heavy CA III vs heavy CL III | 20.6% | 4.3% | 4.76× |
| Five-gun SHBB vs heavy CL III | 1.5% | 0.4% | 3.66× |
| Five-gun SHBB vs BB with mixed secondaries | 20.1% | 5.9% | 3.39× |
| Dedicated torpedo cruiser II vs five-gun SHBB | 4.4% | 1.2% | 3.68× |
| Torpedo DD vs five-gun SHBB | 9.3% | 2.0% | 4.57× |

Roman numerals on cruisers identify armor. The dedicated torpedo cruiser carries seven launchers and has 247 HP for 6,151 IC. The heavy CL carries five light cruiser batteries and has 297 HP for 6,851 IC. At equal spending the CL fleet has only 8% more HP. One dedicated cruiser deals 25.3 HP/day to a heavy CL at full positioning, while the CL deals 80.2 HP/day back. In the 72-hour loss trials the CL fleet loses **18.6%** and the dedicated cruiser fleet loses **61.0%**. The three-launcher CA fares better, dealing 26.9% and taking 20.4%. Its guns supply 64% of its opening damage.

With the earlier report's 138 designs, 177 of 1,234 advantages of at least 3× previously dealt under 5% per day at full positioning. Now 46 of 1,126 do. Including positioning, the corresponding counts are 763 of 1,608 before and 564 of 1,408 after. The full CSV adds six BB and BC secondary fits per tier. The 5% cutoff flags slow fights for review. It is not a balance requirement for ships shooting at the wrong target.

## Torpedo destroyers against exposed capitals

Tier III torpedo DDs have four launchers. Each side fires for 72 hours with 25% of hits directed at one target and the rest distributed randomly. The last two columns give the share of trials in which at least one of the ten defending ships sank. The estimates exclude magazine detonations.

| Target | Target HP lost before | Target HP lost now | DD HP lost now | Any target sunk by 72 h | By 120 h |
|---|---:|---:|---:|---:|---:|
| BB, two regular secondaries | 14.7% | 20.5% | 6.3% | 0.25% | 76.1% |
| BB, one regular and one heavy | 16.5% | 23.9% | 2.2% | 5.9% | 96.8% |
| BB, regular and bulges | 9.6% | 12.7% | 4.4% | 0% | 0% |
| BC, one regular and one heavy | 15.8% | 16.9% | 3.0% | 0% | 25.8% |
| SHBB, three guns and bulges | 6.2% | 12.4% | 5.8% | 0% | 0.05% |
| SHBB, five guns and bulges | 8.6% | 16.4% | 5.3% | 0% | 15.0% |
| SHBB, five guns | 13.7% | 26.5% | 5.5% | 17.6% | 99.5% |
| SHBB, seven guns | 18.4% | 35.1% | 5.2% | 79.9% | 100% |
| SHBB, eight guns | 21.3% | 41.8% | 4.3% | 97.5% | 100% |

**What changed on the five-gun SHBB.** Its HP fell from 1,050 to 682.5 and torpedo protection fell from 35% to 18%. At full positioning a successful tier III DD torpedo attack deals 47.9 HP before random variation or criticals, up from 37.9 HP. Holding HP at 1,050 and changing protection alone raises the torpedo-only opening rate after positioning from 4.8% to 6.0% per day. Applying both changes raises it to 9.3%. Return fire also increased from 1.5% to 2.0% per day.

**Concentration matters.** With 60 DDs against ten five-gun SHBBs, randomly distributed hits remove 26.7% in 72 hours and sink no SHBBs in 2,000 trials. Directing 25% of hits at one ship removes 26.5% and sinks at least one in 17.6% of trials. At 50% focus those figures become 26.3% and 99.6%. At 25% focus the 120-hour mean is 1.02 SHBBs sunk out of ten. A high chance of sinking one ship says little about wiping out the fleet.

**The remaining slow fights.** Against the same five-gun SHBB, an ordinary four-launcher CL removes 10.2% in 72 hours, a dedicated torpedo cruiser 12.5%, and a torpedo CA 9.2%. None sank an SHBB in the first 72 hours at 25% focus. Against a regular BB the dedicated cruiser removes 17.4%. Fleet size pushes the cruiser closer to the positioning penalty cap against the costlier SHBB. A global torpedo buff would also help DDs against seven- and eight-gun builds that already take heavy losses.

## Battlecruisers against armored cruisers

The following table repeats the earlier Battle Line comparison at equal IC and full positioning. The BC takes Internal Armor Belt and Super Heavy Shells. The CL takes Cruiser Armor Scheme and cruiser piercing without another belt. The main and secondary columns give fleet HP removed per day by each weapon group after the change.

| BC fit vs heavy CL | Total before | Main guns now | Secondaries now | Total now | Return now | Exchange now |
|---|---:|---:|---:|---:|---:|---:|
| Mixed vs Armor I | 5.20% | 0.84% | 5.86% | 6.70% | 2.57% | 2.61× |
| Mixed vs Armor II | 9.17% | 1.17% | 5.09% | 6.26% | 2.46% | 2.55× |
| Mixed vs Armor III | 15.95% | 1.56% | 3.80% | 5.36% | 2.40% | 2.23× |
| Regular vs Armor III | 15.26% | 1.61% | 0.28% | 1.89% | 2.15% | 0.88× |
| Specialist vs Armor III | 14.34% | 1.24% | 8.57% | 9.81% | 2.23% | 4.40× |

Regular uses four main guns and two regular secondaries. Mixed replaces one regular with a heavy secondary. Specialist uses three main guns, two heavy secondaries and one regular. In the loss trials without designers, these fits remove 3.7%, 12.4% and 25.3% of the Armor III CL fleet in 72 hours. Against heavy CA III they remove 31.7%, 35.0% and 36.5%. The mixed BC loses 53.2% against a BB while dealing 19.0% back. Its higher main piercing makes it more dangerous to a BB than before, when it dealt 12.4%.

The strongest exception is the tier IV heavy CL with Internal Armor Belt. Against that target the mixed BC still gets 57% of damage from main guns. A specialist fit gets 68% from secondaries. A one-main-gun BB with two heavy secondaries also has a favorable exchange against gun cruisers, partly because they do little return damage.

## Changes in MFU

- BC belts now give +20% heavy hit chance and +10% heavy attack, down from +100% and +30%. Their heavy piercing modifiers are +15%, +20% and +35%, up from −20%. This makes the main guns overpenetrate light cruisers. The +50% light attack modifier applies to all light fire on a BC.
- Heavy secondaries have 9 / 11 / 13 light attack and 17 / 21 / 25 piercing. They cost 150 more IC each, add 1.5 visibility, cut speed by 4% and cost 8 percentage points of torpedo protection. Mixing secondaries still averages piercing.
- BB belts start with 70% torpedo protection. BCs retain 90%. Each ordinary heavy battery costs 10 points. A CA's first battery still supplies 20%, with 3 points for each additional one. A five-battery CA goes from 48% to 32%.
- SHBB protection begins at 48% and falls 6 points per main battery. Each gun adds 75 base HP with a −14% HP modifier. Both super-heavy turret variants now contribute 170 to the shared armor average. The five-gun hull goes from 122.5 to 145.8 armor. SHBB piercing falls from 162 to 150 and belt light attack rises from 7 to 14. Less HP can increase vulnerability to aircraft and other damage that bypasses armor.
- The shared super-heavy magazine multiplier falls from 50× to 23× to account for the new HP. In an isolated calculation with no extra critical modifier, a 182.4-attack DD detonation at full positioning and maximum roll deals 1,100.8 HP to the five-gun bare hull and 617.5 to the five-gun bulged hull with 640.5 HP. These are conditional damage examples, not predicted one-shot frequencies.
- Positioning, torpedo launchers, DD and CL hulls, global damage, the piercing curve and designers are unchanged in this pass.

## Reading the files

The grid gives opening damage in percentage points of starting enemy fleet HP per day. Return columns use the shooting fleet's own HP. Weapon columns assume full positioning. Columns marked with positioning include the current MFU size and detection modifiers. A positioning percentage is distinct from its resulting damage multiplier.

The separate loss trials use 72 scenarios per version, 2,000 repetitions each, with tier III designs at approximately equal construction cost. Attacker counts round to whole ships against ten defenders. Six-hour steps include random hits, damage variation, approximate direct criticals, losses and recalculated positioning. The two sides fire before losses take effect. These are model results. No live HOI4 battle was run for this pass. Real targeting, screening, organization, retreats, component damage, MIO bonuses, weather, aircraft and admiral effects can change outcomes.

The [audit script](../tools/naval_balance/exposure_audit.py) uses the existing matchup and loss models. Give it the pre-edit mod tree with `--before` and output files with `--grid` and `--losses`. Use Python 3.12 or later from the mod root.
