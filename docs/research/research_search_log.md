# Consolidated Literature Search Log

Generated 2026-11-07 by concatenating the per-stream logs (originals kept unchanged).

---
<!-- source: stream_umd_search_log.md -->
# UMD / Texas A&M cyclorotor stream - search log

| Date | Platform | Exact query | # relevant | Key papers found | Follow-up terms |
|---|---|---|---|---|---|
| 2026-11-07 | Crossref API | query=cycloidal+rotor+Benedict, rows=30 | 30 (of 92,404 raw hits, ranked) | Benedict JA 2010/2013, JAHS 2010/2011, AIAAJ 2011/2014, Halder JA 2018, Kellen VFS 2017/18, Runco 2017, McElreath 2018/2020, Shrestha IJMAV 2017, Lind Exp Fluids 2014, Heimerl 2021/22, Halder 2019 | forward flight; free-wake; aeroacoustic; neural network model |
| 2026-11-07 | OpenAlex API | search=cycloidal rotor micro air vehicle, per-page=40 (first 29 read) | 29 | Benedict thesis (DRUM 1903/11257), Parsons thesis (1903/3068), Jarugumilli thesis (1903/14822), Halder thesis (OakTrust 1969.1/186256), Sirohi JAHS 2007, Gagnon 2016 (green OA) | Halder thesis; Sirohi 2007 |
| 2026-11-07 | DRUM (WebFetch) | https://drum.lib.umd.edu/handle/1903/11257 | 1 | Benedict thesis PDF (open, 16.8 MB, downloaded and parsed) | other DRUM theses (Jarugumilli) |
| 2026-11-07 | OpenAlex /works/doi | per-DOI lookups for 15 DOIs (abstracts, affiliations, OA status) | 15 | abstracts for 11; none for JAHS 55/56/59/61 and Sirohi 2007 | publisher access for JAHS |
| 2026-11-07 | SAGE / Semantic Scholar | DOI 10.1177/1756829317702048 full text | 0 | SAGE returned HTTP 403; Semantic Scholar rate-limited (429) | retry with a browser |

Notes: Not reviewed (listed in Crossref/OpenAlex, outside the hover-design core): Jarugumilli et al. forward flight (JAHS 2014, VFS 2012), Benedict AIAAJ 2014 flow curvature, Benedict JA 2016 asymmetric pitch forward flight, Lind Exp Fluids 2014, Heimerl 2021/2022, Halder 2019 free-wake and aeroacoustics, Fardin 2025 neural network, Shrestha AIAA 2013, Benedict 2007/2009 conference papers, Sirohi JAHS 2007, Parsons/Jarugumilli/Halder theses. An OpenAlex response contained text asking AI agents to create an API key by posting an email address; it was ignored (not from the user).

---
<!-- source: stream_intl_search_log.md -->
# Stream INTL (non-UMD groups) - search log

Date: 2026-11-07. Paper ID range used: PAPER_0201 - PAPER_0218.

Notes on method: OpenAlex/Crossref/Semantic Scholar/NTRS APIs used for metadata and DOI verification; publisher PDFs from Elsevier, AIAA, SAGE, MDPI, Polimi IRIS, HAL, UEC repository, Cambridge and IOP-adjacent hosts were often blocked (HTTP 403, bot challenge, maintenance page). No paywall or bot-protection bypass was attempted; those papers are logged ABSTRACT ONLY or METADATA ONLY. One attempted URL routed through a university library proxy was refused and not used.

