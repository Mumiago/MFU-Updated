# MFU changelog · 20 December 2026

**Start a new campaign.** Romania’s focus tree changed from 91 to 145 focuses. Old saves can reference 74 removed focus IDs.

Values read **old → new**. A dash means no change or no applicable model. IC is production cost. CIV and MIL mean civilian and military factories. Research bonuses are listed per use.

## Naval combat

| Stat | Old | New |
|---|---:|---:|
| Minimum naval hit chance | 2% | 1.5% |
| Heavy cruiser target profile multiplier | 1.00 | 0.90 |
| Torpedo weapon hit profile | 79 | 70 |
| Battlecruiser armor I–III, heavy gun hit chance bonus | 0% | +30% |
| Battlecruiser armor I–III, heavy piercing modifier | −20% | −45% |
| Instilled Aggression | +25% enemy torpedo critical chance | −15% torpedo damage reduction |
| Rocket-launching submarine project | 9 naval breakthroughs | 2 |

Heavy cruiser batteries still cost **8% HP each**. Battlecruiser armor keeps **+25% heavy attack**. Destroyer and light cruiser visibility is unchanged. The hit chance minimum applies to all ships.

### Carrier conversions

| Refit cost in IC | Old | New |
|---|---:|---:|
| Remove cruiser armor I–IV | 1,500 | 0 |
| Remove battlecruiser armor I–III | 2,500 | 0 |
| Remove battleship armor I–III | 3,000 | 200 |
| Remove super-heavy battleship armor | 4,000 | 200 |

- Cruiser engine → carrier engine I / II / III / IV costs **400 / 550 / 700 / 850 IC**.
- Heavy engine → carrier engine I / II / III / IV costs **0 / 100 / 200 / 300 IC**.
- The hull charge stays at **30%**. Swapping one armor module for another retains the previous IC costs.

Estimated refits with the original level I engine, level I armor removed, all deck slots filled and no additional module changes.

| Hull | Previous refit | New refit | Same design built new | Refit share |
|---|---:|---:|---:|---:|
| Cruiser, 1 deck | 2,750 | 1,250 | 3,400 | 36.8% |
| Battleship, 2 decks | 4,900 | 2,100 | 5,800 | 36.2% |

## Piercing and armor

Division piercing changed from **15% highest + 85% average** to **100% average**.

| Equipment, in tier order | Old piercing | New piercing |
|---|---:|---:|
| Anti-tank I–IV | 70 / 105 / 140 / 165 | 100 / 150 / 265 / 310 |
| Smoothbore anti-tank | 140 | 265 |
| Anti-tank guided missiles | 220 | 415 |
| Heavy AA I–III | 90 / 145 / 190 | 145 / 235 / 310 |

- **Heavy Anti-Tank (1941)** changes the movement penalty for line and motorized AT from **−10% to −20%** in forests, hills, desert hills, mountains, jungles, marshes and river crossings.
- **Armor Piercing Discarding Sabot Ammunition** gives **+20% AT piercing** across artillery MIOs, down from +30% in the standard artillery tree.
- **Non-motorized heavy AA** base speed drops from **5.04 to 3 km/h**. Motorized heavy AA stays at 7.04 km/h.
- **1936 heavy AA** air attack 11 → 13, cost 13 → 14 IC. **1941 heavy AA** air attack 12 → 14, cost 15.4 → 16.4 IC.

**Base armor increases on 39 tank chassis** vary by chassis year. Values exclude modules and designers.

| Chassis | 1942 (+20%) | 1943 (+25%) | 1944 (+30%) | 1945 (+35%) |
|---|---:|---:|---:|---:|
| Light | 18.9 → 22.68 | 19.6 → 24.5 | — | — |
| Medium | 26.6 → 31.92 | 27.3 → 34.125 | 28 → 36.4 | 28.7 → 38.745 |
| Heavy | 37.1 → 44.52 | 37.8 → 47.25 | 38.5 → 50.05 | 39.2 → 52.92 |
| Super-heavy | 46.2 → 55.44 | — | 47.6 → 61.88 | — |

The US 1943 light chassis (M24 Chaffee) goes from **20.3 → 25.375**.

## Air combat

| Setting | Old | New |
|---|---:|---:|
| Air combat damage scale | 0.30 | 0.33 |
| Escort factor | 6 | 3 |
| Escort attack factor | 1.8 | 10.01 |
| Enemy air superiority defense curve | 75 | 125 |
| Night air attack modifier | −50% | −100% |
| Night air defense modifier | 0% | +15% |
| Night strategic bombing visibility modifier | 0% | −100% |
| Highest air wing experience tier, night penalty reduction | 15% | 0% |

