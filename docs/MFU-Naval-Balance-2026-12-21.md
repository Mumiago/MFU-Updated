# MFU naval balance · 21 December 2026

## Heavy gun count and torpedo vulnerability

**A five-gun SHBB without bulges loses about 2.7× as much of its starting HP to torpedoes over time as a three-gun SHBB with bulges.** For seven guns the difference reaches 3.3×. These estimates hold incoming torpedo fire constant. They account for evasion, torpedo protection and HP.

Each main battery costs 10 percentage points of torpedo protection. A BB or BC turret adds 2 visibility and a super-heavy turret adds 1.5. Removing turrets also increases speed. The three-gun BB and BC retain their earlier protection and visibility. Gun evasion also improves on builds with a smaller hit profile.

**Reading this table** · Relative hit chance compares the target with one at the torpedo accuracy cap. For example, 81.8% means 18.2% fewer expected hits. The before column uses the preceding bulge balance on exactly the same fit. Damage and hits to sink use a three-launcher level II DD firing at full strength, excluding critical hits, random variation and the DD’s light gun. Hits count successful torpedo salvos.

| Hull | Guns | Bulges | Protection | Relative hit chance | HP/hit before | HP/hit now | Full HP | Hits to sink |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BB | 1 | No | 80.0% | 65.2% | 15.7 | 7.8 | 588 | 76 |
| BB | 2 | No | 70.0% | 82.5% | 15.7 | 11.8 | 588 | 51 |
| BB | 3 | No | 60.0% | 100.0% | 15.7 | 15.7 | 588 | 38 |
| BB | 3 | Yes | 75.0% | 100.0% | 9.8 | 9.8 | 588 | 61 |
| BB | 5 | No | 40.0% | 100.0% | 15.7 | 23.5 | 644 | 28 |
| BB | 5 | Yes | 65.0% | 100.0% | 9.8 | 13.7 | 644 | 47 |
| BC | 1 | No | 80.0% | 57.6% | 15.7 | 7.8 | 546 | 70 |
| BC | 2 | No | 70.0% | 72.0% | 15.7 | 11.8 | 546 | 47 |
| BC | 3 | No | 60.0% | 89.6% | 15.7 | 15.7 | 546 | 35 |
| BC | 3 | Yes | 75.0% | 89.6% | 9.8 | 9.8 | 546 | 56 |
| BC | 5 | No | 40.0% | 100.0% | 15.7 | 23.5 | 598 | 26 |
| BC | 5 | Yes | 65.0% | 100.0% | 9.8 | 13.7 | 598 | 44 |
| SHBB | 1 | No | 80.0% | 50.5% | 19.6 | 7.8 | 870 | 112 |
| SHBB | 2 | No | 70.0% | 64.2% | 19.6 | 11.8 | 915 | 78 |
| SHBB | 3 | No | 60.0% | 81.8% | 19.6 | 15.7 | 960 | 62 |
| SHBB | 3 | Yes | 75.0% | 81.8% | 11.8 | 9.8 | 960 | 99 |
| SHBB | 4 | No | 50.0% | 100.0% | 19.6 | 19.6 | 1005 | 52 |
| SHBB | 4 | Yes | 70.0% | 100.0% | 11.8 | 11.8 | 1005 | 86 |
| SHBB | 5 | No | 40.0% | 100.0% | 19.6 | 23.5 | 1050 | 45 |
| SHBB | 5 | Yes | 65.0% | 100.0% | 11.8 | 13.7 | 1050 | 77 |
| SHBB | 6 | No | 30.0% | 100.0% | 19.6 | 27.4 | 1095 | 40 |
| SHBB | 7 | No | 20.0% | 100.0% | 19.6 | 31.3 | 1140 | 37 |
| SHBB | 7 | Yes | 55.0% | 100.0% | 11.8 | 17.6 | 1140 | 65 |
| SHBB | 8 | No | 10.0% | 100.0% | 19.6 | 35.3 | 1185 | 34 |

