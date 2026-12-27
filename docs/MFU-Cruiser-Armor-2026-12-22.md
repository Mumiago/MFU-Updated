# MFU cruiser armor and torpedo lethality · 22 December 2026

> **Later change.** Battle Line now shares Hull Form Trials and its protection choice with cruisers. Only heavy hulls receive the External production discount. The comparisons below record the earlier setup. See the [updated damage audit](MFU-Naval-Damage-2026-12-22.md).

**Applied.** Cruiser Armor I–III now spread visibility and cost across the progression. Armor IV, the piercing curve, heavy hulls, torpedoes, positioning and MIO access are unchanged in this pass.

[Before and after damage grid](MFU-Cruiser-Armor-2026-12-22.csv) · [Short battle trials](MFU-Torpedo-Trials-2026-12-22.csv) · [Battle Line tree](MFU-Battle-Line-Layout.html)

## Cruiser module changes

| Level | Armor before → after | Visibility before → after | IC modifier before → after | Speed modifier |
|---|---:|---:|---:|---:|
| I | 6 → 6.2 | −5 → −4.5 | −5% → −4% | −5% |
| II | 8 → 7.9 | 0 → −2.5 | +5% → +1% | −7.5% |
| III | 10 → 10 | 0 → −0.5 | +5% → +4% | −10% |
| IV | 12 → 12 | 0 → 0 | +5% → +5% | −12.5% |

Previously the first upgrade added five visibility points and ten percentage points of cost, alongside more armor and less speed. Armor II now sits closer to the middle. Lower visibility helps against both torpedoes and gunfire. The modest armor adjustments limit overpenetration changes against thinly armored cruisers.

## Capital fire against cruisers

The tier III ships carry the same modules as in the earlier Battle Line audit. BB and BC use four main batteries, one regular and one heavy secondary, Hull Form Trials, Internal, Primary Battery Layout, Super Heavy Shells, Combat Information Center and Damage Control Crews. The cruiser AP branch includes Cruiser Armor Scheme. Light CA uses one cruiser battery and four extra AA modules. Heavy CA and heavy CL each use five batteries.

**Equal-IC exchange** divides the fraction of cruiser fleet HP lost by the fraction of attacking fleet HP lost at the opening of combat. 1.00× is even. Each cell compares the old and new module values for the same design. These ratios assume equal positioning.

| Attacker → target | Armor I | Armor II | Armor III |
|---|---:|---:|---:|
| BB → light CA | 0.77 → 0.84 | 1.29 → 1.00 | 1.21 → 1.14 |
| BC → light CA | 2.62 → 2.85 | 5.41 → 3.91 | 5.42 → 5.07 |
| BB → heavy CA | 1.78 → 1.89 | 3.99 → 3.06 | 5.23 → 4.94 |
| BC → heavy CA | 4.05 → 4.33 | 7.79 → 5.91 | 8.12 → 7.67 |
| BB → heavy CL | 1.82 → 1.87 | 2.33 → 1.90 | 2.12 → 2.02 |
| BC → heavy CL | 1.95 → 2.12 | 5.50 → 3.90 | 7.40 → 6.95 |
| Torpedo DD → light CA | 1.53 → 1.57 | 3.12 → 2.24 | 3.24 → 3.02 |
| Torpedo DD → heavy CA | 1.76 → 1.88 | 3.38 → 2.56 | 3.53 → 3.33 |
| Torpedo DD → heavy CL | 1.32 → 1.42 | 2.76 → 2.00 | 2.87 → 2.68 |

**Damage per attacking ship per day** below includes main guns and secondaries. This uses the original direct damage convention before random rolls, critical hits and positioning. It assumes constant firing at an exposed target.

| Attacker → target | Armor I | Armor II | Armor III |
|---|---:|---:|---:|
| BB → light CA | 10.2 → 10.9 | 14.0 → 11.8 | 13.1 → 12.7 |
| BC → light CA | 43.4 → 46.3 | 73.8 → 57.6 | 74.1 → 70.6 |
| BB → heavy CA | 18.4 → 19.1 | 34.5 → 28.3 | 45.2 → 43.5 |
| BC → heavy CA | 91.1 → 95.6 | 147.1 → 119.4 | 153.4 → 147.3 |
| BB → heavy CL | 20.3 → 20.5 | 22.0 → 19.2 | 20.0 → 19.3 |
| BC → heavy CL | 31.6 → 33.7 | 75.4 → 57.1 | 101.5 → 96.9 |

