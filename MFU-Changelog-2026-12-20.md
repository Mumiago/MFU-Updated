# MFU changelog · 20 December 2026

**Start a new campaign.** Romania’s focus tree changed from 91 to 145 focuses. Older saves can reference 74 removed focus IDs.

Values read **18 December → 20 December** unless a different date is shown. IC is production cost. CIV and MIL mean civilian and military factories. Research bonuses are listed per use.

## Air combat

### Heavy fighters at night

**1938 → 1940 changes night performance at the same IC cost.** Both models have 89 air attack, 7.2 air defense, 515 km/h speed, 1,400 km range, 17.25 agility and 87.21 IC cost. The 1940 model adds **100% night penalty reduction**. The 1942 and 1944 models keep that reduction and increase the base stats.

At full darkness, the general air attack modifier changes from **−50% to −100%**. To isolate its effect, let A be base air attack and R the fraction of the night penalty removed. The new attack contribution is **A × [1 − 1.00 × (1 − R)] = A × R**.

| Aircraft and equipment | Day attack | Penalty removed | Attack after this modifier alone |
|---|---:|---:|---:|
| 1938 heavy fighter, no reduction | 89 | 0% | 0 |
| 1938 heavy fighter, Miniaturized Radar | 89 | 20% | 17.8 |
| 1940 heavy fighter | 89 | 100% | 89 |
| 1942 heavy fighter | 106 | 100% | 106 |
| 1944 heavy fighter | 120 | 100% | 120 |

Under these assumptions the 1940 model retains **89 attack** at full darkness, **5×** the 1938 model’s 17.8 with Miniaturized Radar. A **100% penalty reduction** restores the daytime attack value. It gives **0% extra attack** above that value. A zero in the table applies only to the base attack term. Other combat modifiers, target detection, agility, defense and mission efficiency still affect losses.

**Research order.** The 1940 heavy fighter requires both the 1938 model and **Basic Aircraft Interception Radar**, a **1941** technology gated by the Radar special project. This applies to the generic, British, German, Soviet and US trees. Basic Radar unlocks research. The **aircraft model** supplies the reduction, so researching the 1940 model leaves existing 1938 aircraft unchanged.

### Heavy fighter base stats

| Model | Air attack | Air defense | Speed (km/h) | Range (km) | Agility | IC |
|---|---:|---:|---:|---:|---:|---:|
| 1936 | 74.60 → 79 | 6.16 → 6.5 | 460 → 480 | 1,000 → 1,100 | 15 → 15.75 | 79.52 |
| 1938 | 84.17 → 89 | 6.825 → 7.2 | 500 → 515 | 1,300 → 1,400 | 16.5 → 17.25 | 84.65 → 87.21 |
| 1940 | 93.85 → 89 | 7.56 → 7.2 | 530 → 515 | 1,500 → 1,400 | 18 → 17.25 | 89.77 → 87.21 |
| 1942 | 103.63 → 106 | 8.085 | 560 | 1,700 | 19.5 | 94.91 |
| 1944 | 113.49 → 120 | 8.61 | 600 | 1,900 | 21 | 100.03 |

- Relative to 1940, the 1942 model gives **+19.1% attack for +8.8% IC**, or **+9.4% attack per IC**. The 1944 model gives **+34.8% attack for +14.7% IC**, or **+17.6% attack per IC**. Range increases by **300 km** and **500 km** respectively.
- Both the 1938 and 1940 models now have **1.03 air superiority**, **0.04465 fuel use**, **0.01375 supply use** and **40.172 lend-lease cost**.
- **Miniaturized Aircraft Interception Radar** adds **+5% interception detection** and **+5% heavy fighter speed** day and night. Its speed bonus alone takes the 1940 model from **515 to 540.75 km/h**. It keeps **20% general night penalty reduction** and requires Basic Radar, Centimetric Radar and the Cavity Magnetron project. Basic Radar loses its former 20% general reduction. Both radar technologies retain their separate 20% weather penalty reductions.

### Detection, defense and bombing

| Setting | Old | New | Effect |
|---|---:|---:|---|
| Full-darkness air defense modifier | 0% | +15% | Applied on its own, this takes 10 defense to 11.5. |
| Strategic bombing visibility at night | 0% | −100% | Cancels the existing +100% mission modifier. With only these two terms, visibility goes from 2× base by day to 1× at night. |
| Highest wing experience tier, night penalty reduction | 15% | 0% | Veteran wings lose this independent source of reduction. |
| Air combat damage scale | 0.30 | 0.33 | +10% to the damage coefficient for both sides, day and night. |
| Escort factor | 6 | 3 | −50% to the base coefficient. |
| Escort attack factor | 1.8 | 10.01 | The coefficient on air attack rises to 5.56× its previous value. |
| Enemy air superiority defense curve | 75 | 125 | The maximum reduction stays at 45%. |

