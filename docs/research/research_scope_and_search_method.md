# Research Scope and Search Method

Version 1, 2026-11-07.

## 1. Question being answered
What cyclorotor module architecture gives the most defensible prediction of **≥ 10 N static thrust at module T/W > 2.5 (module mass < ~408 g at 10 N), with demonstrated thrust vectoring**? It must also be buildable by a student team and scoreable against the official CycloProp criteria (see `challenge_requirements.md`).

The objective metric follows from the rules, not from preference. The primary metric is **thrust per unit module mass at a credible operating point**. The secondary metric is power loading (N/W), because power sets the motor mass and therefore the module mass. Maximum raw efficiency is not itself scored.

## 2. Inclusion criteria
- **Direct**: experimental or numerical studies of cycloidal rotors, cyclogyros or cycloidal propellers in air, at any scale. MAV and small-UAV scale (R ≈ 50–300 mm, Re_c ≈ 10⁴–10⁵) is weighted highest.
- **Adjacent**: VAWT with pitching blades, oscillating/pitching airfoils, dynamic stall, low-Re airfoil data, Voith-Schneider propellers, flow-curvature effects, CFD best practice for rotating and pitching blades.
- Exclusions: marine Voith-Schneider papers without transferable aerodynamics; popular-press articles (these are recorded as context only and never used as evidence).

## 3. Sources and access rules
- Discovery: Crossref API, OpenAlex API, Semantic Scholar API, Google Scholar (via web search), NASA NTRS, arXiv, institutional repositories (UMD DRUM, TAMU OAKTrust, etc.), Google Patents, publisher landing pages.
- Every DOI is checked against Crossref or OpenAlex. Full text is used only when legitimately open (OA journal, repository copy, thesis, government report). No paywall bypass.
- Each note records full-text status: FULL TEXT / ABSTRACT ONLY / METADATA ONLY. Details beyond the abstract are never recorded for non-full-text papers.

## 4. Process
1. Parallel discovery streams with disjoint ID ranges (UMD/TAMU lineage; international and historical; CFD and unsteady aerodynamics; mechanisms, patents and builds).
2. Citation chaining: foundational papers → their references → papers citing them (OpenAlex `cites:` filter / Semantic Scholar citations).
3. Deduplication by DOI, then normalised title + first author + year. Conference and journal versions of the same study are linked, not merged.
4. Stop when new queries and chaining return mainly duplicates. The reached coverage limit is stated in `research_search_log.md`.

## 5. Evidence grading
| Grade | Meaning |
|---|---|
| A | Measured experimental data, full text read, test conditions known |
| B | Validated CFD, or experiment with incomplete conditions |
| C | Unvalidated CFD or analytical model |
| D | Abstract-only claim, secondary citation, or hypothesis |

Major design decisions require at least two independent sources at grade B or better, or an explicit statement that this evidence is missing.

## 6. Known coverage limitations
- Many core AIAA, JAHS and Elsevier cyclorotor papers are paywalled. For these we rely on abstracts plus open theses that contain the same data (e.g. doctoral dissertations).
- Chinese and Korean language literature is under-represented.
- Search covers only what is web-indexed as of 2026-11-07.