The five-gun BB and BC use the 1944 hull because the 1936 hull allows three main batteries. They retain level II modules. For the other standard BB and BC fits, AA fills required slots where a main gun was removed. The bulge replaces the catapult. This isolates the battery change from the option to add other weapons.

### Rare magazine detonation

A super-heavy battery adds a shared magazine that can detonate once. It has a selection weight of 0.1 in the component damage roll, the same as the standard magazine. The game compares this weight against the other components only after a critical hit triggers component damage. Shells can also trigger it. A detonation multiplies the damage of the triggering hit by 50. Bulges reduce the torpedo damage before this multiplier.

An isolated stress test forced the critical and component rolls at normal strength damage with no random damage variation. A three-launcher DD sank full-health five-, six-, seven- and eight-gun SHBBs in a single hit. The three-gun bulged ship took 489.6 of 960 HP. The unbulged four-gun ship took 979.2 of 1,005 HP. The threshold depends on damage, so other launchers, bonuses and rolls can shift it. The forced rolls show what damage is possible. They cannot establish its frequency in normal battles.

A follow-up trial with ordinary damage and critical rolls recorded one super-heavy magazine detonation across 24 battles. A DD inflicted 536.9 HP on the three-gun bulged ship, which survived. No full-health target was sunk in one hit in that sample. The 31,823 records include light gunfire and torpedoes.

The separate controlled trial covered 24 builds, 7,200 ships and 11,088 torpedo hits. All three firing designs had matching torpedo accuracy. The three-gun fits averaged 76.9% of the unbulged five-gun hit rate, with sampling variation. The updated standard comparison below reuses the initial hit counts with revised per-hit damage for the seven- and eight-gun SHBBs. Their profiles remain above the accuracy caps. The CSV’s observed critical damage column records the original run before the turret change.

**Bulges reduce torpedo damage per hit by 37.5% on BBs and 45% on heavy CLs.** At equal production cost, a standard BB has a 1.3× advantage against a bulged BB. A standard heavy CL has a 1.6× advantage against a bulged heavy CL.

**Reading the tables** · A ratio of 4.0× means the first fleet removes four times as much of the opposing fleet’s starting HP as it loses from its own, at equal industrial cost (IC). A ratio of 1.0× means parity. Below 1.0× favors the second fleet. Each of the three ratio columns compares two ships within one balance version. For example, the updated BB removes 14.5% of the opposing BC fleet’s starting HP per day and loses 4.0% of its own.

## Bulges and the gun tradeoff

| Target | HP/hit | With bulges | Reduction | Torp DD vs bare | Torp DD vs bulged | Bare vs bulged |
|---|---:|---:|---:|---:|---:|---:|
| SHBB (7) | 31.3 | 17.6 | 43.8% | 7.6× | 5.3× | 1.5× |
| BB | 15.7 | 9.8 | 37.5% | 4.2× | 3.2× | 1.3× |
| BC | 15.7 | 9.8 | 37.5% | 2.4× | 1.9× | 1.7× |
| CA 4 | 19.6 | 11.8 | 40.0% | 2.4× | 1.8× | 1.6× |
| Heavy CL | 39.2 | 21.5 | 45.0% | 2.4× | 1.6× | 1.6× |
| CA 1 | 31.3 | 17.6 | 43.8% | 1.2× | 0.7× | 1.5× |
| Gun CL I | 39.2 | 21.5 | 45.0% | 0.2× | 0.2× | 1.6× |

HP per hit isolates the torpedo part of a three-launcher DD salvo. The matchup columns include return fire, displacement of a catapult, and the 5% cost modifier. On CA 1 the bulge displaces spare AA instead. All bulged variants take a 20% armor penalty. The last column pits a normal design against its own bulged counterpart. A gun-heavy opponent can gain from the armor loss even if it carries some torpedoes.

## Gun counters