- The general night detection modifier remains **−30%**. A heavy fighter can retain its attack against detected targets and still intercept fewer aircraft. Night bombing targeting remains **−50%**. The separate CAS damage multiplier in night land combat stays at **0.5**.
- **Ground Scanning Radar** replaces −30% strategic bombing visibility with **+10% ground bombing targeting**.
- **Night Bombing** replaces −20% strategic bombing visibility and −20% general night penalty with **20% strategic bomber night penalty reduction** on selection and **15 percentage points more** at mastery. Together these give **35%** for strategic bombers. Fighters receive **0%** from this doctrine.
- **Air Reformers I–III** gain **+15% air mastery** each. The Night Operations expert changes from **40% general night penalty reduction** to **20% for strategic bombers only**.

### Close air support

| Land-based CAS | 1935 | 1937 | 1939 | 1941 | 1943 | 1945 |
|---|---:|---:|---:|---:|---:|---:|
| Old air defense | 6.7 | 6.85 | 7.35 | 7.9 | 8.45 | 11.05 |
| New air defense | 10 | 11 | 12 | 13 | 14 | 15 |
| Old visibility modifier | −36.9% | −33.7% | −33% | −34.6% | −34.6% | −35.2% |
| New visibility modifier | 0% | 0% | 0% | 0% | 0% | 0% |

For 1939 CAS, **7.35 → 12** means **+63.3% defense**. The visibility multiplier rises from **0.67 → 1.00**, a **49.3% increase** relative to the old value. The higher defense applies once attacked, while the higher visibility affects how many aircraft can be detected.

### Divisional AA against CAS · 23 November → 20 December

**Direct CAS damage breaks even at about 35 AA.** At the same AA as on 23 November, divisions below that point take more direct CAS damage. Divisions above it take less. This applies to both strength and organization damage for the same total ground attack.

The 23 November baseline already includes the CAS ground attack reduction. The relevant values stayed unchanged through 16 December. All six land CAS models have the same ground attack and IC cost at both endpoints. For example, 1939 CAS has **19.35 ground attack and 49.95 IC** in both versions. The damage coefficients rose **20%** on 17 December, so **equal aircraft count and equal IC give the same comparison** for a given stock model.

| Input | 23 Nov | 18 Dec | 20 Dec |
|---|---:|---:|---:|
| Strength damage coefficient | 0.026 | 0.0312 | 0.0312 |
| Organization damage coefficient | 0.016 | 0.0192 | 0.0192 |
| AA defense factor | 0.45 | 0.45 | 0.45 |
| AA damage reduction factor | 0.75 | 1.32958 | 1.32958 |
| Curve steepness | 75 | 75 | 125 |
| Configured reduction cap | 70% | 70% | 70% |
| Maximum approached by the curve | 33.75% | 59.83% | 59.83% |

#### How much AA replaces the old value?

At **20 AA**, the old division blocked **18.36%**. Today **14.52 AA** matches that percentage, but **27.39 AA** is needed to take the same damage after the 20% base increase. Keeping 20 AA gives **24.96% reduction**. For every 100 damage before AA in November, the division took **81.64** then and takes **90.05** now, a **10.30% increase**.

The first three percentage columns use the same AA in all versions. The next two columns show how much AA is needed **today** to match the November division. The last column compares damage at unchanged AA. Positive values mean more damage taken.