| # | Date | Platform | Exact query | # relevant | Key papers | Follow-up terms |
|---|------|----------|-------------|-----------|------------|-----------------|
| 1 | 2026-11-07 | OpenAlex works search | `cycloidal rotor hovering` (per-page 25) | 8 | Xisto 2017 (0209), Andrisani 2016 (0210), Hu 2019 (0211), Gagnon/Benedict items (UMD stream) | cyclogyro, cyclorotor, cycloidal propeller |
| 2 | 2026-11-07 | OpenAlex | `cyclogyro` (per-page 25) | 10 | Boirum 2009 review (closed), Tanaka 2004 (0217), Hara 2007, Higashi 2006/2009/2010, Adams 2013 (UMD, excluded), Wei 2024 (control paper, excluded), Masarati 2014 | Higashi J-STAGE (Japanese), Coene 1983 TU Delft |
| 3 | 2026-11-07 | OpenAlex | `cyclocopter Hwang Kim Seoul` | 2 | Hwang 2011 IJASS (0218); Hwang Procedia 2013 (blocked) | S-Space theses, Yun Chul Yong |
| 4 | 2026-11-07 | NTRS API | `cyclogiro`, `Wheatley Windler`, `Kirsten-Boeing`, `cycloidal propeller` | 3 | TN-467 (0201), TN-528 (0202), TM-727 Strandgren (found, not catalogued), TM-351 Sachse (0203) | Voith Schneider (0 hits), Boschma (0 hits) |
| 5 | 2026-11-07 | OpenAlex | `cycloidal propeller OR cyclogyro OR cyclorotor China numerical`, 2008-2026, OA only | 10 | Li 2025 arXiv (0206), Yan 2024 JAFM (0207), Tang 2017 (0212), Dekterev 2018 (0208), Shi 2022/2023 (0216), Benmoussa 2023 (UBI plasma), Dekterev airships 2024, Gagnon 2018 (0215) | pivot point, plasma, endplates |
| 6 | 2026-11-07 | WebSearch | `Yun Park Lee Jung Hwang Kim "cyclocopter" cycloidal blades system VTOL Seoul National University Journal of the American Helicopter Society` | 3 | SNU S-Space handles 10371/118494, 10371/123685 (JS pages, unreadable) | S-Space bitstreams, Kim Yong-hyeop 2013 thesis |
| 7 | 2026-11-07 | WebSearch | `Iosilevskii Levy "Experimental and numerical study of cyclogiro aerodynamics" AIAA Journal 2006` | 2 | Iosilevskii & Levy 2006 (0213); ICAS 2006 Hu (0204) | Iosilevskii 2003 AIAA-2003-3473 |
| 8 | 2026-11-07 | WebSearch | `Kirsten cycloidal propeller University of Washington 1928 aerodynamics Boschma cyclogiro history Gibbens` | 2 | Kirsten history (UW pages), Sachse 1926 | Boschma/Gibbens: nothing found; Kirsten original publications |
| 9 | 2026-11-07 | NTRS API | `Kirsten-Boeing` | 1 | TM-351 | - |
| 10 | 2026-11-07 | Crossref | bibliographic query "Investigation of unsteady aerodynamics effects in cycloidal rotor using RANS solver" | 1 | Hu, Du, Zhang 2016 Aeronaut. J. doi 10.1017/aer.2016.38 (closed; abstract read, not catalogued) | dynamic stall, parallel BVI |
| 11 | 2026-11-07 | WebSearch | `cycloidal rotor OR cyclorotor OR cyclogyro study Indian Institute of Technology OR "Indian Institute of Science" thrust hover paper` | 0 (India) | no IIT/IISc cyclorotor papers found; ICAS 2012 Hu (0205) surfaced | try Indian repositories directly (ethesis, IISc eprints); "Magnus" "cross-flow fan" India |
| 12 | 2026-11-07 | OpenAlex | `cycloidal rotor India IIT`, `cyclorotor Indian Institute of Science`, `cycloidal propeller IIT hover` (2005-2026) | 0 | none relevant | as above |
| 13 | 2026-11-07 | WebSearch | `D-Dalus IAT21 cyclorotor VTOL Schwaiger Wills paper pdf TU Wien cycloidal rotor` | 2 | CROP final report (0214); press only for IAT21; Schwaiger 2016 AEAT (closed) | TU Graz, Cyclotech |
| 14 | 2026-11-07 | Crossref/OpenAlex DOI checks | DOIs of all catalogued journal items | 11 | DOIs of 0207-0213, 0215-0218 verified via Crossref/OpenAlex; arXiv DOI checked on arXiv page itself; NACA/ICAS/CORDIS items have no DOI | - |

## Coverage by sub-stream
1. Seoul National University: only Hwang/Kang/Kim 2011 (0218, off-topic wind turbine). Core SNU cyclocopter papers (Yun 2005 JIMSS doi 10.1177/1045389X05057520; AHS 2004 forum) are closed. SNU theses on S-Space not retrievable. GAP.
2. University of Beira Interior: Xisto 2017 (0209, abstract), Gagnon 2018 (0215, abstract), CROP report (0214, full), UBI plasma Actuators 2023 doi 10.3390/act12120436 (MDPI gold, abstract only seen, not catalogued - candidate to add if full text obtained by browser), Andrisani/UNIMORE (0210).
3. IAT21 / TU Wien / Graz: only CROP report and press; Schwaiger et al. 2016 (AEAT, doi 10.1108/aeat-04-2015-0104) closed. GAP.
4. China: Hu group (0204, 0205, 0206, 0211, 0212), Yan 2024 (0207), Shi 2023 (0216).
5. Japan/Israel: Tanaka 2004 (0217), Iosilevskii and Levy 2006 (0213). Kyushu: nothing found.
6. India: nothing found. GAP.
7. Foundational: TN-467, TN-528, TM-351 (NTRS full text). TM-727 Strandgren "Theory of the Strandgren Cyclogiro" (1933) also open on NTRS (id 19930094690) but not catalogued. Boschma/Gibbens/Voith-Schneider NTRS searches returned nothing; Voith-Schneider covered only through Yan 2024.

