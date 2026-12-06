# Poland surrender limit and Warsaw hub: short design

**Purpose.** This design lets Poland capitulate through normal surrender progress while it still holds Warsaw, and removes one Warsaw supply hub.
**Applies to.** The MFU-Updated mod folder only. Adam dropped the played copy (Hearts of Oak 2 - Updated) on 2026-12-02.
**Relies on.** The 2026-12-02 research workflow (run wf_c6dc813c-da6) and the NASA Plain style.

## 1. Intent
1.1 Poland shall capitulate when enemies control 60% of its land value, even if Poland holds Warsaw.
1.2 Warsaw's fall shall no longer force capitulation by itself.
1.3 The supply hub on Warsaw's second urban province (13347) shall be removed.

## 2. Decisions by Adam (2026-12-02)
2.1 Adam chose the 60% limit (option A).
2.2 Adam asked to take the Warsaw part out of the hidden Polish decisions in [instant_effects.txt](../../../common/decisions/instant_effects.txt).
2.3 Adam wants the decisions that cut Polish stats for each lost city to stay (POL_two to POL_seven).

## 3. Goals, non-goals, anti-goals
3.1 Goal: Poland capitulates once Germany holds about 83% of the German-side land value (1,683 of 2,017), after the Soviet transfers.
3.2 Non-goal: no change to the six Soviet missions, the German reward missions or the Polish evacuation missions.
3.3 Non-goal: no change to the capitulation payouts in the on_capitulation script.
3.4 Anti-goal: no new hidden decision, no polling script and no dependence on Paraguay (the AI country that runs the hidden decisions).

## 4. Approaches considered
4.1 A (chosen): a constant -0.2 on the existing limit variable. It is the smallest change. It uses the engine's own progress.
4.2 B (rejected): an extra -0.1 for each Soviet batch. It adds code, and the transfers already raise progress.
4.3 C (rejected): a hidden decision that forces capitulation at a progress threshold. It is not normal progress and it stops if Paraguay is human.

## 5. Design
5.1 The start value of POL_max_surrender_limit_offset_modifier in [POL - Poland.txt](../../../history/countries/POL%20-%20Poland.txt) line 73 will change from 0 to -0.2.
5.2 The limit will then be 0.8 - 0.2 = 0.6 once the spirit POL_wodzu_prowadz is active (added by decision GER_danzig_or_war).
5.3 The decision POL_eight (instant_effects.txt lines 187 to 218) will be deleted.
5.4 Line 799 of [supply_nodes.txt](../../../map/supply_nodes.txt) (`1 13347 `) will be deleted. CRLF endings and the trailing spaces on all other lines stay.
5.5 The unused tooltip key POL_halohalo_tt stays in the localisation file, because it is harmless.
5.6 Railways, buildings.txt rows, state files and tools will not change.

## 6. Numbers (worked out from the game program, not run live)
6.1 Progress = (share of Poland's land value not controlled by Poland) / limit. Land value = 25 x victory points + 1 per province.
6.2 Poland's start value is 3,280. Warsaw is 661. The London exile states are 127. The nine Soviet-transfer states are 475.
6.3 After the transfers the total is 2,805. At a 0.6 limit, enemies must control 1,683.
6.4 Poland may then still keep Warsaw, Lwow, Lublin and Orava.

## 7. Checks owed
7.1 Adam shall start a NEW game, because both edits change start-of-game files.
7.2 After launch, the error log shall show no "likely crash" and no "BUILDING IGNORED" lines.
7.3 In a German test game, Adam shall watch Poland's surrender percentage on the war screen after day 28.
7.4 Open question: it is unknown whether a state handed to the USSR leaves Poland's total at once. The check in 7.3 will show it.

## 8. Left to the builder
8.1 Adam dropped the port to Hearts of Oak 2 - Updated on 2026-12-02. The builder shall edit the MFU-Updated folder only.

## 9. Round two (Adam, 2026-12-02, after commit 3b8d315cd)
9.1 Adam approved the new event wording for germany.564.d and poland.563.d.
9.2 Poland's start factory output debuff will change from -15% to -5% (POL_industrial_capacity_factory_var -0.15 to -0.05).
9.3 No new capitulation script will remove the extra 10%. Adam ruled it unneeded (2026-12-02): the exile focus already resets the value.
9.4 The exile focus POL_poland_is_not_yet_lost will set the variable to 0 after capitulation, as before. It is the only script besides the history file that sets it.
9.5 Poland's core attack and core defence start values will change from 0 to +0.1. They reach the engine only through the spirit POL_wodzu_prowadz.
9.6 The monthly tick (on_monthly_POL, -0.1 a month while at war) will not change.

## 10. Round three (Adam, 2026-12-02)
10.1 Adam asked that the loss of Kielce (state 90) and Płock (state 98) also cut Polish stats by 5%.
10.2 Two new hidden decisions, POL_eleven (Kielce) and POL_twelve (Płock), will copy POL_two with only the name and state changed.
10.3 Each will cut core attack, core defence, ground support and bunker effectiveness by 0.05, once.
10.4 No script found hands Kielce or Płock away before the war; every transfer found runs after capitulation or late in the war.
10.5 Worked out (static): if Poland holds only Warsaw, Łódź, London and the east not yet given to the USSR, it capitulates between day 21 and day 23.

## Appendix A. Definitions (alphabetical)
- **Land value**: 25 x victory points + 1, summed over a country's provinces.
- **Paraguay host**: the AI country (PAR) whose hidden decisions run the mod's background checks.
- **Surrender limit**: the progress level at which a country capitulates; the base is 0.8.
- **Surrender progress**: the share of a country's land value that enemies control, divided by the limit.

## Appendix B. Acronyms
- **AI**: artificial intelligence.
- **CRLF**: carriage return and line feed, the Windows line ending.
- **PAR**: Paraguay's country tag.