| AA | 23 Nov reduction | 18 Dec reduction | 20 Dec reduction | AA for same reduction | AA for same damage | Damage change vs Nov |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.00% | 0.00% | 0.00% | 0.00 | 13.26 | +20.00% |
| 5 | 4.38% | 7.76% | 4.91% | 4.60 | 16.04 | +19.33% |
| 10 | 10.01% | 17.75% | 12.08% | 8.58 | 20.05 | +17.24% |
| 15 | 14.73% | 26.12% | 18.98% | 11.86 | 23.94 | +14.02% |
| 20 | 18.36% | 32.54% | 24.96% | 14.52 | 27.39 | +10.30% |
| 21 | 18.97% | 33.63% | 26.03% | 14.99 | 28.03 | +9.55% |
| 23 | 20.09% | 35.62% | 28.05% | 15.86 | 29.23 | +8.05% |
| 25 | 21.09% | 37.39% | 29.92% | 16.67 | 30.36 | +6.58% |
| 30 | 23.17% | 41.08% | 33.98% | 18.41 | 32.88 | +3.12% |
| 35 | 24.78% | 43.92% | 37.31% | 19.84 | 35.01 | +0.01% |
| 40 | 26.03% | 46.15% | 40.04% | 21.01 | 36.81 | −2.73% |
| 45 | 27.03% | 47.92% | 42.31% | 21.98 | 38.34 | −5.12% |
| 50 | 27.84% | 49.36% | 44.20% | 22.79 | 39.65 | −7.21% |
| 55 | 28.51% | 50.54% | 45.80% | 23.48 | 40.77 | −9.02% |
| 60 | 29.06% | 51.52% | 47.15% | 24.06 | 41.75 | −10.60% |
| 70 | 29.92% | 53.04% | 49.31% | 25.00 | 43.33 | −13.20% |
| 75 | 30.26% | 53.64% | 50.17% | 25.38 | 43.98 | −14.27% |
| 80 | 30.55% | 54.15% | 50.93% | 25.71 | 44.55 | −15.22% |
| 90 | 31.02% | 55.00% | 52.19% | 26.27 | 45.51 | −16.82% |
| 100 | 31.40% | 55.66% | 53.18% | 26.71 | 46.29 | −18.11% |
| 120 | 31.93% | 56.60% | 54.64% | 27.35 | 47.43 | −20.03% |
| 150 | 32.43% | 57.48% | 56.02% | 27.97 | 48.55 | −21.90% |

#### AA required for a target reduction

| Target reduction | 23 Nov AA | 18 Dec AA | 20 Dec AA |
|---:|---:|---:|---:|
| 10% | 9.99 | 6.10 | 8.57 |
| 15% | 15.33 | 8.57 | 12.05 |
| 20% | 22.83 | 11.24 | 15.79 |
| 25% | 35.81 | 14.26 | 20.04 |
| 30% | 71.14 | 17.85 | 25.09 |
| 35% | — | 22.36 | 31.43 |
| 40% | — | 28.39 | 39.91 |
| 45% | — | 37.27 | 52.40 |
| 50% | — | 52.60 | 73.94 |
| 55% | — | 90.00 | 126.52 |
| 60% | — | — | — |
| 70% | — | — | — |

- A dash means the target is unreachable through divisional AA alone. **55% reduction** took **90.00 AA** on 18 December and takes **126.52 AA** today. The **70% configured cap** is above all three curves.
- The 20 December steepness change alone raises the AA requirement for a given reduction by **(125 / 75)^(2/3) − 1 = 40.57%** relative to 18 December. The 17 December increase in the reduction factor still gives more protection per AA point than in November.

#### Calculation

- A is effective air attack in combat. With X = A^1.5, reduction is **R = min(0.70, 0.45 × factor × X / (X + steepness))**. The curves approach 0.45 × 0.75 = **33.75%** and 0.45 × 1.32958 = **59.8311%**.
- For a target reduction r expressed as a fraction below the limit, **AA required = [steepness × r / (0.45 × factor − r)]^(2/3)**. Thresholds are rounded to two decimals. Round up when choosing whole AA points.
- **Damage today / damage in November = 1.20 × (1 − R today) / (1 − R November)**. To take the same damage, the required new reduction is **1 − (1 − R November) / 1.20**.
- These are estimates for direct CAS damage to ground units with the same aircraft, mission efficiency, modifiers, target and weather. AA shootdowns and the effects of enemy air superiority on ground combat stats are separate calculations.

## Piercing and armor

Division piercing changed from **0.15 × highest + 0.85 × average** to **100% of the average**. Tank gun piercing stays at the previous values.

| Equipment, in tier order | Old piercing | New piercing |
|---|---:|---:|
| Anti-tank I–IV | 70 / 105 / 140 / 165 | 100 / 150 / 265 / 310 |
| Smoothbore anti-tank | 140 | 265 |
| Anti-tank guided missiles | 220 | 415 |
| Heavy AA I–III | 90 / 145 / 190 | 145 / 235 / 310 |

### Effect of adding AT to a 30-width division

For a simplified comparison, use **15 two-width battalions** with 10 piercing each, no support companies and no other bonuses. Replace one battalion at a time with 1941 Heavy AT. The example uses its equipment piercing as the battalion input, **140 → 265**.

| Heavy AT battalions | Old division piercing | New division piercing | Difference |
|---:|---:|---:|---:|
| 0 | 10.00 | 10.00 | 0.00 |
| 1 | 36.87 | 27.00 | −9.87 |
| 2 | 44.23 | 44.00 | −0.23 |
| 3 | 51.60 | 61.00 | +9.40 |
| 4 | 58.97 | 78.00 | +19.03 |