### Checks beyond tier III

The linked grid contains 7,050 ordered same-tier pairs in each of three setups. The first has no MIO. The second uses the current generic Battle Line AP cruiser branch and Super Heavy Shells for heavy hulls. The third substitutes High Velocity Guns. DDs have no MIO in this comparison. All 138 designs use the [ship model](../tools/naval_balance/check_matchups.py). As before, tiers II, III and IV benchmark armor up to their matching level.

For each of 2,783 comparisons per setup, change only the target's armor module by one level. A jump counts in either direction, using the larger exchange divided by the smaller. Counts include repeated opponents with different loadouts. They are design checks, not multiplayer frequencies.

| Setup | Mean opening HP loss/day | Steps of at least 1.5× | Steps of at least 2× |
|---|---:|---:|---:|
| No MIO | 9.16% → 9.08% | 547 → 97 | 163 → 46 |
| Super Heavy Shells | 9.13% → 9.05% | 608 → 117 | 196 → 49 |
| High Velocity Guns | 9.00% → 8.93% | 593 → 98 | 185 → 49 |

With Super Heavy Shells, 122 of 3,456 distinct non-mirror pairings change winner. The tier III Armor II heavy CA against the Armor I dedicated torpedo cruiser moves from 0.73× to 1.20×. The largest remaining step is the tier IV heavy CA with Armor IV against dedicated torpedo cruisers. Moving the target from Armor I to II changes the CA's exchange from 0.63× to 2.20×. It was 0.51× to 2.86×. Raising Armor I to 6.8 in a trial reduced this jump further but erased the no-MIO heavy DD's edge over a DD-gun CL with Armor I. Keeping 6.2 preserves that counter.

An additional check installed all four cruiser armor levels on hulls II–IV. With Super Heavy Shells, jumps of 2× or more fell from 207 to 72 across 4,278 comparisons. No standard BB or BC versus CA step reached 2×.

## Cruiser protection choices

Cruisers still receive Cruiser Armor Scheme. The left branch remains a simulation. The table isolates the armor portion of Internal on top of the current scheme. HP, visibility, cost and speed stay fixed. Negative numbers mean the target takes less total damage. Both sides use cruiser AP.

| Tier III CL target | Mixed CL I firing | Heavy CL III firing | One-gun CA I firing | Five-gun CA III firing |
|---|---:|---:|---:|---:|
| Heavy CL I | −15.6% | −8.8% | 0.0% | −1.7% |
| Heavy CL II | −16.5% | −18.4% | −10.7% | 0.0% |
| Heavy CL III | −24.6% | −19.7% | −17.9% | 0.0% |
| DD-gun CL I | −12.2% | −1.7% | −0.4% | **+46.9%** |
| Mixed CL I | −18.5% | −1.3% | −1.6% | **+29.2%** |

Heavy CA guns already pierce most CLs. Additional armor can bring the thinnest CLs out of heavy overpenetration, causing them to take more damage. A heavy CL III with the full Internal package takes 3.4% less damage from a heavy CA III after including the HP, cost and speed effects.

**External Armor Belt.** In 8,000 hypothetical comparisons across tiers II–IV, each cruiser had both gunnery routes tested against the same tier's benchmark opponents. The three protection choices included Hull Form Trials. The table counts the choice giving the best direct exchange. Watertight is modeled as a relative increase to the existing torpedo protection stat.

| Cruiser production discount on External | External | Internal | Watertight |
|---|---:|---:|---:|
| Full 3% | 5,956 | 1,924 | 120 |
| 1% | 3,978 | 2,596 | 1,426 |
| None | 3,302 | 2,858 | 1,840 |

The tier III Armor I light CA with AP prefers full External against 50 of 52 designs. Without the production discount that falls to 24. If cruiser access opens, keep the speed and armor bonuses and reserve the production discount for heavy hulls.

## Do torpedo fleets actually sink BBs?

The earlier 5.72× result compared a torpedo DD's 16.81% damage per day with the 2.94% returned by a regular-secondary BB under equal positioning. That figure alone cannot predict sinkings.

