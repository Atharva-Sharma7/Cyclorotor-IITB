# cyclo2d_og_rod1135: 113.5 mm rods (T/W lever test, 26-27 Nov 2026)

- Case: `cfd/og_rod1135`, which is production (`cfd/og_prod`) with 113.5 mm rods instead of 115.08 (see `case_meta.txt`). 2284 rpm, 6 ranks.
- **The run did not finish.** It started 26 Nov 14:26 UTC and was stopped at t = 0.2936 s (11.2 of 12 revs) on 27 Nov, 11:55:58 UTC, when the background tasks of both Claude sessions on this laptop were ended. The last full save is t = 0.288966725 s (11.0 revs) in the WSL case folder, so it can be resumed from there (`startFrom latestTime`).
- `history_rod1135.csv` is from `python -E tools/cfd/post_forces.py <case> --revs_avg 1 --t_end 0.2889667 --csv ...`. It has 3D-span scaling and the same columns as `../cyclo2d_og_prod_rerun/history_prod_rerun.csv`, and it runs to 11.0 revs.
- The result (time-weighted means over the same revolutions as the production re-run) is in `cad/v21_3/CHANGES.md` item 6: 5.7-8.0 % less thrust and 5.2-7.9 % more power. It failed the +5 % thrust gate, so the rods stay 115.08 mm.