Previously the first AT battalion raised both the highest value and the average. With the new formula, **each replacement adds (265 − 10) / 15 = 17 piercing**. In this example one AT battalion gives less piercing than before, two are nearly equal and three or more give more. The crossover depends on the other battalions and support companies.

### Anti-tank and heavy AA

- **Heavy Anti-Tank (1941)** changes the movement modifier for line and motorized AT from **−10% → −20%** in forests, hills, desert hills, mountains, jungles, marshes and river crossings. This technology leaves plains and support AT unchanged. The alternative **Anti-Tank Barrel and Ammunition Upgrade** avoids the movement penalty and gives line and motorized AT **+20% piercing and +10% hard attack**.
- **Armor Piercing Discarding Sabot Ammunition** changes from **+30% → +20% piercing** in the standard artillery MIO tree. The heavy artillery tree and Poland’s separate version already gave +20%. On a 265-piercing gun the new bonus alone gives **265 × 1.20 = 318**.
- **Towed heavy AA** base speed drops from **5.04 → 3 km/h**. The battalion uses the 8 km/h truck speed with a **−62.5%** modifier, so **8 × 0.375 = 3**. A division limited by that battalion has a 3 km/h base maximum. Motorized heavy AA stays at **7.04 km/h**.
- **1936 heavy AA** air attack **11 → 13**, cost **13 → 14 IC**. **1941 heavy AA** air attack **12 → 14**, cost **15.4 → 16.4 IC**. Both line variants need 12 guns, so either model costs **12 more IC per battalion** with transport unchanged.

### Tank chassis

**39 chassis** gain base armor. Each percentage compares that year’s chassis with its own previous value. The increases do not compound across years. Modules and designer bonuses are excluded.

| Chassis | 1942 (+20%) | 1943 (+25%) | 1944 (+30%) | 1945 (+35%) |
|---|---:|---:|---:|---:|
| Light | 18.9 → 22.68 | 19.6 → 24.5 | — | — |
| Medium | 26.6 → 31.92 | 27.3 → 34.125 | 28 → 36.4 | 28.7 → 38.745 |
| Heavy | 37.1 → 44.52 | 37.8 → 47.25 | 38.5 → 50.05 | 39.2 → 52.92 |
| Super-heavy | 46.2 → 55.44 | — | 47.6 → 61.88 | — |

The US 1943 light chassis (M24 Chaffee) goes from **20.3 → 25.375**. A 1945 heavy chassis gains **13.72 base armor** while its gun keeps the same piercing. With the same modules, the chassis change therefore favors armor over piercing.

## Designers and production

- **Experimental Development Teams** research bonus **+30% → +20%**. Germany’s **Alkett** research trait also changes from **+30% → +20%**.
- **Artillery designers** refund **300 funds × completed traits in the other three branches** on each eligible purchase. The four branches are **artillery**, **infantry and field guns**, **AT** and **AA including heavy AA**. Rocket artillery counts as artillery. Built for Rapid Fire counts as a field gun trait. The initial trait and purchases in the same branch contribute zero. Buying an AT trait with 3 artillery, 2 field gun and 1 AA traits returns **6 × 300 = 1,800 funds**.
- **Synthetic oil and rubber refinery construction cost** starts at **+2,000%** for the US, UK and affected Allies. The previous US and UK penalty was +600%, and Australia, Canada and France had +1,000%. The shared penalty drops to **+600% in January 1942**, then falls by **50 percentage points per month** after 1 June 1942 until it reaches 0%. A +2,000% penalty makes construction cost **21× base**. At +600% it costs **7× base**.

## Lend-lease requests

Requests are enabled between human players. The following limits apply to either side.

| Country | Requirement |
|---|---|
| France | Refus Absurde |
| Poland | Not Yet Lost! |
| USSR | The Great Patriotic War |
| Republican Spain | Spanish Civil War over |
| China, Communist China, Portugal, Nationalist Spain, Ethiopia | Requests disabled |

Requests are also blocked when the other side has the Advanced Counter-Artillery idea.

## United States

### Economy and decisions

| Change | Old | New |
|---|---:|---:|
| Starting factory output modifier | +30% | +10% |
| Starting MIL construction speed modifier | 0% | −20% |
| Expand Public Works, MIL construction speed | +10% | +20% |
| Amortization Law, MIL construction speed | +25% | +10% |
| Keynesian Economic Recovery | 100 PP | 200 PP |
| Expand Federal Relief | 50 PP | 75 PP |
| Successful WPA Programme and Flood Barrier | 15 PP | 10 PP before Defund, 30 PP after |
| Successful WPA Programme duration | 45 days | 45 days before Defund, 50 days after |
| Industrial Mobilizer, production efficiency growth | +20% | +60% |
| Baruch, immediate MIL construction cost | −25% | −10% |