| Equal IC, first ship vs second | Original | Previous | Updated | Inflicted %/day | Taken %/day |
|---|---:|---:|---:|---:|---:|
| SHBB (7) → BB | — | 0.6× | 3.9× | 27.6 | 7.1 |
| SHBB (7) → BC | — | 1.0× | 4.6× | 7.9 | 1.7 |
| SHBB (8) → BB | — | 0.5× | 3.5× | 25.5 | 7.2 |
| SHBB (8) → BC | — | 0.9× | 4.1× | 7.3 | 1.8 |
| BB → BC | 1.6× | 1.3× | 3.6× | 14.5 | 4.0 |
| BC → CA 4 | 1.0× | 4.9× | 3.2× | 12.6 | 3.9 |
| CA 4 → Heavy CL | 2.9× | 3.9× | 4.0× | 16.2 | 4.0 |
| Heavy CL → Gun CL I | 5.1× | 1.3× | 3.7× | 16.2 | 4.4 |
| Heavy CL → Gun CL II | 4.6× | 1.9× | 4.6× | 18.6 | 4.0 |
| Gun CL I → Gun DD | 0.8× | 1.6× | 4.1× | 12.5 | 3.0 |
| Gun DD → Torp DD | 2.4× | 2.5× | 3.6× | 13.6 | 3.8 |

## Torpedoes against exposed targets

| Equal IC, first ship vs second | Original | Previous | Updated | Inflicted %/day | Taken %/day |
|---|---:|---:|---:|---:|---:|
| Torp DD → Gun CL I | 0.9× | 0.5× | 0.2× | 3.4 | 16.6 |
| Torp DD → Gun CL II | 0.9× | 0.8× | 0.5× | 7.0 | 15.0 |
| Torp DD → CL 2 I | 2.3× | 1.1× | 1.4× | 3.9 | 2.8 |
| Torp DD → CL 2 II | 2.2× | 1.9× | 2.5× | 6.4 | 2.5 |
| Torp DD → Mixed CL I | 1.3× | 0.6× | 0.8× | 3.8 | 4.7 |
| Torp DD → Mixed CL II | 1.4× | 1.2× | 1.7× | 7.3 | 4.3 |
| Torp DD → Heavy CL | 1.7× | 2.1× | 2.4× | 9.1 | 3.8 |
| Torp DD → CA 1 | 2.5× | 1.8× | 1.2× | 2.5 | 2.1 |
| Torp DD → CA 2 | 1.9× | 3.4× | 0.9× | 2.3 | 2.7 |
| Torp DD → CA 4 | 2.3× | 9.9× | 2.4× | 7.4 | 3.0 |
| Torp DD → BC | 6.1× | 20.8× | 2.4× | 9.2 | 3.8 |
| Torp DD → BB | 11.6× | 23.7× | 4.2× | 11.0 | 2.6 |
| Torp DD → SHBB (7) | — | 154.1× | 7.6× | 18.9 | 2.5 |
| Torp DD → SHBB (8) | — | 188.0× | 10.4× | 22.0 | 2.1 |

## Torpedo cruisers and other fits

