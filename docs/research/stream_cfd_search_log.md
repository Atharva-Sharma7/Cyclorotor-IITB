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