- Both WPA decisions cost **3,000 manpower**. Flood Barrier stays at **45 days**. Canceling a project frees one of the **2** shared slots. Only pre-Defund PP spending counts toward the refund.
- **Henderson** converts **1 CIV → 2 MIL** per full group of **3** completed WPA states each month, previously **4**. States finished after Defund count half. Conversions run for **12 months** while he is active and require CIVs in eligible states. For example, 5 early states plus 1 late state count as 5.5 and give **1 conversion per month**. With 2 late states the total reaches 6 and gives **2 conversions per month**. He returns to his normal role after 12 months.
- **Baruch** adds **1 percentage point** of factory output and cuts MIL construction costs by **1 point** per month. Up to 25 relief efforts, the limits are **+45% output** and **−15% extra cost**. Each further relief lowers the output limit by 1 point, minimum +10%, and reduces the extra discount by 0.5 points, minimum 0%.
- **Keynesian Militarism** now applies its MIL construction bonuses to the active economy modifier.
- **Restore Allied Market Access** costs **0 PP** and is available to a human US player at peace.

### Sound Money

Defund New Deal Programs now uses five relief brackets. Previously the bonuses declined with every relief effort up to 50. The table shows extra output and efficiency cap points and the maximum consumer goods reduction, rounded to two decimals. The consumer goods reduction accumulates at up to **0.3 percentage points per month from February 1940**.

| Relief efforts at Defund | Factory output | Efficiency cap | Consumer goods |
|---|---:|---:|---:|
| 0–15 | +47.25% | +20.25% | −13.50% |
| 16–25 | +35.44% | +15.19% | −10.13% |
| 26–35 | +23.63% | +10.13% | −6.75% |
| 36–45 | +11.81% | +5.06% | −3.38% |
| 46+ | 0% | 0% | 0% |

### War and military focuses

- **Office of the President** gives **25 points toward Interventionism** before Infamy or **15 toward War Enthusiasm** afterward.
- **War Weariness** now cuts factory output by **3% / 6% / 9% / 12%** at the four tiers starting at 10% / 30% / 60% / 90% weariness.
- **In the Shadow of the Wehrmacht** changes attack against Germany from **−15% → −30%**. Defense stays **−15%**. It starts with Infamy before January 1943. It ends when the US gains its first qualifying Pacific objective above the starting level of **8**, or in **January 1943**. War Powers Act and Kasserine Pass no longer control it.
- **Superb Weapons** now applies **+5% army recovery** and **+10% CAS mission efficiency** to the correct stats.
- **Modernize Aircraft Designs** gives **100 → 180 air XP**. **Eighth Army Airforce** and **Swarm the Skies** each give **2 → 1 Aircraft Industry upgrades**, reducing the cost bonus from 4% to 2% each. Swarm also gives **2,400 funds each** to North American Aviation and Lockheed.
- **28** Pacific garrisons now use the same template as the other **212**. Chaffee’s two armored divisions use the division template’s naming rules.

## Romania

### Politics and industry

- **91 → 145 national focuses**. Choose the Crown or the Legion. Faction entry starts locked. The Legion unlocks it through **National Resurrection Pact** after **1 October 1937**, with more than **10 points** on the Legion side if the balance is active. The Crown’s **Forward Base for the Balkan Campaign** costs **25 PP** and requires Greece at war with Germany or Italy, or the USSR at war with Germany or Romania. With the political balance active, the Crown must lead by more than **10 points**.
- **Camarilla** starts at **20/100**. Every 10 corruption gives **+2% PP gain** and **−3% stability**. Base growth is **+1 per week**. Cult of Personality caps corruption at **60**. A purge costs **75 PP and 3% stability** for **−15** corruption. A gala gives **60 PP** for **+15** corruption. Buying loyalties gives **+5% stability** for **+15** corruption.
- **Royal Foundation** or **Nationalization of the Credit Sector** grants **1 research slot** on the respective path. Royal Foundation cuts **45 days** from each of Radar, Expand SET and Subsidise Resita.
- **Spiritual Autarchy** gives **+15% MIL construction speed, +3% output, +2% consumer goods**. **A Corporative State** gives **+5% CIV construction speed, −2% consumer goods**.
- **Legion work projects** use **2 CIVs**. Roads cost **15 PP, 2,000 manpower and 30 days**. A CIV or MIL costs **35 PP, 5,000 manpower and 60 days**. Each finished project reduces consumer goods by **0.2 percentage points**. The CIV limit rises from **4 to 8** with Relief Works. The MIL limit is **5**.
- **ACEX** offers six concessions. Each costs **25 PP and 10 CIVs for 60 days**, up to **3 uses each**. Per use, the two oil concessions give **14 oil each**. The other four give **30 steel, 8 chromium, 16 aluminum or 8 tungsten**.
- **SOIA** gives **1 synthetic oil refinery**. Chemical Works uses **10 CIVs for 120 days** to add **3 oil and 3 rubber plants**.
- The Wohlthat agreement reduces German consumer goods by **1.5 points** and the National Resurrection Pact adds **5% German factory output** while the MEFO trade conditions apply.
- The economic protection decree starts **8 automatic focuses**, one every **35 days**. Industry balance decisions move **10 / 20 / 30 points** toward Romanian control for **50 / 100 / 150 PP**, or German control for **25 / 50 / 75 PP**.