| Equal IC, first ship vs second | Original | Previous | Updated | Inflicted %/day | Taken %/day |
|---|---:|---:|---:|---:|---:|
| Torp CL → Gun CL I | 2.4× | 0.7× | 0.9× | 7.8 | 8.3 |
| Torp CL → Gun CL II | 2.0× | 0.9× | 1.3× | 9.7 | 7.5 |
| Torp CL → CL 2 I | 1.0× | 0.7× | 0.5× | 7.1 | 14.9 |
| Torp CL → CL 2 II | 0.8× | 0.9× | 0.5× | 7.4 | 13.5 |
| Torp CL → Mixed CL I | 1.0× | 0.6× | 0.4× | 7.3 | 16.6 |
| Torp CL → Mixed CL II | 0.8× | 0.8× | 0.5× | 8.1 | 15.1 |
| Torp CL → Heavy CL | 0.6× | 0.7× | 0.4× | 8.3 | 22.0 |
| Torp CL → CA 4 | 0.5× | 0.6× | 0.3× | 5.2 | 18.9 |
| Torp CL → BC | 1.3× | 1.0× | 0.9× | 5.6 | 6.0 |
| Torp CL → BB | 3.4× | 7.8× | 2.0× | 6.2 | 3.0 |
| Torp CL → SHBB (7) | — | 38.6× | 3.5× | 10.4 | 3.0 |
| Heavy CL → CL 2 I | 2.4× | 1.7× | 2.1× | 15.8 | 7.5 |
| Heavy CL → Mixed CL I | 2.3× | 1.3× | 1.9× | 16.7 | 8.8 |
| CL 2 I → Gun DD | 0.4× | 1.0× | 0.9× | 2.1 | 2.3 |
| Mixed CL I → Gun DD | 0.7× | 1.6× | 1.5× | 3.5 | 2.3 |
| CA 4 → Gun DD | 0.9× | 0.3× | 0.7× | 2.3 | 3.3 |
| CA 1 → Heavy CL | 0.8× | 2.6× | 1.5× | 8.4 | 5.4 |
| CA 2 → Heavy CL | 1.3× | 3.3× | 2.1× | 12.0 | 5.7 |
| CA 4 → CA 1 | 1.6× | 1.4× | 2.3× | 8.4 | 3.6 |
| CA 4 → CA 2 | 1.1× | 1.2× | 1.6× | 9.2 | 5.7 |
| BB → CA 1 | 1.0× | 0.5× | 0.6× | 0.7 | 1.2 |
| BB → CA 2 | 0.9× | 0.6× | 0.8× | 1.0 | 1.3 |
| BB → CA 4 | 0.9× | 2.7× | 2.3× | 2.9 | 1.2 |
| BC → CA 1 | 1.9× | 1.3× | 1.4× | 2.8 | 2.0 |
| BC → CA 2 | 1.2× | 1.8× | 1.7× | 4.4 | 2.5 |

The torpedo CL costs 4665.6 IC against 3657.5 for Gun CL I. In a one-on-one estimate the torpedo CL has a 1.5× advantage. At equal IC the matchup is close. The mixed and two-battery CL designs perform differently from the four-gun design.

## Battle pace

| Average starting HP lost per day | Original | Previous | Updated |
|---|---:|---:|---:|
| Controlled damage | 7.2% | 6.2% | 7.1% |
| Critical hits and random damage enabled | 8.6% | 7.5% | 8.3% |

The pace estimate gives the original 15 × 15 combinations equal weight, including same-design encounters. Actual battle length depends on fleet composition, target access, retreats and losses. The damage rate for SHBB (7) against BB is unusually high at 27.6% a day. The SHBB advantage over BC comes more from surviving return fire.

## Test designs

This comparison uses level II hulls and modules where available. AA, fire control, radar and engines use level II. The SHBB uses its unique hull and regular super-heavy turret. Capitals and cruisers use secondaries. A level II catapult fills the designated utility slot where available.

- SHBB (7) carries seven main turrets and a catapult. SHBB (8) uses the catapult slot for an eighth turret. The SHBB bulge comparison uses the seven-turret design.
- BB and BC each carry three main batteries and the BB medium battery. The armor package defines the class.
- CA 1 and CA 2 carry one and two CA turrets with armor I. CA 4 has four turrets with armor II. Spare battery slots on lighter CAs use AA.
- Heavy CL has four CL batteries and armor II. Gun CL uses four destroyer guns. CL 2 has two CL batteries and extra AA. Mixed CL has two CL batteries and two destroyer guns. Roman numerals identify cruiser armor.
- Torp CL has three torpedo launchers, one CL battery and armor II. Gun DD has three guns and one launcher. Torp DD has one gun and three launchers.

