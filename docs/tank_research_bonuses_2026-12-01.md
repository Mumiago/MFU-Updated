# Tank research bonuses by country (scan of 2026-12-01)

**Purpose.** This report counts the research bonuses that speed up tank hull techs and tank module techs, per country.
**Applies to.** Allies, Axis, Japan, the Soviets and four other countries, in the played mod (Hearts of Oak 2 - Updated).
**Relies on.** The detail file [tank_research_bonuses_2026-12-01.csv](tank_research_bonuses_2026-12-01.csv), 817 rows with file and line for each bonus.

## 1. Answer
1.1 Every country except Mexico has more module bonuses than chassis bonuses; Germany leads both counts (11 chassis, 24 module).
1.2 Vichy France (EFR) has the strongest chassis bonuses: 300% on two focuses, with ahead-of-time cuts of 6 and 4 years.
1.3 Only Vichy France (6 and 4 years) and Canada (1.5 years) have ahead-of-time cuts above 1 year.
1.4 The Soviets have weak one-off bonuses (best 75% on chassis) but the best standing ideas: 25% chassis, 40% module.
1.5 Most bonuses come from focus trees; decisions matter only for Manchukuo (11 rows), China (6) and Italy (3).

## 2. How to read the tables
2.1 Chassis bonus: a one-off tech bonus [add_tech_bonus] that reaches at least one tank hull tech the country can see.
2.2 Module bonus: a one-off bonus that reaches a tank module tech that is not a hull (guns, radios, armour plating and so on).
2.3 A row that reaches both counts once in each column.
2.4 Strength: 100% means research is twice as fast for that tech while the bonus lasts.
2.5 Uses: how many techs one bonus can speed up before it is spent.
2.6 Total: the sum of bonus times uses over all counted rows; it is an upper bound.
2.7 Ahead bonus: a cut of the ahead-of-time penalty, in years. "Yr-uses" is years times uses, summed.
2.8 Where: F focus, D decision, E event, Doc land doctrine reward, UKcopy the Vickers copy of Britain's Bishop bonus, MIO design-firm trait. The number counts rows.
2.9 Doc rows come from two routes: rewards written in the doctrine files (USA, GER, SOV), and the shared script [MFU_doctrine_milestone_effects.txt] that doctrines call for 16 minor countries.
2.10 A country picks one of four land doctrines, so each country counts one doctrine's rows, not four.
2.11 Bloc grouping is my choice: Allies, Axis, Japan, Soviets, Other.
2.12 All rows are worked out from the script files (static reading), not tested in game.

## 3. Table 1: one-off tech bonuses