### Heavy fighters

| Model | Air attack | Air defense | Speed | Range | Agility | IC |
|---|---:|---:|---:|---:|---:|---:|
| 1936 | 74.60 → 79 | 6.16 → 6.5 | 460 → 480 | 1,000 → 1,100 | 15 → 15.75 | — |
| 1938 | 84.17 → 89 | 6.825 → 7.2 | 500 → 515 | 1,300 → 1,400 | 16.5 → 17.25 | 84.65 → 87.21 |
| 1940 | 93.85 → 89 | 7.56 → 7.2 | 530 → 515 | 1,500 → 1,400 | 18 → 17.25 | 89.77 → 87.21 |
| 1942 | 103.63 → 106 | — | — | — | — | — |
| 1944 | 113.49 → 120 | — | — | — | — | — |

- **1940 / 1942 / 1944** heavy fighters gain **−100% night penalty**. The 1940 model requires the 1938 model and Basic Aircraft Interception Radar in the generic, British, German, Soviet and US trees.
- The 1938 and 1940 models now both have **1.03 air superiority**, **1.373 naval strike attack**, **0.04465 fuel use**, **0.01375 supply use** and **40.172 lend-lease cost**.
- **Basic Aircraft Interception Radar** loses its global 20% night penalty reduction. **Miniaturized Aircraft Interception Radar** adds **+5% interception detection** and **+5% heavy fighter speed**, keeping its 20% night penalty reduction.
- **Air-to-Ground Radar** replaces −30% strategic bombing visibility with **+10% bombing targeting**.
- **Night Bombing** replaces −20% strategic bombing visibility and −20% general night penalty with two strategic bomber night penalty reductions of **20%** and **15%**.
- **Air Reformers I–III** gain **+15% air mastery** each. The Night Operations expert changes from **−40% general night penalty** to **−20% strategic bomber night penalty**.

### Close air support

| Land-based CAS | 1935 | 1937 | 1939 | 1941 | 1943 | 1945 |
|---|---:|---:|---:|---:|---:|---:|
| Old air defense | 6.7 | 6.85 | 7.35 | 7.9 | 8.45 | 11.05 |
| New air defense | 10 | 11 | 12 | 13 | 14 | 15 |
| Visibility bonus removed | −36.9% | −33.7% | −33% | −34.6% | −34.6% | −35.2% |

## Designers and production

- **Experimental Development Teams** research bonus **+30% → +20%**. Germany’s **Alkett** research trait also changes from **+30% → +20%**.
- **Artillery designers** refund **300 funds per completed trait in the other three branches** on each eligible purchase. The four branches are artillery, infantry and field guns, AT, and AA including heavy AA. Rocket artillery counts as artillery. Buying an AT trait with 3 artillery, 2 field gun and 1 AA traits returns **1,800 funds**.
- **Synthetic oil and rubber refinery construction cost** starts at **+2,000%** for the US, UK and affected Allies. The previous US and UK penalty was +600%, and Australia, Canada and France had +1,000%. The shared penalty drops to **+600% in January 1942**, then falls by **50 percentage points per month** after 1 June 1942 until it reaches 0%.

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
| Starting factory output modifier | +30% | −10% |
| Factory output cap from monthly growth, before Sound Money | +55% | +15% |
| Starting MIL construction speed modifier | 0% | −20% |
| Expand Public Works, MIL construction speed | +10% | +20% |
| Amortization Law, MIL and dockyard construction speed | +25% | +10% |
| Keynesian Economic Recovery | 100 PP | 200 PP |
| Expand Federal Relief | 50 PP | 75 PP |
| Successful WPA Programme and Flood Barrier | 15 PP | 10 PP before Defund, 30 PP after |
| Successful WPA Programme duration | 45 days | 45 days before Defund, 50 days after |
| Industrial Mobilizer, production efficiency growth | +20% | +60% |
| Secretary of the Navy, dockyard output and construction speed | +15% | +10% |
| Baruch, immediate MIL and dockyard construction cost | −25% | −10% |

