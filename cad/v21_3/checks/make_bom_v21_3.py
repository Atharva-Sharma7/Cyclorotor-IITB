"""BOM v21.3 = BOM v21.1 + CAD v21.3 masses + the parts and changes of checklist items 1-19 (27-29 Nov 2026).

Reads  docs/research/BOM_v21_1.csv and cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv
Writes docs/research/BOM_v21_3.csv (v21.1 file left unchanged).
Prices: only quotes actually read are entered (igus XFM-0810-08, igus.eu 27 Nov 2026); every other new
line is marked "to quote" and is left out of the cost total, which says how many lines it excludes.
The cost total is the component cost only (part and purchased lines); import duty and courier, consumables,
tooling, build equipment and labour are not in it (30 Nov 2026).
Run: python -P -E cad/v21_3/checks/make_bom_v21_3.py
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "docs/research/BOM_v21_1.csv"
MASS = ROOT / "cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv"
OUT = ROOT / "docs/research/BOM_v21_3.csv"

rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
cols = list(rows[0].keys()) + ["mass_v21_3_cad_g", "v21_3_change"]

mass = {}
MODULE = ""
for ln in open(MASS, encoding="utf-8"):
    p = ln.strip().split(",")
    if len(p) >= 2 and p[0] == "MODULE_TOTAL_g":
        MODULE = p[1]
    if len(p) >= 2 and p[0] not in ("part", "") and not p[0].endswith("_g"):
        try:
            mass[p[0]] = float(p[1])
        except ValueError:
            pass


def cad_mass(name_field):
    names = [n.strip() for n in name_field.replace("\n", ";").split(";") if n.strip()]
    if not names or names[0].startswith("(removed") or names[0] in ("-", ""):
        return ""
    tot, hit = 0.0, False
    for n in names:
        base = n
        if n in mass:
            tot += mass[n]; hit = True
        else:
            # grouped suffix names such as Standoff_90 / Strut_210
            for k, v in mass.items():
                if k == base or (k.startswith(base.rsplit("_", 1)[0] + "_") and base[-1].isdigit() and k == base):
                    tot += v; hit = True
    return f"{tot:.2f}" if hit else ""


CHANGES = {
    "PivotBushing": dict(
        material="igus XFM-0810-08: iglidur X flange bearing, ID 8, OD 10, L 8, flange 15 x 1 (FM-0810 series)",
        supplier_india="igus.eu (India pricing shown), ready to ship in 24 h (read 27 Nov 2026)",
        unit_inr_proto="714.54", total_inr_proto="5716", unit_inr_batch5="714.54", total_inr_batch5_per_module="5716",
        cost_basis_or_source="igus.eu search result XFM-0810-08, 714.54 INR/pc for 1 pc (27 Nov 2026); batch price not checked",
        v21_3_change="Item 11: real igus part (was a non-catalogue OD 11 / flange 14 iglidur J); 8 mm length kept and greased; spider bores 10.1"),
    "CrankPin": dict(material="Hardened dowel Ø4 m6/p6 (≥ 50 HRC), all four 27.5 mm, plain; 2 bonded 6061 retainer collars per pin",
                     process="College lathe: cut all four to 27.5 mm; press into the crank's Ø4 H7 bore with Loctite 648 (0.5 × 45° exit chamfer); bond the retainer collars",
                     v21_3_change="Equal pins: all four 27.5 mm (z -42.5..-15), full bearing width; Ø4 H7 hole now cut in the crank (item 12)"),
    "Rod": dict(material="CFRP strip 6 × 2.0 (2.0 mm QI plate), 115.08 c-c, bonded eye bosses 4 / 3 mm",
                process="CNC-route from 2.0 mm QI CFRP plate; ream the eyes Ø9 H7 (684ZZ) and Ø8 H7 (MR84ZZ); bond the bearings with Loctite 638 in jig F7",
                v21_3_change="2.0 mm QI CFRP plate (was 1.5): buckling factor 3.06 / 2.64 at 48.7 / 56.4 N (design / bound, 26 Nov load set) against 2.0"),
    "EccentricPin": dict(
        material="Turned hardened pin Ø4: collar 7 x 1.5, M3 tail (custom)",
        process="Custom turned; clamped in the insert slot: collar on the boss, M3 tail into a captive DIN 562 nut, about 0.6 N·m (preload about 1.2 kN)",
        v21_3_change="Item 3: clamped pin (collar on the boss, M3 tail into a DIN 562 square nut); replaces the plain dowel; custom turned part, to quote"),
    "EccStop_SetScrew_M3x10": dict(part_id="EccStop_SetScrew_M3x12", cad_v21_1_solid_name="EccStop_SetScrew_M3x12",
                                    material="ISO 4029 M3 x 12 A2 cup point",
                                    v21_3_change="Item 9: M3 x 12 (was x 10): stop reaches the slot end e 10.0"),
    "ShaftPulley_2MGT_88T": dict(v21_3_change="Mass cut: hub wall 3 -> 2 mm (hub OD 24)"),
    "TurntableSpigot": dict(v21_3_change="Mass cut: bore 5 -> 7"),
    "StrutCollar": dict(v21_3_change="Item 4: three 8 mm lip tabs over the upper 61804 outer ring; item 16: Ø2.46 x 6 strut spigots"),
    "BearingCartridge": dict(v21_3_change="Item 2: lower pad lug removed (now CartridgeLowerLug); item 4: 1 mm internal lip under the upper 61804"),
    "Strut": dict(v21_3_change="Item 16: tube ends stop outside the lug and foot; bonded onto 6 mm Al spigots"),
    "StrutFoot": dict(v21_3_change="Item 6: M3 tapped 5 deep in the top (vehicle interface); item 16: strut spigot"),
    "LowerSidePlate": dict(v21_3_change="Item 1: 20 mm gearmotor tab with a 15.2 x 13.2 window; item 6: holes (standoffs, spigot, M2 inserts)"),
    "UpperSidePlate": dict(v21_3_change="Item 6: holes (standoffs, cartridge M2.5)"),
    "MotorPad": dict(v21_3_change="Item 6: 4 x M3 motor holes"),
    "MotorPadRoot": dict(v21_3_change="Item 6: M2.5 clamp-bolt hole at 30 deg"),
    "ServoPinion_m0.8_15T_7075": dict(v21_3_change="Item 1: hub to 1.5 mm above the gearbox face, Ø3 D bore, M2 set screw"),
    "VectorServo_Pololu5200": dict(v21_3_change="Item 1: gearbox through the lower-plate window, face flush with the plate top"),
    "Crank": dict(material="Al 7075-T6, 12 × 4.5 link, 25 mm c-c, bonded and cross-pinned to the spar", v21_3_change="Item 12: Ø4 H7 pin hole cut; item 17: Ø1.5 H7 cross-pin hole, drilled through crank and spar after the bond cures; item 19: 12 mm wide (1.95 mm wall at the cross-pin)"),
    "Spar": dict(v21_3_change="Item 17: Ø1.5 H7 cross-pin hole; item 17b: runs 3 mm below the crank face (5.25 mm from the pin axis to the spar end)"),
    "TurntableInsert_6061": dict(v21_3_change="Item 18: internal radius R0.5 at the boss base and the web-to-disc junctions (drawing 06)"),
}

# notes_status carries each part's design history from earlier revisions. These rows read as current values,
# so they are restated for v21.3 (30 Nov 2026; sources: docs/project/05_structures.md and 06_drive_and_control.md,
# cad/v21_3/CHANGES.md items 4 and 11 and the mass-cut table, docs/research/FEA_template_tables.md rev 6).
NOTES = {
    "Spar": "With the root plug: static FOS 2.28 against 150 MPa (mid-span governs), fatigue 5.05 (FE at 2490 rpm); crank joint bonded and cross-pinned (drawing sheet 05)",
    "PivotBushing": "iglidur X, greased: lower-bushing peak p·v 1.98 MPa·m/s at 2505 rpm against about 2.6 greased (margin 1.31); the dry rating 1.32 is not enough, so the grease is required; wear test",
    "Crank": "v21.3: 7075-T6 link 12 × 4.5; fatigue factor 1.85 / 1.80 at the crank-pin bore (FE, design / bound case); bonded and cross-pinned to the spar",
    "TurntableSpigot": "v21.3 mass cut: bore Ø7, wall 1.5 mm; bending about 11 MPa at the 120 N pin load",
    "EccentricPin": "v21.3 clamped pin: fatigue factor 3.25 / 2.88 above the collar, 5.86 / 5.54 in the shank (FE, design / bound case)",
    "ESC_Tekko32_F4_45A": "Removed in v21: a 55 A continuous ESC was required (24.1 A was 54 % of the Tekko's 45 A); replaced by the BLITZ E55",
    "ESC_iFlight_BLITZ_E55": "At 2495 rpm: 31.0 A in hover = 56 % of the 55 A continuous rating; 44.2 A at the 600 W high-power edge = 80 % (docs/project/06_drive_and_control.md)",
    "SparRootPlug": "New in CAD v21.1 rev 6: spar root plug ×4, +2.43 g; the FE root peak drops from 74.1 to 44.7 MPa and the spar FOS rises from 2.02 to 2.28 (mid-span then governs)",
}

NEW = [
    ("BearingSpacer", "BearingSpacer", "1", "6061-T6 stepped tube: bore 20.1, body OD 21.2, 2 mm abutments OD 22, L 63", "AL", "CNC turned; length matched to the bearing spacing within 0.02", "Y", "make", "Local CNC", "v21.2 (was missing from the v21.1 BOM)"),
    ("Panel_film_adhesive", "purchased:Panel_film_adhesive", "1", "Epoxy film adhesive 100 g/m2 for the sandwich panels (e.g. Gurit SA 75-90)", "-", "Buy", "N", "buy", "Import (supplier to confirm)", "v21.2 (was missing from the v21.1 BOM)"),
    ("GearmotorCradle", "GearmotorCradle", "1", "PA-CF (Bambu PAHT-CF)", "PACF", "FDM print; sleeve bonded in the plate window; 2 x M2 slots", "N", "make", "In-house printer", "Item 1"),
    ("CartridgeLowerLug", "CartridgeLowerLug", "1", "6061-T6 ring bore 35.1, wall 1.5, lug to r 26.5, 2.5 thick", "AL", "CNC turned + milled; bonded (Loctite 638) + 1 x M2.5 clamp bolt", "N", "make", "Local CNC / Karkhana.io", "Item 2"),
    ("AxialRing_Lower", "AxialRing_Lower", "1", "6061-T6 ring 20.1 / 21.6 x 2", "AL", "CNC turned", "Y", "make", "Local CNC", "Item 4"),
    ("AxialRing_Upper", "AxialRing_Upper", "1", "6061-T6 ring 20.1 / 21.6 x 3", "AL", "CNC turned", "Y", "make", "Local CNC", "Item 4"),
    ("EccPinNut_DIN562_M3", "EccPinNut_DIN562_M3", "1", "DIN 562 M3 thin square nut, steel", "STEEL", "Buy", "N", "buy", "Moglix / local fastener store", "Item 3"),
    ("SparStop", "SparStop_Lo_1..4, SparStop_Up_1..4", "8", "6061-T6 ring 8.04 / 10 x 1.2", "AL", "CNC turned; bonded on the spar (set mid-play in the jig)", "Y", "make", "Local CNC", "Item 5"),
    ("PinRetainer", "PinRetainer_Lo_1..4, PinRetainer_Up_1..4", "8", "6061-T6 collar 4.04 / 5.6 x 1", "AL", "CNC turned; bonded (Loctite 638)", "Y", "make", "Local CNC", "Item 10"),
    ("StandoffPlug", "StandoffPlug_90 / _210 / _330", "3", "6061-T6 plug Ø4.96 x 5, M3 tapped through", "AL", "CNC turned; bonded flush in the standoff bottom", "N", "make", "Local CNC", "Item 6 (vehicle interface)"),
    ("CrossPin", "CrossPin_1..4", "4", "Hardened steel dowel ISO 8734 Ø1.5 x 12 m6", "STEEL", "Buy; pressed through crank ring and spar after the bond cures", "Y", "buy", "Moglix / local fastener store", "Item 17 (crank-spar cross-pin, second load path behind the bond)"),
    ("Fasteners_v21_3", "-", "1", "4 x M2.5 x 20 + nuts (cartridge), 4 x M3 x 25 (motor), 2 x M2 potted inserts + 2 x M2 x 6 (cradle), 1 x M2 set screw (pinion)", "-", "Buy", "N", "buy", "Moglix / local", "Items 1, 2, 6: not in the CAD mass; covered by the inserts/fasteners lines of the estimated build items"),
]

out = []
for r in rows:
    r = dict(r)
    if r["item"] == "":
        continue  # old total row rebuilt below
    pid = r["part_id"]
    r["mass_v21_3_cad_g"] = ""
    name = r.get("cad_v21_1_solid_name", "")
    if name.startswith("purchased:"):
        key = name
        r["mass_v21_3_cad_g"] = f"{mass[key]:.2f}" if key in mass else ""
    elif name and not name.startswith("(removed") and name not in ("-",):
        base = name.split("\n")[0].strip()
        if base in mass:
            r["mass_v21_3_cad_g"] = f"{mass[base]:.2f}"
        else:
            stem = base.rsplit("_", 1)[0]
            s = sum(v for k, v in mass.items() if k.startswith(stem + "_") and k.split("_")[-1].isdigit())
            r["mass_v21_3_cad_g"] = f"{s:.2f}" if s else ""
    r["v21_3_change"] = ""
    if pid in CHANGES:
        r.update(CHANGES[pid])
    if pid in NOTES:
        r["notes_status"] = NOTES[pid]
    # per-angle solids (Standoff_90 ...) and the renamed set screw
    pre = {"Standoff": "Standoff_", "Strut": "Strut_", "StrutFoot": "StrutFoot_"}.get(pid)
    if pre:
        r["mass_v21_3_cad_g"] = f"{sum(v for k, v in mass.items() if k.startswith(pre) and k[len(pre):].isdigit()):.2f}"
    if r["part_id"] in mass and not r["mass_v21_3_cad_g"]:
        r["mass_v21_3_cad_g"] = f"{mass[r['part_id']]:.2f}"
    out.append(r)

n = max(int(r["item"]) for r in out if r["item"].isdigit())
for pid, cname, qty, matl, cmat, proc, rot, mb, sup, why in NEW:
    n += 1
    r = {c: "" for c in cols}
    r.update(item=str(n), category="part" if pid != "Fasteners_v21_3" else "purchased", part_id=pid,
             cad_v21_1_solid_name=cname, qty=qty, material=matl, cad_material=cmat, process=proc, rotating=rot,
             make_buy=mb, supplier_india=sup, cost_basis_or_source="to quote", notes_status="new in v21.3",
             v21_3_change=why)
    if pid in mass:
        r["mass_v21_3_cad_g"] = f"{mass[pid]:.2f}"
    elif cname in mass:
        r["mass_v21_3_cad_g"] = f"{mass[cname]:.2f}"
    elif pid in ("SparStop", "PinRetainer"):
        r["mass_v21_3_cad_g"] = f"{mass[pid + '_Lo'] + mass[pid + '_Up']:.2f}"
    elif pid == "CrossPin":
        r["mass_v21_3_cad_g"] = f"{mass.get('CrossPin', 0.0):.2f}"
    elif pid == "StandoffPlug":
        r["mass_v21_3_cad_g"] = f"{sum(v for k, v in mass.items() if k.startswith('StandoffPlug_')):.2f}"
    out.append(r)


def num(x):
    try:
        return float(str(x).replace(",", ""))
    except ValueError:
        return None


COMPONENT = ("part", "purchased")  # the cost total is the component cost only
tot_p = sum(num(r["total_inr_proto"]) or 0.0 for r in out if r["category"] in COMPONENT)
tot_b = sum(num(r["total_inr_batch5_per_module"]) or 0.0 for r in out if r["category"] in COMPONENT)
unq = [r["part_id"] for r in out if r["cost_basis_or_source"] == "to quote"]
total = {c: "" for c in cols}
total.update(category="TOTAL", part_id="module", cad_v21_1_solid_name="CAD v21.3 + purchased",
             mass_v21_3_cad_g=MODULE,
             total_inr_proto=f"{tot_p:.0f}", total_inr_batch5_per_module=f"{tot_b:.0f}",
             cost_basis_or_source="Component cost only: the part and purchased lines. Import duty and courier, "
                                  "consumables, tooling, build equipment and labour are not included.",
             notes_status=f"Costs exclude {len(unq)} component lines still to quote: {', '.join(unq)}. "
                          f"Mass: CAD MODULE_TOTAL from cyclorotor_v21_3_mass_breakdown.csv (expected build 540.9 g, "
                          f"cad/v21_3/design_point_v21_3.json). Cost sources: 'Listed' = catalogue price with its URL; "
                          f"[HYP] = estimate, no quote yet; [QUOTE] = needs a supplier quote. notes_status holds each "
                          f"part's design history by revision; v21_3_change holds the v21.3 change.")
out.append(total)

with open(OUT, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(out)
print(OUT, len(out), "rows; proto total", round(tot_p), "batch5", round(tot_b), "; to quote:", unq)