| Industry control, low / medium / high | Effects by tier |
|---|---|
| Romanian control | Stability +6 / +10 / +16%, construction speed +5 / +10 / +15%, local resources +5% at the highest tier |
| German control, effects on Romania | Stability and war support −9 / −18 / −30%, factory output −2.5 / −5 / −10%, efficiency cap −1.5 / −3 / −10%, daily PP 0 / −0.10 / −0.15 |
| German control, effects on Germany | Factory output +2 / +4 / +6%, efficiency cap +1 / +2 / +3% |

### Army and air force

- **Volunteers in Spain** allows volunteer deployment from the start. Honoring the Crusade adds **1 volunteer division** to the limit and **0.07 daily army XP**.
- **Officer Corps** starts at **−15% organization, −35% army XP gain and −2% army attack**. Reform the Army gives **+5% army XP gain** and **−50% leader cost**. Rationalise the Chain of Command adds **+35% army XP gain**. Divisional Reorganisation adds **+15% organization, +0.5 flat organization and 50 army XP**.
- **German doctrine path** includes **+10% tank breakthrough**, **+5% motorized infantry soft attack**, **+20% CAS support**, and **+10% soft attack and +15% combined breakthrough** for motorized artillery, heavy artillery, field guns, pack artillery and rockets with both techs.
- **French doctrine path** includes **+10% max planning, +15% planning speed, +5% infantry attack, +5% reinforce rate and +10% artillery attack**. Master Engineers gives engineers **+1 entrenchment**, **+5% river, forest and mountain attack**, and **+10% forest and mountain movement**.
- **Reserve Divisions** deploys **8 divisions** with **9 infantry battalions and engineers**, 75% equipment and 30% starting experience. A separate focus deploys **1 paratrooper division at 100% experience**.
- **Winter Preparations** gives **−25% winter attrition, −5% attrition and +25% cold acclimatization**. **Veterans of the Ostfront** gives **−15% experience loss and +5% army recovery**.
- The air branch grants **350 fighters (150 + 200), 150 CAS, 150 tactical bombers, 5 aces, 3 state AA levels and 18 aluminum** across separate focuses.
- **Malaxa armor** gains **+8% research**, **+50% train armor for +10% IC**, and **+15% railway gun output** through new traits. **Malaxa vehicles** can give trains and railway guns **+10% reliability, −10% IC and +15% output**.

## Soviet Union

- **Air designer deadline** moves from **1 January 1939 → 1 January 1940**. At **4 / 8 / 12 / 16** purchased traits, each milestone gives **4 MILs, 4 CIVs and +5% stability**. All four total **16 MILs, 16 CIVs and +20% stability**. Stability now comes through the national modifier.
- Starting production adds **4 MILs on 1934 fighters** and **4 MILs on 1936 tactical bombers**, both at **35% efficiency**.
- **Kharkov Diesel** revised equipment bonuses now target medium tanks. **Chelyabinsk** starts with **+7% soft and hard attack, +5% breakthrough, −5% resource need and +100% funds gain**. The seven designers are listed by trait below.

## Germany and Italy

- Germany can now complete **both The Racehorse and The Warhorse**. Each awards **25 air XP**, for **50 total**. The Racehorse raises the Messerschmitt funds gain bonus **+15% → +30%** and grants **2 × +75%** fighter research for the 1940/1942 models. The Warhorse raises Focke-Wulf funds gain **+50% → +80%** and grants **1 × +300%** for the 1941 model.
- **Fortify the Kammhuber Line** requires Basic Aircraft Interception Radar and grants **1 free heavy fighter model**, from 1936 through 1944. The model is selected on focus completion. No extra model is awarded if 1944 is already researched.
- Italy’s **License the DB 601** grants **1 light fighter model** up to 1942 and **1 × +100% light fighter research**. Heavy fighters lose the free model and eligibility for that research bonus.