| Design | IC | HP | Armor | Speed | Visibility | Torpedo protection | Light attack | Heavy attack | Torpedo attack |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SHBB (7) | 19320.0 | 1140.0 | 88.5 | 12.2 | 33.5 | 20.0% | 44.8 | 259.6 | 0.0 |
| SHBB (8) | 20720.0 | 1185.0 | 90.0 | 10.2 | 35.0 | 10.0% | 38.9 | 257.1 | 0.0 |
| BB | 11560.5 | 588.0 | 55.0 | 22.3 | 33.0 | 60.0% | 41.4 | 88.0 | 0.0 |
| BC | 9909.0 | 546.0 | 31.0 | 25.9 | 34.0 | 60.0% | 43.1 | 105.6 | 0.0 |
| CA 1 | 3988.6 | 271.4 | 16.0 | 30.7 | 15.0 | 20.0% | 37.1 | 0.0 | 17.9 |
| CA 2 | 4575.3 | 285.6 | 17.5 | 29.1 | 17.0 | 30.0% | 53.5 | 0.0 | 17.9 |
| CA 4 | 6376.5 | 292.4 | 22.5 | 25.3 | 26.0 | 50.0% | 86.3 | 0.0 | 17.9 |
| Heavy CL | 4878.9 | 252.0 | 13.2 | 26.5 | 20.0 | 0.0% | 82.8 | 0.0 | 17.9 |
| Gun CL I | 3657.5 | 246.6 | 6.0 | 31.0 | 15.0 | 0.0% | 84.5 | 0.0 | 17.9 |
| Gun CL II | 4042.5 | 246.6 | 8.0 | 30.2 | 20.0 | 0.0% | 84.5 | 0.0 | 17.9 |
| CL 2 I | 3928.9 | 258.0 | 8.6 | 29.8 | 15.0 | 0.0% | 48.3 | 0.0 | 17.9 |
| CL 2 II | 4317.9 | 258.0 | 10.6 | 29.0 | 20.0 | 0.0% | 48.3 | 0.0 | 17.9 |
| Mixed CL I | 4050.1 | 252.7 | 8.6 | 29.1 | 15.0 | 0.0% | 84.5 | 0.0 | 17.9 |
| Mixed CL II | 4451.1 | 252.7 | 10.6 | 28.4 | 20.0 | 0.0% | 84.5 | 0.0 | 17.9 |
| Torp CL | 4665.6 | 222.7 | 9.3 | 28.4 | 20.0 | 0.0% | 31.0 | 0.0 | 158.7 |
| Gun DD | 1710.0 | 131.0 | 2.1 | 38.4 | 14.0 | 60.0% | 41.0 | 0.0 | 40.8 |
| Torp DD | 1970.0 | 116.3 | 2.1 | 37.8 | 14.0 | 60.0% | 13.7 | 0.0 | 122.4 |
| SHBB (7) + bulges | 20128.5 | 1140.0 | 70.8 | 12.2 | 33.5 | 55.0% | 38.9 | 225.0 | 0.0 |
| BB + bulges | 11946.0 | 588.0 | 44.0 | 22.3 | 33.0 | 75.0% | 35.9 | 76.2 | 0.0 |
| BC + bulges | 10317.0 | 546.0 | 24.8 | 25.9 | 34.0 | 75.0% | 37.4 | 93.8 | 0.0 |
| CA 4 + bulges | 6466.0 | 292.4 | 18.0 | 25.3 | 26.0 | 70.0% | 74.8 | 0.0 | 14.9 |
| Heavy CL + bulges | 4904.4 | 252.0 | 10.6 | 26.5 | 20.0 | 45.0% | 71.8 | 0.0 | 14.9 |
| CA 1 + bulges | 4130.3 | 271.4 | 12.8 | 31.0 | 15.0 | 55.0% | 37.1 | 0.0 | 17.9 |
| Gun CL I + bulges | 3700.0 | 246.6 | 4.8 | 31.0 | 15.0 | 45.0% | 73.3 | 0.0 | 14.9 |

## All standard combinations

The row ship’s exchange ratio against each column ship at equal IC is shown below. The [full matchup data](MFU-Naval-Balance-2026-12-21.csv) includes separate damage components, previous values, and all measured bulge combinations. A missing ratio means only one direction of that matchup was sampled.