| Country | Chassis bonuses | Module bonuses | Strongest (chassis / module) | Total, bonus x uses (chassis / module) | Ahead bonuses | Where |
|---|---|---|---|---|---|---|
| **Allies** | | | | | | |
| CAN | 11 | 18 | 100% / 125% | 800% / 1325% | 4 (longest 1.5 yr; 3.25 yr-uses) | F14 Doc2 E2 MIO1 UKcopy1 |
| AST | 8 | 15 | 125% / 125% | 700% / 1075% | 1 (longest 0.75 yr; 0.75 yr-uses) | F11 Doc2 MIO1 UKcopy1 |
| NZL | 7 | 13 | 75% / 300% | 450% / 1275% | - | F10 Doc2 MIO1 UKcopy1 |
| FRA | 7 | 12 | 100% / 100% | 575% / 1075% | - | F11 Doc2 |
| CHI | 5 | 14 | 100% / 100% | 375% / 1250% | - | D6 F6 Doc2 |
| ENG | 6 | 12 | 150% / 150% | 655% / 955% | 1 (longest 0.75 yr; 0.75 yr-uses) | F12 MIO1 |
| USA | 5 | 9 | 200% / 125% | 540% / 915% | - | F8 Doc2 |
| POL | 3 | 8 | 200% / 200% | 500% / 850% | - | F6 Doc2 |
| SAF | 6 | 15 | 75% / 100% | 375% / 925% | 1 (longest 0.75 yr; 0.75 yr-uses) | F11 Doc2 MIO1 UKcopy1 |
| RAJ | 6 | 12 | 100% / 100% | 400% / 625% | 2 (longest 1 yr; 1.75 yr-uses) | F8 Doc2 MIO1 UKcopy1 |
| ETH | 0 | 7 | - / 100% | 0% / 1000% | 1 (longest 1 yr; 1 yr-uses) | F7 |
| HOL | 1 | 2 | 50% / 50% | 50% / 100% | - | Doc2 |
| **Axis** | | | | | | |
| GER | 11 | 24 | 200% / 300% | 1190% / 2680% | - | F19 E5 Doc2 MIO1 |
| EFR (Vichy France) | 7 | 8 | 300% / 300% | 2275% / 925% | 4 (longest 6 yr; 32 yr-uses) | F9 Doc2 |
| HUN | 11 | 17 | 100% / 300% | 775% / 1850% | 1 (longest 1 yr; 1 yr-uses) | F17 Doc2 |
| ROM | 10 | 16 | 100% / 100% | 900% / 1200% | 2 (longest 1 yr; 1.5 yr-uses) | F16 Doc2 |
| ITA | 8 | 16 | 100% / 200% | 600% / 1325% | 1 (longest 0.7 yr; 0.7 yr-uses) | F11 D3 E2 |
| SLO | 9 | 13 | 100% / 100% | 750% / 1100% | 3 (longest 1 yr; 3 yr-uses) | F14 Doc2 |
| BUL | 6 | 12 | 75% / 100% | 450% / 1275% | 1 (longest 1 yr; 1 yr-uses) | F11 Doc2 |
| FIN | 2 | 4 | 50% / 50% | 150% / 200% | 1 (longest 0.5 yr; 1 yr-uses) | F5 |
| **Japan** | | | | | | |
| MAN | 7 | 16 | 300% / 100% | 750% / 1300% | 5 (longest 1 yr; 3.75 yr-uses) | D11 F4 Doc2 |
| JAP | 4 | 10 | 300% / 100% | 600% / 1150% | - | F10 E1 |
| RCC | 1 | 5 | 75% / 100% | 150% / 575% | - | F5 |
| **Soviets** | | | | | | |
| SOV | 4 | 8 | 75% / 100% | 275% / 675% | 1 (longest 1 yr; 1 yr-uses) | F5 Doc2 E2 |
| **Other** | | | | | | |
| SPR | 4 | 10 | 50% / 150% | 300% / 1100% | - | F8 Doc2 |
| MEX | 1 | 1 | 75% / 75% | 75% / 75% | - | MIO1 |

## 4. Table 2: standing modifiers (always on while the source is held)
4.1 A standing modifier [research_bonus] speeds all techs in a category, with no use limit.
4.2 Slot ideas do not stack: a country holds one idea per slot.
4.3 "Armor ideas" reach hulls and modules. "Module-only ideas" reach modules only.
4.4 "Design company traits" are military industrial organization bonuses; they apply only while that company sits in a research slot.
4.5 "Doctrine rows" are design-team bonuses from land doctrine milestones. A player picks one of four doctrines, so the table shows one doctrine's rows.
4.6 "Wide" rows reach armor companies; "narrow" rows reach gun, radio or support companies only.
4.7 Twelve idea rows have no grant in the scripts (not found where I looked) and are not counted. They are listed in the CSV as "no grant found".