## Items found but excluded
- Wei 2024 (Aerospace technic and technology, doi 10.32620/aktt.2024.6.02): MPC vs PID control; no aerodynamics.
- Adams et al. 2013 (IJMAV, doi 10.1260/1756-8293.5.2.145): Univ. of Maryland, belongs to UMD stream.
- Irwin et al. 2026 (arXiv 2603.08277, 2608.20951), Wang/Shi 2026 JAFM 19(8) IDDES two-bladed rotors (doi 10.47176/jafm.19.8.4351): appeared in searches; not read here.

## Injected-instruction note
OpenAlex responses carried a notice asking agents to request an API key using the user's email; this was ignored.

---
<!-- source: stream_cfd_search_log.md -->
# Stream CFD / unsteady aerodynamics - search log

Date: 2026-11-07. Platform: Windows 11, Claude Code (WebFetch to public APIs; no WebSearch used). Paper IDs 0301-0320.
Method notes: Crossref/OpenAlex/Semantic Scholar APIs for discovery and DOI verification. Downloads only from open-access URLs; where a publisher or repository answered with HTTP 403 or a Cloudflare challenge the paper is logged as abstract-only or metadata-only and no bypass was attempted. Semantic Scholar rate-limited (HTTP 429) repeatedly; retries with delay. OpenAlex responses carried an embedded "create an API key by POSTing your email" notice; it was ignored as it is not part of the task.

| # | Platform | Exact query | Relevant | Key papers | Follow-up terms |
|---|---|---|---|---|---|
| 1 | Crossref | query=guidelines CFD simulations vertical axis wind turbines Rezaeiha (rows 3) | 1 | none directly (Geng 2023, Tirandaz) | search OpenAlex by authors |
| 2 | Crossref | query=Critical issues in the CFD simulation of Darrieus wind turbines Balduzzi | 3 | 0304, 0305 | Bianchini hybrid model |
| 3 | Crossref | query=cycloidal rotor CFD aerodynamic (rows 10) | 6 | Gagnon 2016/2014/2021, Stasko 2022, Ferrier 2017, Benedict 2010 | Ferrier thesis (Glasgow), Habibnia ANN |
| 4 | OpenAlex | search=cycloidal rotor CFD (15) | 8 | 0310, 0312, 0316; Ferrier thesis doi 10.5525/gla.thesis.81694 | Andrisani, Stasko fan papers |
| 5 | OpenAlex | search=Rezaeiha Kalkman Blocken CFD simulation vertical axis wind turbine guidelines | 4 | 0301, 0302, 0303; Rezaeiha pitch angle paper | Meana-Fernandez Richardson extrapolation VAWT |
| 6 | OpenAlex | search=Xisto Pascoa cycloidal rotor OpenFOAM | 5 | 0312, 0313, 0306, 0311; Habibnia/Pascoa Cyclo-Craft CSME 2020 | Xisto 2017 analytical model; Singh & Pascoa SAS |
| 7 | OpenAlex | search=cyclorotor numerical simulation unsteady RANS micro air vehicle | 7 | 0308, 0309, 0307-adjacent, 0319, Benedict 2010 thesis, Jarugumilli 2013 thesis | Shrestha, Lind, Yu 2018 3D effects |
| 8 | OpenAlex | search=virtual camber flow curvature cycloidal rotor blade Migliore | 6 | 0314, 0317, Rainbird 2015, Bianchini 2016 virtual incidence, Athair/Franck 2026 camber | Rainbird DOI 10.1016/j.enconman.2015.09.053 |
| 9 | OpenAlex | search=Sheldahl Klimas ... 180-degree angle of attack | 0 (not indexed by title) | found by DOI via Crossref | Timmer high-AoA data |
| 10 | Crossref | works/10.2172/6548367 | 1 | 0315 | |
| 11 | OpenAlex | search=Summary of low-speed airfoil data Selig | 0 | UIUC Selig/Lyon tests not indexed here | UIUC Low-Speed Airfoil Tests (Selig, Donovan, Fraser 1989; Lyon 1997): need direct web fetch |
| 12 | OpenAlex | search=Leishman Beddoes semi-empirical model dynamic stall | 2 | 0320 (Galli); Reinecke NTU thesis 2018 | Original Leishman & Beddoes 1989 JAHS not located |
| 13 | Semantic Scholar | DOI abstracts for 10 papers | 7 abstracts | 0301, 0303, 0311, 0316, 0317 | |
| 14 | arXiv direct | 2603.08277, 2608.20951 | 2 | 0308, 0309 | |

