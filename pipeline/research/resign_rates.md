# Re-sign and retention rates: rookie-deal RFAs and UFAs (WNBA, FA 2022 to 2025, plus 2026 notes)

Prepared 2026-12-15. Convention: "FA 2025" means the Jan-Apr 2025 free agency before the 2025 season. "Next season" = the season right after the contract expired. Nothing here is from memory without a source; items I could not source are marked UNVERIFIED.

## Summary and recommended rates

| Group | P(on any WNBA roster next season) | P(same team) | n | Main sources |
|---|---|---|---|---|
| (a) Rookie-scale RFA cohort (drafted R1/R2 four years earlier), FA 2022-2025 | 0.80 (21/26) | 0.58 (15/26) | 26 | Her Hoop Stats lists, Wikipedia transaction lists, CBS roster trackers |
| (a1) of which first-round picks | 0.67 (10/15) | 0.47 (7/15) | 15 | same |
| (a2) of which second-round picks | 1.00 (11/11) | 0.73 (8/11) | 11 | same |
| (a3) All RFAs listed (incl. vets who reached 4 years) | 0.79 (26/33) | 0.58 (19/33) | 33 | same |
| (b) UFA, prior-season All-Star (stars/starters proxy), FA 2024+2025 | 0.85 (11/13); 1.00 (11/11) if retirees removed | 0.46 (6/13); 0.55 (6/11) ex-retirees | 13 | HHS UFA lists, All-Star rosters, CBS rosters |
| (c) UFA, not an All-Star (rotation/fringe proxy), FA 2024+2025 | 0.70 (43/61); 0.73 (43/59) ex-retirees | 0.16 (10/61) | 61 | same |

Answer to the question: the data do NOT support a flat 0.90 for rookie-deal players on a same-team basis. Same-team retention is about 0.58 pooled and fell to 2/5 and 1/5 in FA 2024 and FA 2025. Any-roster retention is about 0.80 pooled, but it is bimodal by year: 10/10 and 10/10 in FA 2022 and 2023, then 2/7 and 4/6 in FA 2024 and 2025 (the latter two include non-rookie vets). Rookie-scale-only: 8/8, 8/8, 2/5, 3/5.

Suggested model values (my judgment, from the numbers above):
- Rookie-deal RFA, still on a roster: 0.80 default. Use about 0.95 if she was a starter/All-Star (Wilson, Sabally, Howard type; tiny n, UNVERIFIED as a rate) and about 0.55 if she was a bust-level first-round pick (Hebard, Willoughby, McDonald type).
- Rookie-deal RFA, same team: 0.58 default (second-rounders 0.73, first-rounders 0.47). First-rounders leave more often because teams sign-and-trade them or decline to tender.
- UFA star/starter: any roster 0.90 (observed 0.85 to 1.00); same team 0.46 to 0.55. The existing 0.70 is fine as a same-team figure only if you accept it being generous; observed 0.46 (n=13).
- UFA rotation/fringe: any roster 0.70; same team 0.16. The existing 0.45 is between these two, so it matches neither definition cleanly.
- Cored players (not re-derived here): 2024 cores Canada (LAS to ATL via sign-and-trade, different team) and B. Jones (stayed CON); 2025 cores Sabally (DAL to PHO via sign-and-trade) and Plum (LVA to LAS via sign-and-trade). So 1 of 4 stayed with the coring team; all 4 stayed in the league (small n; the 2026 cores in the notes below mostly stayed).

Caveats that matter:
1. Survivorship: players who signed extensions before their rookie deals expired never appear on RFA lists. First-rounders not on the FA 2022 RFA list despite 2018 draft slots: Mitchell, Atkins, Stevens, Vivians (listed in 2023 instead), Gabby Williams (2023). The RFA samples therefore exclude some of the best rookie-deal players, which biases rates DOWN for stars. UNVERIFIED which of those extended early.
2. "On a roster" for FA 2024 uses CBS's opening-night/final-cuts roster (plus mid-season appearances I found); for FA 2025 it uses CBS's training-camp-open roster, which overstates opening-day rosters. FA 2022 and 2023 "on roster" means a signed contract per Wikipedia transaction lists, not verified opening-night.
3. Retirements and sit-outs (Parker 2024, Delle Donne 2024 and 2025, Taurasi 2025) are not re-sign decisions; rates are shown with and without them.
4. Quality split uses prior-season All-Star selection only. I could not get a clean starter list, so "starters" are not separated from bench. UNVERIFIED proxy.
5. Absence from a roster list is treated as "not on a WNBA roster". Players abroad or unsigned fit this, but a missed mid-season signing would also look this way (this happened for Hayes, G. Williams, Billings in FA 2024 and I corrected those three).

