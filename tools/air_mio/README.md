# MFU air MIO audit

Reviewed 52 commits from `17b63909b` (exclusive) to `2537ec3b5`, plus the working tree on 17 December 2026. The original comparison contained 78 changed files.

Run `python -B tools/air_mio/test_air_mio.py -v` from the mod root. These static tests check purchase callbacks, parent and exclusion links, fighter research assignments, Focke-Wulf and Mitsubishi restrictions, and Soviet delivery counters. They read the mod directly and require only Python.

## Fighter balance

The table gives additive MIO modifiers in percent. Each row uses a completed legal branch, including applicable cooperation bonuses. The Messerschmitt rows use High-Explosive Shells. The paired Supermarine and Messerschmitt rows show alternative wing paths. Aircraft-specific limits apply. The numbers exclude upgrades, policies, national spirits, doctrine, and operational conditions. They describe late builds, including traits that require later research than the model year.

| Designer and aircraft | Attack | Defence | Agility | Speed | Range | IC cost |
|---|---:|---:|---:|---:|---:|---:|
| Supermarine 1944, attack | +20 | +13 | +49 | +26 | −10 | 0 |
| Supermarine 1944, defence | +13 | +23 | +49 | +26 | −10 | 0 |
| Hawker 1943 | +51 | −15 | +24 | +23.2 | +30 | 0 |
| Messerschmitt 1944, attack | +39 | +40 | −4 | +18 | −20 | +2.5 |
| Messerschmitt 1944, defence | +29 | +45 | +4 | +18 | −20 | +2.5 |
| Focke-Wulf 1943 | +42 | −3 | +22 | +16 | +20 | 0 |
| Lavochkin MiG-3 | −11 | +64 | −2 | +11.5 | 0 | −5 |
| Lavochkin La-5 | +68 | −10 | +17 | +20.5 | −20 | −15 |
| Lavochkin La-7 | +68 | −10 | +17 | +30 | −20 | −10 |
| Yakovlev Yak-9 | +8 | +45 | +45 | +15.5 | +30 | −5 |

**First matchup to test** is the La-5 against both German designers at equal factory investment. Its +10% production capacity and −15% IC cost imply about 29% more planes than the same base model at equal efficiency (1.10 / 0.85). Its +10% efficiency cap can increase the difference over time. Short range and lower defence may offset this in combat. Repeat at equal aircraft counts to separate industrial output from combat effectiveness.

**Carrier CAS** warrants a separate test. The 1943 carrier model has 26.1 defence, 500 range, 24.3 ground attack and 55.8 IC cost. After the CAS rebalance, the land model has 14 defence, 1,100 range, 24.75 ground attack and 52.65 IC cost. Both models use standard air combat exposure. Test a short-range land mission where both cover the zone, then a longer mission. Defence alone cannot establish the casualty ratio.

**Ground support** gained 20% to both base strength and organization damage. The AA reduction coefficient rose from 0.75 to 1.32958. Compare targets with no AA, support AA and heavy AA before drawing conclusions. Fighter engines now give 24% agility and −5% range at two upgrades. Heavy fighter engines give 20% agility at +8% cost. Neither engine gives speed.

## Progression and rewards

The one-off simulation evaluated the scripted effects with mocked country and MIO scopes, level events and state availability. It assumed the formula in the scripts, 200 + 800 × (earned size + 1), with the British factor scaling the fixed 200. It did not run the game engine. The four tests in this folder cover the static wiring.

- Britain's 25 Supermarine and 19 Hawker nodes include mutually exclusive choices. Each paid pick queues half of one partner level. At earned size 3, the ordinary cost is 3,400 and the discounted cost is 1,700 before modifiers. Check that banking three purchases discounts three successive levels. Saving and loading after the first prepayment must preserve its credit exactly once.
- Test both orders for Balanced Flight Controls and Light Controls, then Constant-Speed Propeller and Tempest Wing Tanks. The hidden traits must not grant further partner discounts. Check that Hursley’s cost modifier interacts correctly with an already prepaid level.
- The Soviet counter accepts purchases from Lavochkin, Yakovlev, Ilyushin and Tupolev through 31 December 1938. Four purchases per target yield four civilian factories, four military factories and five stability points. The maximum is 16 of each factory type and 20 stability points before the stability cap. Splitting 16 purchases equally across four available designers costs 35,200 base funds, compared with 112,000 in a single tree. Research, availability, production and funds modifiers determine actual timing.
- Both fighter trees together grant 12 air assemblies, 288 aluminium and 144 rubber at completion. This includes one assembly at purchases 16 and 20 per designer. Block placement, allow a weekly retry and confirm no duplicate buildings. The early plan factories have a separate geographic restriction.
- After Solidify the Aircraft Industry, three partner purchases should pay exactly one level from an empty progress bar. At size zero, expect 333, 333 and 334 funds. Check the same sequence after both hidden traits. Verify that a free completion does not count as a purchase or consume banked points.
- Check the 1939 cutoff across midnight and save/reload. The one-off model passed 40 randomized purchase sequences with technology gates assumed open, both orders for joint rewards, delayed construction, 93 Soviet funding cases and 100 British discount cases.

## Wider review

The changed focus trees introduced no new missing local prerequisites or position collisions in the static comparison. All three air grand doctrines contain the track used by the German and Italian Spanish Civil War rewards. Those rewards assign Dogfighting Experience and grant 160 mastery, bypassing normal player selection. Check the outcome if a different subdoctrine is already assigned.

Canada's new Stable Quality Production unlock uses the US Army Ordnance completion flag. The other Canadian trait with the same display name changes reliability and cost. The new one adds 10% capacity. The Assembly Line of the Empire requires 150 political power without spending it, while Mutual Aid spends 150. Confirm whether the first condition is meant as a reserve. Gibraltar's British focus sets exact levels of 10 air base, 6 AA and 2 radar, which can lower earlier construction.

The review also covered the changes to espionage outcomes, tank and artillery costs, unit strength, naval bases, railway segments, UI and English text. Removed content includes the Soviet CAS mission, the staff assassination operation and the propulsion policy. Use a fresh campaign for balance tests. An existing log reported the removed policy in a save and unresolved US MIO references. The current US organizations are present in the mod.

Both isolated HOI4 1.20.2.1 launch attempts exited during Paradox SDK initialization before producing a fresh game log. The mod descriptor still targets 1.19.0.1. Runtime scope behavior, save persistence, UI rendering, AI choices and actual combat results remain unverified.