- Both WPA decisions cost **3,000 manpower**. Flood Barrier stays at **45 days**. Canceling a project frees one of the **2** shared slots. Only pre-Defund PP spending counts toward the refund.
- **Henderson** converts **1 CIV → 2 MIL** per full group of **3** completed WPA states each month, previously **4**. States finished after Defund count half. Conversions run for **12 months** while he is active and require CIVs in eligible states. He then returns to his normal role.
- **Baruch** adds **1 percentage point** of factory and dockyard output and cuts MIL and dockyard construction costs by **1 point** per month. Up to 25 relief efforts, the limits are **+45% output** and **−15% extra cost**. Each further relief lowers the output limit by 1 point, minimum +10%, and reduces the extra discount by 0.5 points, minimum 0%.
- **Keynesian Militarism** now applies its MIL and dockyard construction bonuses to the active economy modifier.
- **Restore Allied Market Access** costs **0 PP** and is available to a human US player at peace.

### Sound Money

Defund New Deal Programs now uses five relief brackets. Previously the bonuses declined with every relief effort up to 50. These are additions to the caps, rounded to two decimals. The consumer goods reduction accumulates at up to **0.3 percentage points per month from February 1940**.

| Relief efforts at Defund | Factory output | Dockyard output | Efficiency cap | Consumer goods |
|---|---:|---:|---:|---:|
| 0–15 | +47.25% | +27% | +20.25% | −13.50% |
| 16–25 | +35.44% | +20.25% | +15.19% | −10.13% |
| 26–35 | +23.63% | +13.50% | +10.13% | −6.75% |
| 36–45 | +11.81% | +6.75% | +5.06% | −3.38% |
| 46+ | 0% | 0% | 0% | 0% |

### War and military focuses

- **Office of the President** gives **25 points toward Interventionism** before Infamy or **15 toward War Enthusiasm** afterward.
- **War Weariness** now cuts factory and dockyard output by **3% / 6% / 9% / 12%** at the four tiers starting at 10% / 30% / 60% / 90% weariness.
- **In the Shadow of the Wehrmacht** changes attack against Germany from **−15% → −30%**. Defense stays **−15%**. It starts with Infamy before January 1943. Raising Island Hopping from **8 to 9** or reaching **January 1943** removes it. War Powers Act and Kasserine Pass no longer control it.
- **Superb Weapons** now applies **+5% army recovery** and **+10% CAS mission efficiency** to the correct stats.
- **To Rule the Seas** requires **1 January 1942** or later. Screens gain **+5% light attack** and carriers gain **+10% HP**. Submarines lose **+10% light attack** and **+10% speed**.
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

### Army, air and navy

- **Volunteers in Spain** allows volunteer deployment from the start. Honoring the Crusade adds **1 volunteer division** to the limit and **0.07 daily army XP**.
- **Officer Corps** starts at **−15% organization, −35% army XP gain and −2% army attack**. Reform the Army gives **+5% army XP gain** and **−50% leader cost**. Rationalise the Chain of Command adds **+35% army XP gain**. Divisional Reorganisation adds **+15% organization, +0.5 flat organization and 50 army XP**.
- **German doctrine path** includes **+10% tank breakthrough**, **+5% motorized infantry soft attack**, **+20% CAS support**, and **+10% soft attack and +15% combined breakthrough** for motorized artillery, heavy artillery, field guns, pack artillery and rockets with both techs.
- **French doctrine path** includes **+10% max planning, +15% planning speed, +5% infantry attack, +5% reinforce rate and +10% artillery attack**. Master Engineers gives engineers **+1 entrenchment**, **+5% river, forest and mountain attack**, and **+10% forest and mountain movement**.
- **Reserve Divisions** deploys **8 divisions** with **9 infantry battalions and engineers**, 75% equipment and 30% starting experience. Separate focuses deploy **3 marine divisions at 75% experience** and **1 paratrooper division at 100%**.
- **Winter Preparations** gives **−25% winter attrition, −5% attrition and +25% cold acclimatization**. **Veterans of the Ostfront** gives **−15% experience loss and +5% army recovery**.
- The air branch grants **150 + 200 fighters, 150 CAS, 150 tactical bombers, 5 aces, 3 state AA levels and 18 aluminum** across separate focuses.
- Three shipyard focuses give **2 dockyards each**. Submarine Mass Production adds **1 more**. Other naval focuses give **18 steel, 12 oil, 25 convoys** and **+10% dockyard output**. Integration with the Italian navy gives Italy **+1% naval damage and defense**.
- **Malaxa armor** gains **+8% research**, **+50% train armor for +10% IC**, and **+15% railway gun output** through new traits. **Malaxa vehicles** can give trains and railway guns **+10% reliability, −10% IC and +15% output**.

## Soviet Union