## Task 1: Restricted free agents (RFA), player level

Sample definition: every player Her Hoop Stats listed as RFA in its pre-offseason list for that year. "Rookie-scale cohort" = drafted in the round shown in the draft class four years before (FA 2022: 2018 draft; FA 2023: 2019 draft; FA 2024: 2020 draft; FA 2025: 2021 draft). Draft rounds from the Wikipedia draft pages (rounds inferred from 12-pick blocks).

### FA 2022 (RFA list: Her Hoop Stats, 10 players)
| Player | Draft | Original team | Outcome | On roster | Same team |
|---|---|---|---|---|---|
| A'ja Wilson | 2018 R1 #1 | LVA | Signed with LVA Feb 2, 2022 | Y | Y |
| Diamond DeShields | 2018 R1 #3 | CHI | Traded CHI to PHO Feb 3, 2022 (three-team) | Y | N |
| Jordin Canada | 2018 R1 #5 | SEA | Signed with LAS Feb 8, 2022 | Y | N |
| Lexie Brown | 2018 R1 #9 | CHI | Went to LAS, Mar 30, 2022 (source conflicts: trade vs CHI signing; LAS per team announcement) | Y | N |
| Kia Nurse | 2018 R1 #10 | PHO | Re-signed PHO Feb 5 | Y | Y |
| Monique Billings | 2018 R2 #15 | ATL | Re-signed ATL Feb 3 | Y | Y |
| Myisha Hines-Allen | 2018 R2 #19 | WAS | Re-signed WAS Feb 1 | Y | Y |
| Mercedes Russell | 2018 R2 #22 | SEA | Re-signed SEA Feb 1 | Y | Y |
| Lindsay Allen | not in 2018 draft (UNVERIFIED undrafted) | IND | Re-signed IND Feb 4 | Y | Y |
| Stephanie Talbot | not in 2018 draft (UNVERIFIED undrafted) | SEA | Re-signed SEA Feb 4 | Y | Y |
Totals: all 10 on a roster, 7 same team. Rookie-scale cohort (8): 8 on roster, 5 same. R1 (5): 5 and 2. R2 (3): 3 and 3. No offer sheets listed on Wikipedia's 2022 page. None appear in Jan-Apr 2022 waiver entries; May 2022 not checked (UNVERIFIED opening-day presence).

### FA 2023 (RFA list: Just Women's Sports, 10 players)
| Player | Draft | Original team | Outcome | On roster | Same team |
|---|---|---|---|---|---|
| Teaira McCowan | 2019 R1 #3 | DAL | Signed DAL Feb 2 | Y | Y |
| Victoria Vivians | 2018 R1 #8 | IND | Signed IND Feb 5 | Y | Y |
| Gabby Williams | 2018 R1 #4 | SEA | SEA qualifying offer Jan 12; on SEA 2023 (rest-of-season deal Jun 26, 10 games) | Y | Y |
| Sophie Cunningham | 2019 R2 #13 | PHO | Signed PHO Feb 3 | Y | Y |
| Marina Mabrey | 2019 R2 #19 | DAL | Traded DAL to CHI Feb 11, 2023 (four-team) | Y | N |
| Megan Gustafson | 2019 R2 #17 | PHO | Signed PHO Feb 3 | Y | Y |
| Natisha Hiedeman | 2019 R2 #18 | CON | Signed CON Feb 3 | Y | Y |
| Bridget Carleton | 2019 R2 #21 | MIN | Signed MIN Feb 3 | Y | Y |
| Emma Cannon | not in 2019 draft (UNVERIFIED) | IND | Signed IND Feb 8 | Y | Y |
| Shey Peddy | not in 2019 draft (UNVERIFIED) | PHO | Signed PHO Feb 17 | Y | Y |
Totals: 10 on roster, 9 same team. Rookie-scale cohort (8): 8 and 7. R1 (3): 3 and 3. R2 (5): 5 and 4. "Same team" for the re-signs relies on Wikipedia's table with a blank "from" field plus the prior team on the RFA list (UNVERIFIED for Cannon, McCowan, Peddy, Cunningham, Gustafson, Hiedeman, Carleton, Vivians whether any was an offer-sheet match rather than a plain re-sign). Teams in 2023 did match or re-sign everyone except Mabrey, whose exit was a trade.

