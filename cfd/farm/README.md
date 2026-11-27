# CFD laptop farm (26 Nov 2026)

**What it is.** Six team laptops each run one whole 2D CFD case in WSL Ubuntu. They all use OpenFOAM Foundation 14, build 20261008 (pinned and held), the same build as the main laptop.

**Why one case per laptop.** One case cannot usefully be split across laptops:
- every time step needs the one before it;
- splitting the mesh across laptops means exchanging data many times per time step over Wi-Fi;
- at 248k cells each of today's 6 parts is already about 41k cells.

So the kit spreads *cases*, not parts of one case.

## Files

| File | Purpose |
|---|---|
| `farm.sh` | What teammates run: `setup`, `list`, `run <case>`, `status`, `stop`, `pack` |
| `TEAM_STEPS.md` | Plain steps for teammates |
| `build_packages.sh` | Builds the shippable kit `C:\CycloProp\cyclo_farm` from the committed case folders and the generator meshes (md5 checked) |

**Kit contents** (`C:\CycloProp\cyclo_farm`): `farm.sh`, `TEAM_STEPS.md`, `results/`, and `cases/*.tar.gz`. Each case is about 17 MB and holds:
- `0`, `constant`, `system`, `case_meta.txt`;
- `cyclo2d.msh`;
- `prep_case.sh`;
- `farm_manifest.txt`.

## Tested on the main laptop (26 Nov 2026)

These steps were tested in a throw-away HOME, on 2 ranks:
- list, start, status, stop (`stopAt writeNow`);
- restart from the saved time, with a second `forces.dat` segment;
- pack;
- `tools/cfd/post_forces.py` on the unpacked pack.

`setup` was not run here, because OpenFOAM is already installed. The commands it uses are the ones that installed this laptop. Build 20261008 is in the dl.openfoam.org index for both `noble` (24.04) and `resolute` (26.04).

## Cases

> **27 Nov:** `og_rod1135` gave 6-8 % less thrust and 5-8 % more power than production at the same revolutions (`cad/v21_3/CHANGES.md` item 6). So `rod1135_2495`, `rod1135_2495_hot40` and `rod1141` no longer feed a design decision; `TEAM_STEPS.md` marks them "Do not run". The rods stay 115.08 mm. A revised list is waiting for the lead's OK.

| Package | Case folder | Mesh | Compare with |
|---|---|---|---|
| `cyclo2d_og_rod1135` | `cfd/og_rod1135` | `rod1135` | Production re-run, revolutions 7-8 and 11-12 (running on the main laptop) |
| `cyclo2d_og_rod1135_2495` | `cfd/og_rod1135_2495` | `rod1135_2495` (= `rod1135` mesh) | `cyclo2d_og_2495` |
| `cyclo2d_og_2495` | `cfd/og_2495` | `r2495` (= production mesh) | Baseline for the row above |
| `cyclo2d_og_rod1135_2495_hot40` | `cfd/og_rod1135_2495_hot40` | `rod1135_2495` | `cyclo2d_og_rod1135_2495`: the thrust ratio over the density ratio 1.127/1.2 gives the Reynolds-number effect |
| `cyclo2d_og_rod1141` | `cfd/og_rod1141` | `rod1141` | Production re-run and `og_rod1135` (checks the LOM-1 trend) |
| `cyclo2d_og_gridcheck` | `cfd/og_gridcheck` | `prod` | `og_medium` and production, revolutions 7-8 (`cfd/og_checks/compare_runs.py`) |

**Agreed with the review session ("CycloProp Stage 2 technical evaluation"), 26 Nov:**
- `og_gridcheck` and `og_2495` run on team laptops. That session post-processes them.
- The paused local grid check stays on the main laptop as a fallback until the farmed one is past revolution 2 with no errors.
- **Every case runs on 6 ranks** (`farm.sh` default), the split of production, medium, dtcheck, outer6 and rod1135.

## Results coming back

Each pack is `<case>__<host>__<UTC>.tar.gz`. It contains:
- `postProcessing/`, `case_meta.txt`, `system/` and the `constant` dictionaries;
- the logs;
- `farm.status`, `status.txt` and `machine.txt` (CPU, ranks, OpenFOAM build).

To process one:
1. Unpack it into its own folder.
2. Run:
   ```
   python -E tools/cfd/post_forces.py <folder> --revs_avg 2 --t_end <8 or 12 x period [s]>
   ```

Restart segments (`postProcessing/*/<time>/forces.dat`) are handled by `tools/cfd/input_power.py`.

A different laptop or rank count changes the last digits of every step. For this periodic flow the revolution-averaged forces should agree closely, but that has **not** been measured. If a comparison is marginal (near the +5 % gate), check it by running both cases with the same rank count.
