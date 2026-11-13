"""Mass, CG and inertia of the v21.1 quad-cyclocopter from the AutoCAD export.

Source: cad/cyclocopter_v21_1_export/ written by (ccx:export-all) in
tools/showcase/v21_1/ccx_checks.lsp:
  massprops.csv  per solid: density, volume, centroid and AutoCAD's unit-density moments
                 (Ixx = int(y^2+z^2) dV) and products (Pxy = -int(xy) dV, AutoCAD sign) in mm^5,
                 module solids in the MODULE frame, airframe solids in the BODY frame
  refs.csv       block references (home matrices) and the four module placements MODULE_M
  constants.csv  layout and design-point constants

AutoCAD's ProductOfInertia is -int(ab) dV: checked on MotorPad, whose centroid term
V*cx*cy = +6.71e7 mm^5 while AutoCAD reports Pxy = -6.80e7 (tests/test_flight.py).

Not modelled as solids and placed as point masses [HYP]:
  * module purchased items (ESC, wiring, fasteners, belt, hall sensor; 28.5 g) at the
    centroid of the module's fixed parts;
  * airframe adders (wiring/connectors 40 g, joints/fasteners 60 g) at the airframe CG.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXPORT = ROOT / "cad" / "cyclocopter_v21_1_export"
MM = 1e-3
ADDERS_G = {"Wiring_connectors_not_modelled": 40.0, "Frame_joints_fasteners": 60.0}  # CCX_ADDERS [HYP]
MODULE_KEYS = ("FL", "FR", "AL", "AR")


def read_constants(path: Path = EXPORT / "constants.csv") -> dict[str, float]:
    with open(path, newline="") as f:
        return {r["name"]: float(r["value"]) for r in csv.DictReader(f)}


def _m34(r: dict) -> np.ndarray:
    m = np.eye(4)
    for i in range(3):
        for j in range(4):
            m[i, j] = float(r[f"m{i}{j}"])
    return m


def read_refs(path: Path = EXPORT / "refs.csv") -> tuple[list[dict], dict[str, dict]]:
    """-> (references, modules). modules[key] = {M (4x4, module -> body, mm), R, t (m), det, spin}.

    spin is the PHYSICAL unit angular-velocity vector of the rotor in the body frame:
    the rotor turns clockwise about +z_mod (C211_SENSE -1), i.e. omega along -z_mod, and an
    angular velocity is a pseudovector, so a mirrored module (det R = -1) flips it:
    spin = det(R) * R @ (0, 0, -1). (The LISP ccx:spin-axis omits det(R); refs.csv carries
    that value in the dv columns and is not used here.)
    """
    refs, mods = [], {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            m = _m34(r)
            if r["part"] == "MODULE_M":
                R = m[:3, :3]
                det = float(np.round(np.linalg.det(R)))
                mods[r["key"]] = dict(M=m, R=R, t=m[:3, 3] * MM, det=det,
                                      spin=det * R @ np.array([0.0, 0.0, -1.0]))
            else:
                dv = [r["dvx"], r["dvy"], r["dvz"]]
                refs.append(dict(key=r["key"], part=r["part"], block=r["block"], layer=r["layer"], M=m,
                                 dv=None if dv[0] == "" else np.array([float(v) for v in dv])))
    return refs, mods


@dataclass
class Body:
    """Rigid body lump: mass (kg), first moment h = m c (kg m), second moment S = int r r^T dm (kg m^2)."""
    m: float = 0.0
    h: np.ndarray = field(default_factory=lambda: np.zeros(3))
    S: np.ndarray = field(default_factory=lambda: np.zeros((3, 3)))

    def __iadd__(self, o: "Body") -> "Body":
        self.m += o.m
        self.h = self.h + o.h
        self.S = self.S + o.S
        return self

    @property
    def cg(self) -> np.ndarray:
        return self.h / self.m

    def inertia_about(self, p: np.ndarray) -> np.ndarray:
        """Inertia tensor (kg m^2) about point p."""
        Sp = self.S - np.outer(self.h, p) - np.outer(p, self.h) + self.m * np.outer(p, p)
        return np.trace(Sp) * np.eye(3) - Sp

    def transformed(self, R: np.ndarray, t: np.ndarray) -> "Body":
        """The same lump after r -> R r + t (R orthogonal, reflections allowed)."""
        Rh = R @ self.h
        return Body(self.m, Rh + self.m * t,
                    R @ self.S @ R.T + np.outer(Rh, t) + np.outer(t, Rh) + self.m * np.outer(t, t))

    @staticmethod
    def point(m: float, p: np.ndarray) -> "Body":
        p = np.asarray(p, float)
        return Body(m, m * p, m * np.outer(p, p))


def solid_body(row: dict) -> Body:
    """Body lump of one massprops.csv row (SI units)."""
    rho = float(row["density_kg_m3"])
    V = float(row["volume_mm3"])
    c = np.array([float(row[k]) for k in ("cx", "cy", "cz")])
    Ixx, Iyy, Izz = (float(row[k]) for k in ("Ixx", "Iyy", "Izz"))
    Pxy, Pyz, Pzx = (float(row[k]) for k in ("Pxy", "Pyz", "Pzx"))
    # unit-density second moments int(a b) dV in mm^5 (AutoCAD products carry a minus sign)
    Sxx, Syy, Szz = (Iyy + Izz - Ixx) / 2.0, (Ixx + Izz - Iyy) / 2.0, (Ixx + Iyy - Izz) / 2.0
    S = np.array([[Sxx, -Pxy, -Pzx], [-Pxy, Syy, -Pyz], [-Pzx, -Pyz, Szz]])
    m = rho * V * 1e-9
    return Body(m, m * c * MM, rho * S * 1e-15)


def read_massprops(path: Path = EXPORT / "massprops.csv") -> list[dict]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


@dataclass
class MassModel:
    total: Body
    cg: np.ndarray                 # m, body frame (origin = CAD body origin, rotor-axis height)
    J: np.ndarray                  # kg m^2 about the CG, body axes
    module_mass: float             # kg (geometric + purchased)
    rotor_J: float                 # kg m^2, rotating parts about the rotor axis (one module)
    rotor_mass: float              # kg, rotating parts (one module)
    rotor_cg_offset: float         # m, distance of the rotating-group CG from the axis
    airframe_mass: float           # kg, airframe + battery + electronics (no adders)
    adders_mass: float             # kg
    modules: dict                  # key -> {R, t, det, spin}
    parts: dict                    # name -> mass (kg), for reporting


def build(export: Path = EXPORT) -> MassModel:
    rows = read_massprops(export / "massprops.csv")
    _, mods = read_refs(export / "refs.csv")
    mod_fixed, mod_rot, mod_all = Body(), Body(), Body()
    rotJ = 0.0
    purchased = 0.0
    for r in rows:
        if r["group"] == "MODULE":
            b = solid_body(r)
            mod_all += b
            if r["moving"] == "1":
                mod_rot += b
                rotJ += float(r["density_kg_m3"]) * float(r["Izz"]) * 1e-15   # about z_mod through the origin
            else:
                mod_fixed += b
        elif r["group"] == "MODULE_PURCHASED":
            purchased += float(r["mass_g"]) * 1e-3
    mod_all += Body.point(purchased, mod_fixed.cg)          # purchased lumps at the fixed-part centroid [HYP]
    total = Body()
    for k in MODULE_KEYS:
        total += mod_all.transformed(mods[k]["R"], mods[k]["t"])
    af = Body()
    parts: dict[str, float] = {}
    for r in rows:
        if r["group"] == "AIRFRAME":
            b = solid_body(r)
            af += b
            tag = r["part"].split("_")[0] if r["key"] == "AF" else r["part"]
            parts[tag] = parts.get(tag, 0.0) + b.m
    total += af
    adders = sum(ADDERS_G.values()) * 1e-3
    total += Body.point(adders, af.cg)                      # adders at the airframe CG [HYP]
    cg = total.cg
    rc = mod_rot.cg
    return MassModel(total=total, cg=cg, J=total.inertia_about(cg), module_mass=mod_all.m,
                     rotor_J=rotJ, rotor_mass=mod_rot.m, rotor_cg_offset=float(np.hypot(rc[0], rc[1])),
                     airframe_mass=af.m, adders_mass=adders, modules=mods, parts=parts)


if __name__ == "__main__":
    mm = build()
    np.set_printoptions(precision=5, suppress=True)
    print("AUW kg", round(mm.total.m, 4), "module kg", round(mm.module_mass, 4), "airframe kg", round(mm.airframe_mass, 4))
    print("CG m", mm.cg)
    print("J kg m^2\n", mm.J)
    print("rotor J kg m^2", mm.rotor_J, "rotating kg", mm.rotor_mass, "rotor CG offset m", mm.rotor_cg_offset)
    for k, v in mm.modules.items():
        print(k, "t", v["t"], "det", v["det"], "spin", v["spin"])