### FA 2024 (RFA list: Her Hoop Stats, 7 players)
| Player | Draft | Original team | Outcome | On roster | Same team |
|---|---|---|---|---|---|
| Satou Sabally | 2020 R1 #2 | DAL | Re-signed DAL, one year | Y | Y |
| Ruthy Hebard | 2020 R1 #8 | CHI | Signed MIN camp deal, waived May 11, 2024; Wikipedia shows no WNBA 2024 season | N | N |
| Jocelyn Willoughby | 2020 R1 #10 | NYL (per Wikipedia career) | Camp contract with CON Feb 19, waived May 13, 2024 | N | N |
| Joyner Holmes | 2020 R2 #19 | SEA | SEA camp contract, then rest-of-season SEA deal Jun 3, 2024 | Y | Y |
| Asia (AD) Durr | 2019 R1 #2 | ATL | No 2024 WNBA stats on her page (UNVERIFIED: absence-based) | N | N |
| Cayla George | not drafted 2020 | LVA | No WNBA 2024 or 2025 entry on her page | N | N |
| Yvonne Turner | not drafted 2020 | SEA | No WNBA 2024 or 2025 entry on her page (UNVERIFIED if retired) | N | N |
Totals: 2 of 7 on a roster, 2 same team. Rookie-scale cohort (Sabally, Hebard, Willoughby, Holmes, Durr): 2 and 2. Note the HHS list shows Hebard on CHI and Willoughby on NYL as of expiry; Willoughby's HHS team (NYL) agrees with her Wikipedia career. Wikipedia 2024 transactions page lists no offer sheets or matches.

### FA 2025 (RFA list: Her Hoop Stats, 6 players)
| Player | Draft | Original team | Outcome | On roster | Same team |
|---|---|---|---|---|---|
| Michaela Onyenwere | 2021 R1 #6 | CHI | Re-signed CHI, one year, Feb 2 | Y | Y |
| Aari McDonald | 2021 R1 #3 | LAS | LAS camp contract Apr 15, waived in camp | N | N |
| Chennedy Carter | 2020 R1 #4 | CHI | Sky did not tender qualifying offer (per her Wikipedia page); did not play WNBA 2025 | N | N |
| Dana Evans | 2021 R2 #13 | CHI | Sign-and-trade CHI to LVA, Feb 7 | Y | N |
| DiJonai Carrington | 2021 R2 #20 | CON | Sign-and-trade CON to DAL, Feb 2 (traded again to MIN Aug 3, 2025) | Y | N |
| Temi Fagbenle | not in 2021 draft (UNVERIFIED) | IND | Signed one year with GSV, Apr 1 | Y | N |
Totals: 4 of 6 on a roster, 1 same team. Rookie-scale cohort (Onyenwere, McDonald, Carter, Evans, Carrington): 3 and 1. Observe the shift: two of the four who stayed in the league left via sign-and-trade.

### 2026 (new CBA year, kept separate; RFA list: Her Hoop Stats, 10 players)
Source for outcomes: ABC7 2026 tracker (stored copy). Confirmed same-team returns: Shakira Austin (Toronto offer sheet matched by WAS, three years, $3.57M), Veronica Burton (GSV), Naz Hillmon (ATL, reported, finalizing), Rhyne Howard (ATL), Lexie Hull (IND), NaLyssa Smith (LVA). Not mentioned on the page: Kierstan Bell, Olivia Nelson-Ododa, Haley Peters, Sug Sutton (outcomes UNVERIFIED). Lower bound: 6 of 10 same team. Draft slots (2022 draft): Howard R1 #1, N. Smith R1 #2, Austin R1 #3, Hull R1 #6, Burton R1 #7, Bell R1 #11, Hillmon R2 #15, Nelson-Ododa R2 #19. Of the six confirmed returners, five are 2022 first-rounders. Note the 2026 offseason was condensed and followed expansion drafts for Toronto and Portland, which may have affected rates (Mabrey was taken by Toronto; Carleton went to Portland).

## Task 2: Unrestricted free agents

Sample: every player in Her Hoop Stats' UFA list for FA 2024 and FA 2025 who had a team listed at expiry (players with no team listed excluded). Cored players excluded from the rates (Canada and B. Jones in 2024 were not in the sample; Sabally and Plum in 2025 are shown but excluded). Quality: "All-Star" = selected to the prior season's All-Star Game (2023 for FA 2024, 2024 for FA 2025).

Pooled: n=74 (38 in FA 2024, 36 in FA 2025). Stars n=13: on roster 11, same team 6. Non-stars n=61: on roster 43, same team 10. Both shares computed from the tables below.