| Country | Armor ideas: count, best | Module-only ideas: count, best | Penalty ideas: count, worst | Design company traits: count, best | Doctrine rows: count, best | How the ideas are obtained |
|---|---|---|---|---|---|---|
| **Allies** | | | | | | |
| AST | 1, 15% | 3, 20% | 0, - | 4, 25% | 1 wide + 1 narrow, 75% | slot4 |
| BEL | 0, - | 0, - | 2, -5% | 0, - | - |  |
| CAN | 2, 15% | 2, 15% | 0, - | 6, 25% | 1 wide + 1 narrow, 75% | slot4 |
| CHI | 2, 20% | 5, 30% | 3, -30% | 3, 25% | 1 wide + 1 narrow, 75% | slot6 start1 |
| CZE | 0, - | 1, 15% | 0, - | 1, 5% | - | slot1 |
| ENG | 1, 15% | 2, 15% | 0, - | 2, 25% | 1 wide + 1 narrow, 50% | slot3 |
| FRA | 0, - | 0, - | 1, -20% | 1, 5% | 1 wide + 1 narrow, 75% |  |
| HOL | 0, - | 2, 25% | 1, -5% | 1, 5% | - | slot2 |
| NOR | 0, - | 1, 10% | 1, -5% | 0, - | - | slot1 |
| NZL | 0, - | 0, - | 0, - | 2, 25% | 1 wide + 1 narrow, 75% |  |
| POL | 2, 15% | 2, 15% | 0, - | 4, 25% | 1 wide + 1 narrow, 75% | slot3 focus1 |
| RAJ | 0, - | 1, 15% | 0, - | 2, 25% | 1 wide + 1 narrow, 75% | slot1 |
| SAF | 0, - | 1, 25% | 0, - | 2, 25% | 1 wide + 1 narrow, 75% | hire1 |
| USA | 1, 15% | 3, 20% | 0, - | 5, 20% | - | slot3 other1 |
| **Axis** | | | | | | |
| BUL | 0, - | 0, - | 0, - | 4, 15% | 1 wide + 1 narrow, 75% |  |
| EFR | 0, - | 0, - | 0, - | 3, 15% | 1 wide + 1 narrow, 75% |  |
| FIN | 0, - | 0, - | 0, - | 3, 15% | - |  |
| GER | 1, 15% | 2, 15% | 0, - | 5, 15% | - | slot3 |
| HUN | 0, - | 1, 10% | 0, - | 1, 5% | 1 wide + 1 narrow, 75% | slot1 |
| ITA | 1, 15% | 2, 15% | 0, - | 5, 25% | 1 wide + 1 narrow, 50% | slot3 |
| ROM | 1, 15% | 1, 15% | 0, - | 1, 5% | 1 wide + 1 narrow, 75% | slot2 |
| SLO | 0, - | 0, - | 0, - | 1, 5% | 1 wide + 1 narrow, 75% |  |
| **Japan** | | | | | | |
| JAP | 3, 20% | 3, 20% | 1, -10% | 4, 15% | 1 wide + 1 narrow, 50% | slot3 hire2 start1 |
| MAN | 2, 15% | 2, 30% | 0, - | 4, 15% | 1 wide + 1 narrow, 75% | slot3 event1 |
| RCC | 2, 20% | 5, 30% | 2, -15% | 3, 15% | - | slot6 start1 |
| **Soviets** | | | | | | |
| SOV | 2, 25% | 7, 40% | 1, -15% | 4, 15% | - | hire4 focus2 slot2 decision1 |
| **Other** | | | | | | |
| MEX | 0, - | 0, - | 0, - | 2, 25% | - |  |
| POR | 0, - | 1, 15% | 0, - | 0, - | - | slot1 |
| SPR | 1, 10% | 2, 35% | 2, -15% | 5, 15% | 1 wide + 1 narrow, 75% | slot3 |
| SWE | 0, - | 1, 15% | 1, -5% | 0, - | - | slot1 |

## 5. Strongest single bonuses

| Country | Source (file:line) | Reach | Strength | Uses | Ahead cut |
|---|---|---|---|---|---|
| EFR | focus EFR_tigers ([vichy_france.txt:466](../common/national_focus/vichy_france.txt)) | 2 German heavy hulls | 300% | 3 | 6 yr |
| EFR | focus EFR_medium_panzer ([vichy_france.txt:664](../common/national_focus/vichy_france.txt)) | 3 German medium hulls | 300% | 3 | 4 yr |
| JAP, MAN | focus JAP_the_ultimate_tank ([japan.txt:9352](../common/national_focus/japan.txt)) | Super heavy hull 1942 | 300% | 1 | - |
| POL | focus POL_poland_is_not_yet_lost ([poland.txt:4061](../common/national_focus/poland.txt)) | All 15 visible hulls | 200% | 2 | - |
| USA | focus USA_superweapons ([usa.txt:2608](../common/national_focus/usa.txt)) | Heavy hull 1944 | 200% | 1 | - |
| GER | focus GER_mobile_fortresses ([germany.txt:6593](../common/national_focus/germany.txt)) | Heavy hull 1944 | 200% | 1 | - |
| GER | focus GER_the_wild_cats_that_roam_in_russia ([germany.txt:6730](../common/national_focus/germany.txt)) | Medium hulls 1943, 1945 | 200% | 1 | - |
| ENG | focus ENG_the_universal_tank ([uk.txt:2973](../common/national_focus/uk.txt)) | Medium hull 1945 | 150% | 1 | - |
| GER | three exclusive focuses, for example GER_achtung_panzer ([germany.txt:5664](../common/national_focus/germany.txt)) | Tank radio 2 module | 300% | 1 each | - |

