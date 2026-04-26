import numpy as np
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
LUT_DIR = SCRIPT_DIR.parent / "MOS_Lookup_Code"
if str(LUT_DIR) not in sys.path:
    sys.path.insert(0, str(LUT_DIR))

from look_up import importdata


# Shared top-level project specs. Other scripts can import these without
# triggering LUT loads or print side effects.
PROJECT_SPECS = {
    "A_CL": 2,
    "C_F": 3e-12,
    "C_S": 6e-12,
    "VDD": 1.1,  # For now use lower VDDL
    "R_L": 150e3,
    "C_L": 60e-12,
    "PM_target": 45,
    "P_max": 2.75e-3,
    "total_error": 0.002,
    "fps": 60,
    "rows": 272,
    "cols": 340,
}


def compute_project_specs(specs: dict | None = None) -> dict:
    """Return the project specs plus the derived closed-loop requirements."""
    out = dict(PROJECT_SPECS if specs is None else specs)
    out["beta"] = out["C_F"] / (out["C_F"] + out["C_S"])
    out["static_error"] = out["total_error"] / 2
    out["dynamic_error"] = out["total_error"] / 2
    out["settling_time"] = 1 / (out["fps"] * out["rows"] * out["cols"])
    out["A_DC_min"] = 1 / out["beta"] * (1 / out["static_error"] - 1)
    out["f_3dB_min"] = -np.log(out["dynamic_error"]) / out["settling_time"]
    out["omega_u"] = 2 * np.pi * out["f_3dB_min"]
    return out


# Backward-compatible module-level names.
A_CL = PROJECT_SPECS["A_CL"]
C_F = PROJECT_SPECS["C_F"]
C_S = PROJECT_SPECS["C_S"]
VDD = PROJECT_SPECS["VDD"]
R_L = PROJECT_SPECS["R_L"]
C_L = PROJECT_SPECS["C_L"]
PM_target = PROJECT_SPECS["PM_target"]
P_max = PROJECT_SPECS["P_max"]

_DERIVED = compute_project_specs()
beta = _DERIVED["beta"]
total_error = PROJECT_SPECS["total_error"]
static_error = _DERIVED["static_error"]
dynamic_error = _DERIVED["dynamic_error"]
A_DC_min = _DERIVED["A_DC_min"]
settling_time = _DERIVED["settling_time"]
f_3dB_min = _DERIVED["f_3dB_min"]
omega_u = _DERIVED["omega_u"]


def main() -> None:
    nch = importdata(str(LUT_DIR / "nch_1v.mat"))
    pch = importdata(str(LUT_DIR / "pch_1v.mat"))
    specs = compute_project_specs()

    print("LUT Ranges:")
    print(f"  NMOS VDS: {nch['VDS'][0]:.2f}V to {nch['VDS'][-1]:.2f}V")
    print(f"  PMOS VDS: {pch['VDS'][0]:.2f}V to {pch['VDS'][-1]:.2f}V")
    print(f"  NMOS L: {nch['L'][0]:.2f}µm to {nch['L'][-1]:.2f}µm")
    print(f"  PMOS L: {pch['L'][0]:.2f}µm to {pch['L'][-1]:.2f}µm")

    print("\nSpecs:")
    print(f"  Required DC gain: {specs['A_DC_min']:.0f} V/V ({20*np.log10(specs['A_DC_min']):.1f} dB)")
    print(f"  Required f_3dB: {specs['f_3dB_min']/1e6:.2f} MHz")
    print(f"  Feedback factor β: {specs['beta']:.3f}")


if __name__ == "__main__":
    main()
