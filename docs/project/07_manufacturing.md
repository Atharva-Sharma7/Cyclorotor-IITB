# 7. Manufacturing, assembly and cost

The full plan is `docs/research/manufacturing_assembly_plan.md` (revision 4, CAD v21.3); the costed parts list is `docs/research/BOM_v21_3.csv`, generated from the CAD by `cad/v21_3/checks/make_bom_v21_3.py`.

## 7.1 Make/buy split

| Class | Pieces | Mass |
|---|---|---|
| Composite, made in house (blades, spiders, side plates, motor pad) | 14 | 122.8 g |
| CFRP tube and strip, bought and cut (spars, shaft, standoffs, rods, struts) | 19 | 109.2 g |
| Machined metal (cranks, hubs, cartridge, insert, pins, rings) | 42 | 97.8 g |
| PA-CF printed (turntable gear, shaft pulley, gearmotor cradle) | 3 | 18.0 g |
| Bought, used as supplied (motor, gearmotor, bearings, bushings, fasteners) | 34 | 147.3 g |
| Purchased, not modelled (ESC, wiring, belt, adhesive) | 5 items | 35.7 g |
| **Module** | **112 solids** | **530.8 g** |

## 7.2 What the plan covers

- **Processes per part:** blade moulding over the spar with CG trim to 25 % chord; sandwich panels routed in one CNC program so all pivot bores share one datum; turned and milled 6061/7075 parts; PA-CF prints.
- **Fits and tolerances** for every interface (ISO 286-1), including the locating and floating bearings, the greased iglidur X pivots and the cross-pinned crank.
- **Jigs:** blade mould, cage jig, rod jig (115.08 ± 0.05 mm), crank-angle gauge with the cross-pin drill guide, frame jig.
- **Assembly sequence:** six sub-assemblies, then final assembly top-down, with a pitch check against the CAD (+45.70° / −27.13°).
- **Balancing:** ISO 21940-11 G6.3 at 2505 rpm (0.025 g per spider plane at r 110), two-plane influence-coefficient method.
- **Commissioning:** motor bench test, modal tap test, eccentric compliance pull test and pre-set trim, then the spin programme.
- **Mass headroom:** T/W stays above 2.5 at the 13.83 N low edge up to a 564 g build, 23.2 g above the expected build.

## 7.3 Cost and schedule

| | Prototype (first module) | Per module, batch of 5 |
|---|---|---|
| Components (parts and purchased items) | Rs 64,285 | Rs 42,267 |

Component cost only, from the BOM; import duty and courier, consumables, tooling, build equipment and labour are not included. Twelve small new lines are still to quote and are not in the figure.

Build plan: 5 weeks from the go-ahead, long-lead items (belt, gearmotor, bearings, ESC, motor, adhesives) ordered in week 1.