### FA 2024 UFAs (n=38; 0 cored in sample)
Outcome source: CBS 2024 opening-night roster, plus FA 2025 list teams for mid-season appearances (Hayes LVA, G. Williams SEA, Billings PHO). Stars: 5 (4 on roster, 3 same). Non-stars: 33 (22 on roster, 7 same).
| Player | Old team | 2nd-season team | On roster | Same team | Prior-yr All-Star | Note |
|---|---|---|---|---|---|---|
| Natalie Achonwa | MIN | none found | N | N | N |  |
| Lindsay Allen | MIN | CHI | Y | N | N |  |
| Rebecca Allen | CON | PHO | Y | N | N |  |
| Amanda Zahui B. | IND | none found | N | N | N |  |
| Rachel Banham | MIN | CON | Y | N | N |  |
| Monique Billings | ATL | PHO | Y | N | N |  |
| DeWanna Bonner | CON | CON | Y | Y | Y |  |
| Emma Cannon | IND | LVA | Y | N | N |  |
| Bridget Carleton | MIN | MIN | Y | Y | N |  |
| Layshia Clarendon | LAS | LAS | Y | Y | N |  |
| Natasha Cloud | WAS | PHO | Y | N | N |  |
| Nia Coffey | ATL | ATL | Y | Y | N |  |
| Sydney Colson | LVA | LVA | Y | Y | N |  |
| Diamond DeShields | DAL | CHI | Y | N | N |  |
| Skylar Diggins-Smith | PHO | SEA | Y | N | N |  |
| Stefanie Dolson | NYL | WAS | Y | N | N |  |
| Elena Delle Donne | WAS | none found | N | N | Y | retired/stepped away or did not play |
| Brittney Griner | PHO | PHO | Y | Y | Y |  |
| Megan Gustafson | PHO | LVA | Y | N | N |  |
| Tianna Hawkins | WAS | none found | N | N | N |  |
| Tiffany Hayes | CON | LVA | Y | N | N |  |
| Jonquel Jones | NYL | NYL | Y | Y | N |  |
| Chiney Ogwumike | LAS | none found | N | N | N |  |
| Nneka Ogwumike | LAS | SEA | Y | N | Y |  |
| Candace Parker | LVA | none found | N | N | N | retired/stepped away or did not play |
| Shey Peddy | PHO | none found | N | N | N |  |
| Aerial Powers | MIN | ATL | Y | N | N |  |
| Danielle Robinson | ATL | none found | N | N | N |  |
| Katie Lou Samuelson | LAS | IND | Y | N | N |  |
| Odyssey Sims | DAL | none found | N | N | N |  |
| Alanna Smith | CHI | MIN | Y | N | N |  |
| Breanna Stewart | NYL | NYL | Y | Y | Y |  |
| Kiah Stokes | LVA | LVA | Y | Y | N |  |
| Jasmine Thomas | LAS | none found | N | N | N |  |
| Kristi Toliver | WAS | none found | N | N | N |  |
| Courtney Williams | CHI | MIN | Y | N | N |  |
| Gabby Williams | SEA | SEA | Y | Y | N |  |
| Riquna Williams | LVA | none found | N | N | N |  |