| First fleet | SHBB (7) | SHBB (8) | BB | BC | CA 1 | CA 2 | CA 4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| SHBB (7) | 1.0× | 1.1× | 3.9× | 4.6× | 0.6× | 0.9× | 4.1× |
| SHBB (8) | 0.9× | 1.0× | 3.5× | 4.1× | 0.5× | 0.7× | 3.4× |
| BB | 0.3× | 0.3× | 1.0× | 3.6× | 0.6× | 0.8× | 2.3× |
| BC | 0.2× | 0.2× | 0.3× | 1.0× | 1.4× | 1.7× | 3.2× |
| CA 1 | 1.6× | 2.0× | 1.6× | 0.7× | 1.0× | 0.7× | 0.4× |
| CA 2 | 1.1× | 1.3× | 1.3× | 0.6× | 1.5× | 1.0× | 0.6× |
| CA 4 | 0.2× | 0.3× | 0.4× | 0.3× | 2.3× | 1.6× | 1.0× |
| Heavy CL | 0.5× | 0.6× | 0.6× | 0.2× | 0.6× | 0.5× | 0.2× |
| Gun CL I | 0.9× | 1.2× | 0.4× | 0.4× | 0.2× | 0.2× | 0.1× |
| Gun CL II | 0.6× | 0.8× | 0.4× | 0.3× | 0.1× | 0.1× | 0.1× |
| CL 2 I | 1.1× | 1.4× | 0.6× | 0.8× | 0.3× | 0.3× | 0.2× |
| CL 2 II | 0.6× | 0.8× | 0.5× | 0.2× | 0.3× | 0.2× | 0.2× |
| Mixed CL I | 1.0× | 1.2× | 0.7× | 0.7× | 0.4× | 0.3× | 0.2× |
| Mixed CL II | 0.6× | 0.7× | 0.5× | 0.2× | 0.4× | 0.2× | 0.2× |
| Torp CL | 3.5× | 4.5× | 2.0× | 0.9× | 0.2× | 0.2× | 0.3× |
| Gun DD | 4.3× | 5.9× | 2.3× | 1.3× | 0.8× | 0.6× | 1.4× |
| Torp DD | 7.6× | 10.4× | 4.2× | 2.4× | 1.2× | 0.9× | 2.4× |

| First fleet | Heavy CL | Gun CL I | Gun CL II | CL 2 I | CL 2 II | Mixed CL I |
|---|---:|---:|---:|---:|---:|---:|
| SHBB (7) | 2.1× | 1.1× | 1.6× | 0.9× | 1.6× | 1.0× |
| SHBB (8) | 1.7× | 0.8× | 1.2× | 0.7× | 1.3× | 0.8× |
| BB | 1.6× | 2.7× | 2.7× | 1.6× | 2.1× | 1.5× |
| BC | 5.1× | 2.8× | 3.2× | 1.3× | 5.0× | 1.5× |
| CA 1 | 1.5× | 5.5× | 7.1× | 2.9× | 3.1× | 2.6× |
| CA 2 | 2.1× | 5.8× | 7.4× | 3.6× | 4.4× | 3.8× |
| CA 4 | 4.0× | 7.2× | 9.2× | 4.6× | 5.6× | 4.8× |
| Heavy CL | 1.0× | 3.7× | 4.6× | 2.1× | 2.2× | 1.9× |
| Gun CL I | 0.3× | 1.0× | 0.7× | 0.6× | 0.6× | 0.4× |
| Gun CL II | 0.2× | 1.5× | 1.0× | 0.5× | 0.5× | 0.4× |
| CL 2 I | 0.5× | 1.6× | 1.9× | 1.0× | 0.9× | 0.9× |
| CL 2 II | 0.5× | 1.8× | 2.1× | 1.1× | 1.0× | 1.1× |
| Mixed CL I | 0.5× | 2.6× | 2.5× | 1.2× | 0.9× | 1.0× |
| Mixed CL II | 0.5× | 2.9× | 2.8× | 1.3× | 1.0× | 1.2× |
| Torp CL | 0.4× | 0.9× | 1.3× | 0.5× | 0.5× | 0.4× |
| Gun DD | 1.4× | 0.2× | 0.3× | 1.1× | 1.7× | 0.7× |
| Torp DD | 2.4× | 0.2× | 0.5× | 1.4× | 2.5× | 0.8× |