- **Air designer deadline** moves from **1 January 1939 → 1 January 1940**. At **4 / 8 / 12 / 16** purchased traits, each milestone gives **4 MILs, 4 CIVs and +5% stability**. All four total **16 MILs, 16 CIVs and +20% stability**. Stability now comes through the national modifier.
- Starting production adds **4 MILs on 1934 fighters** and **4 MILs on 1936 tactical bombers**, both at **35% efficiency**.
- **Kharkov Diesel** revised equipment bonuses now target medium tanks. **Chelyabinsk** starts with **+7% soft and hard attack, +5% breakthrough, −5% resource need and +100% funds gain**. The full seven-designer table is below.

## Germany and Italy

- Germany can take **both The Racehorse and The Warhorse**. Together they give **50 air XP**, **2 × +75%** research for 1940/1942 fighters, **1 × +300%** for the 1941 fighter, **+30% Messerschmitt funds gain** and **+80% Focke-Wulf funds gain**.
- **Fortify the Kammhuber Line** requires Basic Aircraft Interception Radar and grants **1 free heavy fighter model**, from 1936 through 1944. The model is selected on focus completion. No extra model is awarded if 1944 is already researched.
- Italy’s **License the DB 601** grants **1 light fighter model** up to 1942 and **1 × +100% light fighter research**. Heavy fighters lose the free model and eligibility for that research bonus.

## Japan

- **Kwantung Army Veto** land mastery gain penalty **−65% → −50%**.
- **Take Over Nippon Electric** gives **40% Cavity Magnetron progress** and **0.5 nuclear breakthrough** with Götterdämmerung.
- **Umi Yukaba** adds **100 air mastery** under the no-China-war or partial-China-war rules.
- **Amphibious Assault Ships** changes its single Tank Landing Craft research bonus from **+150% → +5,000%**.
- **Expand Imperial Navy Landing Forces** gives **1 → 2 uses** of +100% support research. **Special Naval Landing Force** increases the infantry weapons research bonus from **+75% → +100%**.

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
| Aluminium Block Engine | reliability +10% → +5%, fuel use 0% → -15% |
| Engine Optimization | reliability 0% → +5% |
| Reduce Strategic Material Usage | IC cost 0% → -3% |
| Transverse Engine | breakthrough +5% → +3%, armor 0% → +10% |
| Push the Boundaries of Tank Design | research +6% → +10%, breakthrough 0% → +3% |
| The Breakthrough Tank Concept | hardness +5% → +3%, breakthrough 0% → +2% |
| Focus on Protection and Firepower | hardness +10% → +3%, IC cost +2.5% → 0%, armor 0% → +10% |
| Armored Cavalry | breakthrough +15% → +10%, IC cost +2.5% → 0%, speed 0% → +5% |
| The 'Destroyer' Project | piercing +10% → +15%, hard attack +3.5% → +10%, reliability +10% → +5%, soft attack 0% → -3.5% |
| Advanced Internal Layouts | reliability +15% → +5%, IC cost +2.5% → 0%, soft attack 0% → +3.5% |
| Improve Producability | output 0% → +7% |
| Improve Crew Performance | soft attack +3.5% → +3%, hard attack +3.5% → +3% |

### Plant No. 174 K. E. Voroshilov

| Trait | Changed stats |
|---|---|
| Base | soft attack +3.5% → +5%, hardness -10% → -5%, reliability -10% → -5% |
| Experiment with Specialized Vehicles | air attack +5% → +10%, breakthrough -20% → -10%, resource penalty +10% → 0% |
| Dynamic Reaction Guns | soft attack +7% → +10% |
| Utmost Standardisation | reliability +7.5% → +10% |
| Ambitious Production Quotas | output 0% → +2% |
| Begin Retooling for Advanced Designs | output -5% → 0% |
| Prefer Ginzburgs Approach | output +5% → +3%, efficiency growth -15% → 0%, armor 0% → +20%, IC cost 0% → +2% |
| Draw Closer to Medium Tanks | resource penalty +20% → +10%, IC cost 0% → +2% |
| Advanced Engines | speed +15% → +10%, reliability -15% → -5%, fuel use 0% → -15% |
| Adopt German Innovations | soft attack +3.5% → +5%, hard attack +3.5% → +5% |
| Prefer Astrovs Approach | IC cost -3% → -5% |
| Producable by Light Tooling | armor -40% → -25%, IC cost 0% → -3% |
| Truck Engines | fuel use 0% → -10%, IC cost 0% → -3% |
| Simple, Maintainable, Mobile | reliability +5% → +10%, breakthrough 0% → +5% |

### Stalingrad Tractor Factory