## Japan

- **Kwantung Army Veto** land mastery gain penalty **−65% → −50%**. Applied alone, this raises mastery gain from **35% to 50% of base**, a **42.9% increase** relative to the old rate.
- **Take Over Nippon Electric** gives **40% Cavity Magnetron progress** and **0.5 nuclear breakthrough** with Götterdämmerung.
- **Umi Yukaba** adds **100 air mastery** under the no-China-war or partial-China-war rules.

## Britain, New Zealand and air chiefs

- Britain’s volunteer unlock, **−50% volunteer tension requirement** and **−1 division requirement** move from **A Shadow Over Europe** to **Containment**. Appeasement loses **100 army XP**.
- New Zealand’s **Ministry of Labour** and **Maori Volunteers** each add **4 building slots per owned core state**. **Employ Whittle** gives **1 air breakthrough** in place of 1 nuclear breakthrough.
- Former Night Operations chiefs switch to **Air Safety I** in Australia (−5% accidents), **Air Safety II** in Hungary, Poland and the Netherlands (−10% accidents), **Air Reformer II** in the Raj (+15% air XP gain and mastery) and **All-Weather II** in the US (+10% range and −25% weather penalty).

## Other fixes

- Removed debug decisions from normal play. Corrected the US WPA crisis reduction display from **5 → 10 points** and the displayed starting consumer goods cost from **0.20% → 0.10%**.
- Updated Romanian AI focus priorities, the three multiplayer bookmarks and the shared Škoda tree position.

## Soviet tank designer stats

Only changed values are shown. Each row gives the bonus from one trait. A value of 0% means the trait has no modifier for that stat.

### Kharkov Diesel Factory

| Trait | Changed stats |
|---|---|
| Base | soft attack +7% → +3%, hard attack +7% → +3%, IC cost +5% → 0%, breakthrough 0% → +3% |
| Aluminium Block Engine | reliability +10% → +5%, fuel use 0% → −15% |
| Engine Optimization | reliability 0% → +5% |
| Reduce Strategic Material Usage | IC cost 0% → −3% |
| Transverse Engine | breakthrough +5% → +3%, armor 0% → +10% |
| Push the Boundaries of Tank Design | research +6% → +10%, breakthrough 0% → +3% |
| The Breakthrough Tank Concept | hardness +5% → +3%, breakthrough 0% → +2% |
| Focus on Protection and Firepower | hardness +10% → +3%, IC cost +2.5% → 0%, armor 0% → +10% |
| Armored Cavalry | breakthrough +15% → +10%, IC cost +2.5% → 0%, speed 0% → +5% |
| Kharkov piercing upgrade (+15% piercing) | piercing +10% → +15%, hard attack +3.5% → +10%, reliability +10% → +5%, soft attack 0% → −3.5% |
| Advanced Internal Layouts | reliability +15% → +5%, IC cost +2.5% → 0%, soft attack 0% → +3.5% |
| Improve Producability | output 0% → +7% |
| Improve Crew Performance | soft attack +3.5% → +3%, hard attack +3.5% → +3% |

### Plant No. 174 K. E. Voroshilov

| Trait | Changed stats |
|---|---|
| Base | soft attack +3.5% → +5%, hardness −10% → −5%, reliability −10% → −5% |
| Experiment with Specialized Vehicles | air attack +5% → +10%, breakthrough −20% → −10%, resource penalty +10% → 0% |
| Dynamic Reaction Guns | soft attack +7% → +10% |
| Utmost Standardisation | reliability +7.5% → +10% |
| Ambitious Production Quotas | output 0% → +2% |
| Begin Retooling for Advanced Designs | output −5% → 0% |
| Prefer Ginzburgs Approach | output +5% → +3%, efficiency growth −15% → 0%, armor 0% → +20%, IC cost 0% → +2% |
| Draw Closer to Medium Tanks | resource penalty +20% → +10%, IC cost 0% → +2% |
| Advanced Engines | speed +15% → +10%, reliability −15% → −5%, fuel use 0% → −15% |
| Adopt German Innovations | soft attack +3.5% → +5%, hard attack +3.5% → +5% |
| Prefer Astrovs Approach | IC cost −3% → −5% |
| Producable by Light Tooling | armor −40% → −25%, IC cost 0% → −3% |
| Truck Engines | fuel use 0% → −10%, IC cost 0% → −3% |
| Simple, Maintainable, Mobile | reliability +5% → +10%, breakthrough 0% → +5% |

### Stalingrad Tractor Factory