## 6. What the tables leave out
6.1 25 rows are false positives: tooltip text only, or a category that reaches no tank tech. Example: the German tank treaty decision shows 75% in its tooltip; the real grant sits in events, which Table 1 counts.
6.2 73 rows are narrow side-hits: the category reaches one unrelated tech that unlocks a tank module, such as naval or rocketry bonuses. They sit in the CSV as "narrow side-hit".
6.3 15 rows were judged not reachable by the scan helpers: their grant branch cannot fire. They sit in the CSV as "not reachable".
6.4 7 rows are counted but unclear (the route to the reward is uncertain). They sit in the CSV as "counted (unclear)".
6.5 Chance rewards (prototype rewards, 3 chassis and 6 module rows, best 35%) fire at random for any country; they are not in Table 1.
6.6 The host cheat tool ([Hosttool.txt](../common/scripted_effects/Hosttool.txt)) grants 100% to 999.99 on everything; it is excluded.
6.7 Six doctrine rows (USA, GER, SOV, from the other three doctrines) are not counted, because a country picks one doctrine. They sit in the CSV as "alternative doctrine (not counted)".
6.8 One England focus row has bonus 9.99 on a support gun module ([uk.txt:2889](../common/national_focus/uk.txt)); I left it out of the sums as an outlier.

## 7. Limits of the counts
7.1 Table 1 totals are upper bounds: exclusive branches, such as Germany's three radio focuses, count all together.
7.2 Repeatable decisions and missions count once.
7.3 A joint focus counts only for the country that owns it; allies that receive its reward are not added.
7.4 Manchukuo's decisions come in a short and a long funding branch that exclude each other; both are counted.
7.5 The bonus semantics (strength, uses, ahead cut) follow my reading of the game rules; no row was tested in game.
7.6 The extractor ran on the played mod. A second run on MFU found one differing row: SOV_heavy_state_funding_for_tank_bureaus ([soviet.txt](../common/national_focus/soviet.txt)).
7.7 In that row, MFU has a 0.5-year ahead cut on the 1941 medium hull plus a 50% bonus on the 1940 heavy hull; Hearts of Oak 2 has a 1-year cut only.
7.8 The idea, company, doctrine and script files differ between the two mods in a few lines; none of those lines touches research bonuses.

## 8. Files
8.1 This report: [tank_research_bonuses_2026-12-01.md](tank_research_bonuses_2026-12-01.md).
8.2 The detail rows: [tank_research_bonuses_2026-12-01.csv](tank_research_bonuses_2026-12-01.csv), 817 rows, one per country and source.
8.3 Both files are uncommitted.

## Appendix A. Definitions (alphabetical)
- **Ahead-of-time penalty**: the research slowdown for a tech whose start year lies in the future.
- **Chassis**: a tank hull tech, such as a medium tank hull.
- **Design company**: a military industrial organization that gives research bonuses while it sits in a research slot.
- **Module**: a part fitted to a tank hull, such as a gun, radio or armour plating.
- **Standing modifier**: a bonus that stays on while its source (idea, company, doctrine) is held.
- **Use**: one application of a one-off bonus to one tech.

## Appendix B. Acronyms
- **AST**: Australia. **BEL**: Belgium. **BUL**: Bulgaria. **CAN**: Canada. **CHI**: China. **CZE**: Czechoslovakia.
- **EFR**: Vichy France. **ENG**: Britain. **ETH**: Ethiopia. **FIN**: Finland. **FRA**: France. **GER**: Germany.
- **HOL**: Netherlands. **HUN**: Hungary. **ITA**: Italy. **JAP**: Japan. **MAN**: Manchukuo. **MEX**: Mexico.
- **NOR**: Norway. **NZL**: New Zealand. **POL**: Poland. **POR**: Portugal. **RAJ**: British India. **RCC**: Communist China.
- **ROM**: Romania. **SAF**: South Africa. **SLO**: Slovakia. **SOV**: Soviet Union. **SPR**: Spain. **SWE**: Sweden. **USA**: United States.
- **CSV**: comma-separated values, a plain table file that Excel opens.
- **MFU**: the mod in this folder.