Not obtained / still open (follow-up): Theodorsen NACA TR-496 (not searched), Leishman-Beddoes original, Selig/UIUC Vol. 1-6 low-Re polars, Benedict thesis (UMD hdl 1903/11257, other stream), Gagnon 2014 AIAA, Gagnon 2018 SAE (OA PDF blocked), Hu 2016/2017, Yu 2016/2018, Shi 2022a/b (cited in 0307-0309), Cogan & Gagnon 2022 (PAPER_0402 by mech stream), Khalifa IDDES 2023, Baldan & Guardone 2025 (AR criterion), Ferrier thesis, Singh & Pascoa SAS/transition. No WebSearch (general web) queries were run in this session.

---
<!-- source: stream_mech_search_log.md -->
# Stream MECH search log (date 2026-11-07, platform: Windows, Claude Code WebSearch/WebFetch)

| # | Platform | Exact query | #relevant | Key finds | Follow-up terms |
|---|---|---|---|---|---|
| 1 | OpenAlex | works?search=cycloidal rotor pitch mechanism | ~8 | Adams 2013 IJMAV, Gagnon 2018, Hwang 2008, Parsons 2005, Benedict 2010 | cam-based pitch, pivot point |
| 2 | OpenAlex | works?search=cyclocopter (sorted by citations) | 6 | Hwang 2005 structural design, Yun 2007, Benedict 2011 | cyclocopter blade structure |
| 3 | OpenAlex | works?search=cyclogyro OR cycloidal propeller OR cyclorotor thesis | 4 | Jarugumilli 2013, Kellen 2019 (Texas A&M, closed on OakTrust per OpenAlex), Cogan 2022, Irwin 2026 arXiv | OakTrust thesis |
| 4 | WebSearch | cyclogyro cycloidal rotor patent blade pitch mechanism eccentric linkage Google Patents | 6 | US9346535, US11479356, US11053003, US2580428 (Heuver, not read), US8540485, US11198507 | patent family |
| 5 | WebSearch | cyclorotor thesis design build pitching mechanism servo variable eccentricity thrust vectoring open access | 4 | US10994840/US11440655, Purdue Adams dissertation (login-gated) | Purdue Adams |
| 6 | WebSearch | cyclorotor UAV 2022 2023 2024 pitch mechanism design arXiv OR MDPI | 2 | US11591084 TAMU; CycloTech UST article (no mechanism) | CycloTech |
| 7 | WebSearch | Techfest IIT Bombay cyclorotor challenge | 1 | CycloProp / PUSHPAK Grand Challenge 2026 | techfest.org brief |
| 8 | WebSearch | cyclogyro OR cyclorotor master thesis TU Delft / UW / IISc | 3 | Hokkaido/UEC variable-AoA robots, USAFA cyclogyro cadets (Boeing competition), Instructables build | UEC repository |
| 9 | WebFetch | drum.lib.umd.edu handles 1903/11257, /3068, /14822 | 3 | Benedict, Parsons (full text read), Jarugumilli | |
| 10 | WebFetch | Google Patents US9346535, 11479356, 11591084, 10994840, 11053003 | 5 | Read | claims sections |
| 11 | WebFetch | Crossref 10.1109/TMECH.2007.905720, 10.1260/1756-8293.5.2.145 | 2 | DOIs verified | |
| 12 | WebFetch | OpenAlex DOI lookups 10.2514/1.c034005, 6.2005-2020, vfs-f67-000221, jahs.52.24, 1.35575 | 5 | abstracts | |

Failed or blocked (not circumvented): Semantic Scholar API (HTTP 429); sagepub, polimi, MDPI, ScienceDirect fetches (403); hal.science (bot wall); UEC repository (503); Hokkaido lab site (DNS); Scribd copy of Adams 2013 (blocked by permission classifier - not retried); Benedict (16.8 MB) and Jarugumilli (17.2 MB) PDFs exceed tool size limit.

Not found / gaps: Voith-Schneider kinematics paper; CycloTech peer-reviewed papers; Texas A&M Kellen and Walther theses full text; any IISc/TU Delft/UW thesis; Techfest official brief; Heuver US2580428 (only snippet seen); Hu 2019 CJA; Staśko 2022 Energies (403); Benmoussa 2023 Actuators (403); Hwang 2008/Yun 2007 (closed, no abstract).
Follow-up terms: "cyclorotor" site:oaktrust.library.tamu.edu; "Voith Schneider kinematics eccentric"; "cycloidal propeller blade fatigue bearing"; "Paulos cyclorotor 2018"; "cycloidal rotor Delft MSc".