| Trait | Changed stats |
|---|---|
| Base | reliability −10% → −5%, soft attack 0% → −2%, hard attack 0% → −2% |
| Convert Tractor Assembly Lines | IC cost −2.5% → −3% |
| Import Engineers from Other Tank Plants | IC cost −2.5% → −3% |
| Facilitate Heavy Armor Rolling | IC cost −2.5% → −3% |
| Decentralized Component Manufacturing | IC cost −2.5% → −5% |

### Chelyabinsk Tractor Plant

| Trait | Changed stats |
|---|---|
| Base | soft attack +3.5% → +7%, hard attack +3.5% → +7%, funds gain 0% → +100%, breakthrough 0% → +5%, resource need 0% → −5% |
| Reorganize Evacuated Factories | efficiency growth 0% → +15% |
| Massive Expansion of Facilities | IC cost −5% → −3%, output 0% → +6% |
| Maximize Labour Efficiency | IC cost −5% → −3%, efficiency cap 0% → +5% |
| Drop Non-Necessary Components | soft attack −3.5% → 0%, hard attack −3.5% → 0%, IC cost −7.5% → −9%, reliability −10% → −15%, defense 0% → −5%, output 0% → +3% |
| Reasonable Quality Standards | reliability +12% → +15%, soft attack 0% → +5%, hard attack 0% → +5%, breakthrough 0% → +10%, armor 0% → +20% |
| Drown Them in Steel | breakthrough 0% → +5%, output 0% → +6% |

### Ural Heavy Machinery Plant

| Trait | Changed stats |
|---|---|
| Base | soft attack +3.5% → +2%, hard attack +3.5% → +2% |
| Heavy Steel Component Working | hardness +5% → +3%, armor 0% → +20% |
| Streamline Component Manufacturing | soft attack −1.5% → 0%, hard attack −1.5% → 0%, output 0% → +6% |
| Streamline Final Assembly | efficiency growth 0% → +15%, efficiency cap 0% → +5% |
| High Quality Tooling | reliability +5% → +10% |
| Rearm Older Designs | soft attack 0% → +7%, hard attack 0% → +7% |
| Provide Tooling for Other Plants | IC cost 0% → −3% |
| Experts in Hull Production | hardness +5% → +3%, defense 0% → +5%, breakthrough 0% → +5% |
| Overhardened Armor | hardness −25% → −10%, IC cost −5% → −7% |
| Cemented Armor | armor +80% → +90%, hardness +5% → +3%, defense +10% → +5%, IC cost +5% → +2.5% |
| Focus on Tank Gun Production | soft attack +3.5% → +4%, hard attack +3.5% → +5%, IC cost +5% → 0%, piercing 0% → +10% |
| F.E. Petrovs Howizer Designs | breakthrough 0% → +5% |
| Anti Air Weapons on Tracks | air attack +10% → +20%, defense 0% → +5% |

### Mytishchy Machine-Building Plant

| Trait | Changed stats |
|---|---|
| Enemy Tank Refitting | IC cost 0% → −5% |
| Efficient Scrap Recycling | resource need 0% → −5%, IC cost 0% → −2% |
| High-Volume Smelter | efficiency cap 0% → +3% |
| High-Powered Engine Production | breakthrough 0% → +5% |
| Heavy Duty Machine Tools | resource need +10% → 0%, soft attack 0% → +5%, hard attack 0% → +5% |
| Multi-Plant Cooperation | IC cost 0% → −5%, output 0% → +5% |

### Kirov Plant

| Trait | Changed stats |
|---|---|
| Base | armor 0% → +10% |
| Safety First | reliability +5% → +10%, defense 0% → +5% |
| Maximize Ammunition and Fuel | breakthrough +5% → +10% |
| Learn from Our Previous Designs | reliability 0% → +5% |
| Focus on Breakthrough Operations | defense 0% → +5% |
| Howizers on Tracks | soft attack +5% → +10%, breakthrough 0% → +5% |
| Kirov gun upgrade (+10% piercing) | soft attack +5% → +3.5%, reliability −5% → 0%, piercing 0% → +10% |
| Focus on Protection | armor +20% → +30%, hardness 0% → +5% |
| Fully Cast Turret | armor +20% → +30% |
| Adapt to Crew Feedback | breakthrough +5% → +7% |
| Simplified Layout | IC cost −2% → −4% |
| Oversized Armaments | speed −10% → −5%, hard attack +3.5% → +7%, IC cost 0% → +2% |
| Gurantee Mobility | reliability 0% → +5% |
| Beast Killers | piercing +10% → +15%, hard attack 0% → +5% |
| They Shall Know Fear | armor +60% → +40%, IC cost +5% → +8%, soft attack 0% → +5% |