| First fleet | Mixed CL II | Torp CL | Gun DD | Torp DD |
|---|---:|---:|---:|---:|
| SHBB (7) | 1.8× | 0.3× | 0.2× | 0.1× |
| SHBB (8) | 1.4× | 0.2× | 0.2× | 0.1× |
| BB | 1.9× | 0.5× | 0.4× | 0.2× |
| BC | 6.3× | 1.1× | 0.8× | 0.4× |
| CA 1 | 2.8× | 4.8× | 1.3× | 0.9× |
| CA 2 | 4.7× | 6.0× | 1.6× | 1.1× |
| CA 4 | 5.8× | 3.6× | 0.7× | 0.4× |
| Heavy CL | 1.9× | 2.7× | 0.7× | 0.4× |
| Gun CL I | 0.3× | 1.1× | 4.1× | 4.9× |
| Gun CL II | 0.4× | 0.8× | 3.1× | 2.2× |
| CL 2 I | 0.8× | 2.1× | 0.9× | 0.7× |
| CL 2 II | 1.0× | 1.8× | 0.6× | 0.4× |
| Mixed CL I | 0.8× | 2.3× | 1.5× | 1.2× |
| Mixed CL II | 1.0× | 1.9× | 0.9× | 0.6× |
| Torp CL | 0.5× | 1.0× | 0.4× | 0.2× |
| Gun DD | 1.1× | 2.7× | 1.0× | 3.6× |
| Torp DD | 1.7× | 4.1× | 0.3× | 1.0× |

## How the results were obtained

- **Original** uses the earlier benchmark before the first balance pass. **Previous** uses the prior MFU pass, with a separate 24,439-record rerun for super-heavies and bulges absent from that benchmark. A dash means no comparable test.
- **Updated** uses HOI4 combat records from an isolated profile. The controlled run used 13,906 ships in 24 simultaneous battles, 415 directed design combinations and 108,852 hit records over 189–191 combat hours. Each engagement had a single target design facing a mixed firing fleet. The test measures damage to exposed targets the weapons can reach.
- The controlled run disabled critical hits and damage variation. Neutral terrain, weather, experience, night and positioning modifiers limit unrelated differences. Strength and organization damage were scaled down to keep ships firing. Reported damage is scaled back up. The profile also boosted naval range to permit the test deployments. These test settings are separate from MFU.
- Hit counts are pooled for weapons with equal accuracy and matching effective target profiles, including targets above the accuracy cap. Per-hit damage is calculated from the fitted stats and checked against the hit records. Per-ship daily damage is multiplied by the target-to-attacker IC ratio and divided by target HP. The first fleet’s daily percentage divided by the second fleet’s gives the exchange ratio. These are estimates for fleets of equal cost derived from per-ship firing data.
- A separate 68,206-record run over 117–119 combat hours enabled critical hits and damage variation. Its pace estimate uses unpooled damage. Individual exchanges can vary substantially. For instance, BC against CA 4 measured 3.2× in the controlled comparison and 4.4× in that separate sample. Screening, doctrines, air support and fleet tactics can change outcomes further.
- The final mod keeps the exposed carrier breakpoint at 22.5 piercing by changing 45 × 0.5 to 75 × 0.3. This stops ordinary high-piercing bonuses from putting destroyers into that damage tier. The controlled ships remain in the same tiers under both cutoffs. The final randomized run loaded the new cutoff. Carrier duels and special-project bonuses were not part of this test.