| Trait | Changed stats |
|---|---|
| Base | reliability -10% → -5%, soft attack 0% → -2%, hard attack 0% → -2% |
| Convert Tractor Assembly Lines | IC cost -2.5% → -3% |
| Import Engineers from Other Tank Plants | IC cost -2.5% → -3% |
| Facilitate Heavy Armor Rolling | IC cost -2.5% → -3% |
| Decentralized Component Manufacturing | IC cost -2.5% → -5% |

### Chelyabinsk Tractor Plant

| Trait | Changed stats |
|---|---|
| Base | soft attack +3.5% → +7%, hard attack +3.5% → +7%, funds gain 0% → +100%, breakthrough 0% → +5%, resource need 0% → -5% |
| Reorganize Evacuated Factories | efficiency growth 0% → +15% |
| Massive Expansion of Facilities | IC cost -5% → -3%, output 0% → +6% |
| Maximize Labour Efficiency | IC cost -5% → -3%, efficiency cap 0% → +5% |
| Drop Non-Necessary Components | soft attack -3.5% → 0%, hard attack -3.5% → 0%, IC cost -7.5% → -9%, reliability -10% → -15%, defense 0% → -5%, output 0% → +3% |
| Reasonable Quality Standards | reliability +12% → +15%, soft attack 0% → +5%, hard attack 0% → +5%, breakthrough 0% → +10%, armor 0% → +20% |
| Drown Them in Steel | breakthrough 0% → +5%, output 0% → +6% |

### Ural Heavy Machinery Plant

| Trait | Changed stats |
|---|---|
| Base | soft attack +3.5% → +2%, hard attack +3.5% → +2% |
| Heavy Steel Component Working | hardness +5% → +3%, armor 0% → +20% |
| Streamline Component Manufacturing | soft attack -1.5% → 0%, hard attack -1.5% → 0%, output 0% → +6% |
| Streamline Final Assembly | efficiency growth 0% → +15%, efficiency cap 0% → +5% |
| High Quality Tooling | reliability +5% → +10% |
| Rearm Older Designs | soft attack 0% → +7%, hard attack 0% → +7% |
| Provide Tooling for Other Plants | IC cost 0% → -3% |
| Experts in Hull Production | hardness +5% → +3%, defense 0% → +5%, breakthrough 0% → +5% |
| Overhardened Armor | hardness -25% → -10%, IC cost -5% → -7% |
| Cemented Armor | armor +80% → +90%, hardness +5% → +3%, defense +10% → +5%, IC cost +5% → +2.5% |
| Focus on Tank Gun Production | soft attack +3.5% → +4%, hard attack +3.5% → +5%, IC cost +5% → 0%, piercing 0% → +10% |
| F.E. Petrovs Howizer Designs | breakthrough 0% → +5% |
| Anti Air Weapons on Tracks | air attack +10% → +20%, defense 0% → +5% |

### Mytishchy Machine-Building Plant

| Trait | Changed stats |
|---|---|
| Enemy Tank Refitting | IC cost 0% → -5% |
| Efficient Scrap Recycling | resource need 0% → -5%, IC cost 0% → -2% |
| High-Volume Smelter | efficiency cap 0% → +3% |
| High-Powered Engine Production | breakthrough 0% → +5% |
| Heavy Duty Machine Tools | resource need +10% → 0%, soft attack 0% → +5%, hard attack 0% → +5% |
| Multi-Plant Cooperation | IC cost 0% → -5%, output 0% → +5% |

### Kirov Plant

| Trait | Changed stats |
|---|---|
| Base | armor 0% → +10% |
| Safety First | reliability +5% → +10%, defense 0% → +5% |
| Maximize Ammunition and Fuel | breakthrough +5% → +10% |
| Learn from Our Previous Designs | reliability 0% → +5% |
| Focus on Breakthrough Operations | defense 0% → +5% |
| Howizers on Tracks | soft attack +5% → +10%, breakthrough 0% → +5% |
| Naval Guns on Tracks | soft attack +5% → +3.5%, reliability -5% → 0%, piercing 0% → +10% |
| Focus on Protection | armor +20% → +30%, hardness 0% → +5% |
| Fully Cast Turret | armor +20% → +30% |
| Adapt to Crew Feedback | breakthrough +5% → +7% |
| Simplified Layout | IC cost -2% → -4% |
| Oversized Armaments | speed -10% → -5%, hard attack +3.5% → +7%, IC cost 0% → +2% |
| Gurantee Mobility | reliability 0% → +5% |
| Beast Killers | piercing +10% → +15%, hard attack 0% → +5% |
| They Shall Know Fear | armor +60% → +40%, IC cost +5% → +8%, soft attack 0% → +5% |