### FA 2025 UFAs (n=38; Sabally and Plum cored, excluded, so n=36)
Outcome source: CBS 2025 training-camp roster (overstates opening-day presence). Stars: 8 (7 on roster, 3 same). Non-stars: 28 (21 on roster, 3 same).
| Player | Old team | 2nd-season team | On roster | Same team | Prior-yr All-Star | Note |
|---|---|---|---|---|---|---|
| Monique Billings | PHO | GSV | Y | N | N |  |
| DeWanna Bonner | CON | IND | Y | N | Y |  |
| Kennedy Burke | NYL | NYL | Y | Y | N |  |
| Emma Cannon | LVA | LAS | Y | N | N |  |
| Jessika Carter | LVA | none found | N | N | N |  |
| Tina Charles | ATL | CON | Y | N | N |  |
| Alysha Clark | LVA | SEA | Y | N | N |  |
| Sydney Colson | LVA | IND | Y | N | N |  |
| Diamond DeShields | CHI | none found | N | N | N |  |
| Elena Delle Donne | WAS | none found | N | N | N | retired/stepped away or did not play |
| Brittney Griner | PHO | ATL | Y | N | Y |  |
| Isabelle Harrison | CHI | NYL | Y | N | N |  |
| Tiffany Hayes | LVA | GSV | Y | N | N |  |
| Natisha Hiedeman | MIN | MIN | Y | Y | N |  |
| Myisha Hines-Allen | MIN | DAL | Y | N | N |  |
| Joyner Holmes | SEA | none found | N | N | N |  |
| Natasha Howard | DAL | IND | Y | N | N |  |
| Brionna Jones | CON | ATL | Y | N | Y |  |
| Kelsey Mitchell | IND | IND | Y | Y | Y |  |
| Tiffany Mitchell | CON | LVA | Y | N | N |  |
| Astou Ndour-Fall | CON | none found | N | N | N |  |
| Kia Nurse | LAS | CHI | Y | N | N |  |
| Nneka Ogwumike | SEA | SEA | Y | Y | Y |  |
| Cheyenne Parker-Tyus | ATL | LVA | Y | N | N |  |
| Kelsey Plum | LVA | LAS | Y | N | Y | cored (excluded) |
| Aerial Powers | ATL | none found | N | N | N |  |
| Mercedes Russell | SEA | LAS | Y | N | N |  |
| Satou Sabally | DAL | PHO | Y | N | N | cored (excluded) |
| Breanna Stewart | NYL | NYL | Y | Y | Y |  |
| Diana Taurasi | PHO | none found | N | N | Y | retired/stepped away or did not play |
| Alyssa Thomas | CON | PHO | Y | N | Y |  |
| Brianna Turner | CHI | IND | Y | N | N |  |
| Courtney Vandersloot | NYL | CHI | Y | N | N |  |
| Victoria Vivians | SEA | none found | N | N | N |  |
| Shatori Walker-Kimbrough | WAS | ATL | Y | N | N |  |
| Erica Wheeler | IND | SEA | Y | N | N |  |
| Sami Whitcomb | SEA | PHO | Y | N | N |  |
| Gabby Williams | SEA | SEA | Y | Y | N |  |

Notes: Griner's 2024 same-team result relies on CBS showing her on PHO in 2024. Taurasi 2025 and Delle Donne 2025 are absent from the roster list; retirement status for Taurasi is UNVERIFIED in my sources. Several "none found" players could have signed late camp contracts that the CBS tracker omits (UNVERIFIED): Powers, DeShields, Holmes, Vivians, Ndour-Fall, J. Carter (2025); Achonwa, Robinson, Sims, R. Williams, Zahui B., Peddy, Hawkins, Toliver, J. Thomas, C. Ogwumike (2024).

## Task 3: The 2026 CBA

What I could confirm, with the authority of each source:
- Restricted free agency still operated in the April 2026 free agency. WNBA.com's "2026 Free Agency: Decoded" describes an RFA as a player with four years of service whose contract expired and who gets a qualifying offer, with a multi-year offer sheet and a right of first refusal for the old team; reserved players have three or fewer years of service; one cored veteran per team at a time; Core Qualifying Offer is a fully guaranteed one-year supermax. Austin's 2026 offer-sheet match (ABC7) shows RFA mechanics in practice. These sources describe the system after the CBA but do not quote the CBA text. Authority: league site, medium. UNVERIFIED against the CBA itself.
- Rookie scale length: not stated anywhere I found. ESPN's explainer says standard rookie deals had been three years with a club option for a fourth and does not say whether the new CBA changes it. WNBA.com refers to a "fourth-year team option in a Rookie Scale contract". The 2025 rookie scale table on CBS runs four seasons with the last a team option. So 3 guaranteed years plus a fourth-year option (4 years total) is consistent with all sources, but no source states the new CBA's length. UNVERIFIED.
- Rookie-scale changes: first or second team All-WNBA players on rookie contracts can sign a maximum contract in their fourth year (EPIC provision per ESPN: renegotiate year four and agree to a three-year extension); a rookie-scale MVP could qualify for the supermax; a rookie-scale player who signs an extension of at least three years cannot be cored afterward (AOL/ESPN syndication).
- Core rules: Her Hoop Stats says the cap on core use is unchanged for 2026 (one per team, ineligible after two seasons under a core contract); a reported change limiting coring to players with six or fewer years of service starts in 2027 (cited to Front Office Sports in AOL article, and Her Hoop Stats). Core QO is the supermax, about $1.4 million in 2026 (Her Hoop Stats).
- Cap and salary: supermax $1.4 million, minimum above $300,000, cap $7 million in year 1 (AOL article).
- Older rule (pre-2026): RFA = four years of service (WNBA.com Decoded, edited for 2024), cores limited to two seasons under a core contract since 2022 (CBS).
- Core outcomes 2026 (ABC7): Gray (ATL, finalizing three-year max-plus), Atkins (CHI, traded to LAS), Ogunbowale (DAL, returned), Mitchell (IND, finalizing one-year supermax), Plum (LAS, one year), Collier (MIN, one year supermax), Ionescu (NYL, three years), Carleton (Portland, three-year max), Magbegor (SEA, re-signed), Mabrey (Toronto, agreed two years). 7 of 10 stayed with the same franchise (Atkins was traded to LAS; Carleton and Mabrey went to the new Portland and Toronto teams). Outcomes for some are "finalizing" or "agreed" rather than signed.