The [trial script](../tools/naval_balance/torpedo_trials.py) runs 2,000 trials per scenario, using ten tier III capital ships, roughly equal industrial cost on the other side, no MIO, and fully exposed targets. The regular BB carries four main guns and two regular secondaries. BB bulges replaces the optional secondary with a bulge. The mixed BB instead uses one heavy and one regular secondary.

For 49 DDs versus ten regular BBs, modeled DD positioning starts at 80%, loses 58 points for ship count and regains 15 from detection. The resulting 37% positioning gives a damage factor of 0.307. The BBs start at 80%, giving 0.78. Each nominal 29.18 HP torpedo hit then deals about 7.6 HP on average before criticals, or about 8.5 with the assumed 12% critical chance. The BB has 616 HP. Concentration of hits matters at least as much as the opening damage ratio.

### After 72 hours against ten regular BBs

The focused share goes to a single selected enemy until it sinks. Other hits pick a random live target. Both sides use the same focused share. This sensitivity range tests uncertainty about target selection.

| Positioning | Focused share | BB fleet HP lost | DD fleet HP lost | At least one BB sunk | No ships sunk on either side |
|---|---:|---:|---:|---:|---:|
| By fleet size | 0% | 14.7% | 6.3% | 0.0% | 100.0% |
| By fleet size | 25% | 14.7% | 6.3% | 0.0% | 75.8% |
| By fleet size | 50% | 14.6% | 6.2% | 4.1% | 5.5% |
| By fleet size | 100% | 14.3% | 5.9% | 99.95% | 0.0% |
| Full on both sides | 0% | 48.0% | 8.1% | 1.55% | 98.4% |

In the 25% focus scenario, the DD fleet loses an average of 0.24 ships by 72 hours. Fewer battles end without sinkings as focus rises, but the DDs often take those first losses. The percentages describe these trials only. Zero observations does not establish impossibility.

### Other torpedo ships after 72 hours

These scenarios use the same 25% focus assumption and fleet-size positioning. The CL, dedicated torpedo cruiser and CA use Armor II with four, seven and three torpedo launchers respectively. Counts round to the nearest whole ship at equal IC.

| Attacker | Count vs regular BB | BB fleet HP lost | Attacker HP lost | Bulged BB fleet HP lost in separate trial |
|---|---:|---:|---:|---:|
| Torpedo DD | 49 | 14.7% | 6.3% | 9.5% |
| Torpedo CL | 26 | 6.3% | 4.1% | 3.7% |
| Dedicated torpedo cruiser | 23 | 12.5% | 3.6% | 7.2% |
| Torpedo CA | 24 | 7.4% | 2.8% | 4.3% |

### BB protection

The BB armor module starts at 90%. Each main battery subtracts 10 percentage points, each heavy secondary another 5. Regular secondaries add no penalty. Bulges add 90 points to the total and halve the sum. They also affect cost, HP and incoming torpedo critical chance. A standard BB requires at least one main gun.

| Main guns | Current | With bulges | Simulated 80% base | Simulated 80% with bulges |
|---|---:|---:|---:|---:|
| 1 | 80% | 85% | 70% | 80% |
| 2 | 70% | 80% | 60% | 75% |
| 3 | 60% | 75% | 50% | 70% |
| 4 | 50% | 70% | 40% | 65% |
| 5 on BB IV | 40% | 65% | 30% | 60% |

Lowering the BB armor base to 80% in the 25% focus trial raised the four-gun BB fleet's 72-hour loss from 14.7% to 17.7%. With bulges, the change was 9.5% to 11.1%. No regular BB sank by 72 hours in either 25% focus sample. At 120 hours the chance of losing a regular BB went from 3.1% to 36.7%. At 50% focus, the 72-hour chance went from 4.1% to 37.8%. These alternative protection values have not been applied.

### Limits

The short trials use six-hour firing intervals with hit probabilities from the mod model, uniform 70–100% damage rolls and approximate direct gun and torpedo criticals. Fleet positioning updates every interval. Surviving ships fire at full strength. There is no screening, retreat, weather, organization, range, air, damage to components or ammunition explosion model. Real fleets can have different target selection and effective positioning. A fleet with escorts also changes torpedo access to capital ships. These estimates have not been measured in-game.

The grid and the short trials answer different questions. Use the grid to compare designs under equal conditions. Use the trials to see how quickly damage could accumulate on individual ships under explicit fleet-size and targeting assumptions.