## Sources
- Her Hoop Stats 2022 list: https://herhoopstats.substack.com/p/wnba-2022-free-agents-list
- Her Hoop Stats 2024 list: https://herhoopstats.substack.com/p/2024-wnba-free-agency-list
- Her Hoop Stats 2025 list: https://herhoopstats.substack.com/p/2025-wnba-free-agency-list
- Her Hoop Stats 2026 list: https://herhoopstats.substack.com/p/2026-wnba-free-agency-list
- Her Hoop Stats 2026 core decisions: https://herhoopstats.substack.com/p/2026-wnba-core-decisions-free-agency
- Just Women's Sports 2023 list (RFA list): https://justwomenssports.com/wnba-free-agency-list-unrestricted-restricted-contracts/
- Winsidr 2023 tracker: https://winsidr.com/2023/01/2023-wnba-free-agent-tracker/
- Wikipedia transactions: https://en.wikipedia.org/wiki/List_of_2022_WNBA_season_transactions , https://en.wikipedia.org/wiki/List_of_2023_WNBA_season_transactions , https://en.wikipedia.org/wiki/List_of_2024_WNBA_season_transactions , https://en.wikipedia.org/wiki/List_of_2025_WNBA_season_transactions
- Wikipedia drafts: https://en.wikipedia.org/wiki/2018_WNBA_draft , 2019_WNBA_draft , 2020_WNBA_draft , 2021_WNBA_draft , 2022_WNBA_draft (same base URL)
- Wikipedia All-Star games: https://en.wikipedia.org/wiki/2023_WNBA_All-Star_Game , https://en.wikipedia.org/wiki/2024_WNBA_All-Star_Game
- Wikipedia player pages used: Jocelyn Willoughby, Asia Durr, Ruthy Hebard, Chennedy Carter, Marina Mabrey, Gabby Williams, Cayla George, Yvonne Turner (en.wikipedia.org/wiki/<Name>)
- CBS 2024 roster tracker: https://www.cbssports.com/wnba/news/wnba-2024-roster-tracker-a-look-at-all-12-teams-players-as-final-cuts-opening-night-approach
- CBS 2025 roster tracker: https://www.cbssports.com/wnba/news/wnba-2025-roster-tracker-a-look-at-all-13-teams-players-as-training-camps-open
- CBS 2024 free agency tracker: https://www.cbssports.com/wnba/news/2024-wnba-free-agency-tracker-candace-parker-re-signing-with-aces-elena-delle-donne-stepping-away
- CBS 2025 free agency explainer: https://www.cbssports.com/wnba/news/2025-wnba-free-agency-explained-key-dates-types-of-free-agents-core-players/
- WNBA.com Free Agency Decoded: https://www.wnba.com/news/wnba-free-agency-decoded and https://www.wnba.com/news/2026-wnba-free-agency-decoded
- WNBA.com every deal 2025 list: https://wnba.com/news/free-agency-every-deal-2025
- ABC7 2026 tracker: https://abc7.com/post/wnba-free-agency-trade-tracker-2026-deals-news-moves/18862940/
- ESPN CBA salary explainer: https://www.espn.com/wnba/story/_/id/48271630/wnba-cba-collective-bargaining-agreement-salary-supermax-rookie-wages-contracts
- AOL CBA rookie article: https://www.aol.com/articles/wnba-cba-rookies-raise-path-012025431.html
- Yahoo CBA explainer: https://sports.yahoo.com/wnba/article/everything-you-need-to-know-about-the-wnbas-new-cba-and-upcoming-season-173735615.html
- WNBA Pulse Hub 2026 rules (secondary): https://wnbapulsehub.com/news-center/wnba-free-agency-rules-2026
- Raw data and scripts: /home/claude/work/research/data/calc.py, calc2.py, ufa_rows_final.json
