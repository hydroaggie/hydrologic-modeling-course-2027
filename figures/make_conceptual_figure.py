"""Conceptual figure of the 1D column infiltration problem (column.xml).

Run from this folder:  python make_conceptual_figure.py
Writes column_conceptual.png next to this script.
Values are copied from ../06-integrated-hydro-1D/column.xml; update both if
the input changes.
"""
import os

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

# ---- values from column.xml -------------------------------------------------
H = 10.0                 # column height [m]
NZ = 100                 # number of cells in z
DZ = H / NZ              # cell height [m]
Z_WT = 9.0               # initial water table elevation [m] (p = 101325 Pa)
P_ATM = 101325.0         # [Pa]
RHO_G = 9806.2306853     # rho*g [Pa/m]
K = 2.5e-12              # permeability [m^2]
MU = 1.0e-3              # viscosity [Pa s] (approx., for K_sat)
KSAT = K * RHO_G / MU    # [m/s]
PHI = 0.25               # base porosity [-]
ALPHA = 5.45e-4          # van Genuchten alpha [Pa^-1]
M_VG = 0.19              # van Genuchten m [-]
N_VG = 1.0 / (1.0 - M_VG)
SR = 0.1                 # residual saturation [-]
RAIN = 3.0e-6            # rain rate [m/s], 0 - 0.5 d
T_RAIN = 0.5             # [d]
T_END = 2.0              # [d]
Q_BASE_MOL = 0.04        # outward water flux at bottom [mol/s]
Q_BASE = Q_BASE_MOL / 55389.0 / 1.0   # [m/s] on a 1 m^2 face
MANNING = 0.15           # [s m^-1/3]

C_SAT = "#3b7dd8"
C_UNSAT = "#e9d8b4"
C_WATER = "#1f4e9c"
C_BC = "#b23a2a"
C_GRID = "#555555"

plt.rcParams.update({"font.size": 10, "font.family": "sans-serif"})
fig = plt.figure(figsize=(9.5, 7.6))
gs = fig.add_gridspec(2, 2, width_ratios=[1.6, 1.0],
                      height_ratios=[1, 1], wspace=0.35, hspace=0.45)

# ---- (a) column schematic ---------------------------------------------------
ax = fig.add_subplot(gs[:, 0])
x0, w = 0.0, 1.6
ax.add_patch(Rectangle((x0, 0), w, Z_WT, fc=C_SAT, ec="none", alpha=0.55))
ax.add_patch(Rectangle((x0, Z_WT), w, H - Z_WT, fc=C_UNSAT, ec="none"))
for k in range(NZ + 1):
    z = k * DZ
    lw = 0.9 if k % 10 == 0 else 0.25
    ax.plot([x0, x0 + w], [z, z], color=C_GRID, lw=lw)
ax.plot([x0, x0], [0, H], color="k", lw=2.2)
ax.plot([x0 + w, x0 + w], [0, H], color="k", lw=2.2)

# surface domain (2D mesh lifted from top face), drawn as a thin layer
ax.add_patch(Rectangle((x0, H), w, 0.18, fc="#9fc5ef", ec=C_WATER, lw=1.2,
                       hatch="///"))
ax.annotate("surface domain (overland flow,\n"
            f"1 cell, Manning n = {MANNING})", xy=(x0 + w, H + 0.09),
            xytext=(x0 + w + 0.2, H + 0.75), va="center", fontsize=8.5,
            color=C_WATER, arrowprops=dict(arrowstyle="-", color=C_WATER,
                                           lw=0.8))

# water table
ax.plot([x0 - 0.15, x0 + w + 0.15], [Z_WT, Z_WT], color=C_WATER, lw=1.8,
        ls="--")
ax.text(x0 - 0.18, Z_WT, "initial water\ntable, z = 9 m", ha="right",
        va="center", fontsize=8.5, color=C_WATER)
ax.plot(x0 + w * 0.85, Z_WT + 0.12, marker="v", color=C_WATER, ms=8)

ax.text(x0 + w / 2, (Z_WT + H) / 2 + 0.05, "unsaturated", ha="center",
        va="center", fontsize=8.5,
        bbox=dict(fc=C_UNSAT, ec="none", pad=0.5))
ax.text(x0 + w / 2, Z_WT / 2, "saturated\n(subsurface,\nRichards eq.)",
        ha="center", va="center", fontsize=9.5, color="k",
        bbox=dict(fc="white", ec="none", alpha=0.85, pad=2))

# rain
for xr in np.linspace(0.2, 1.4, 5):
    ax.add_patch(FancyArrowPatch((xr, H + 1.15), (xr, H + 0.25),
                                 arrowstyle="-|>", mutation_scale=12,
                                 color=C_WATER, lw=1.4))
ax.text(x0 + w / 2, H + 1.35, f"rain P = {RAIN:.0e} m/s".replace("e-0", "e-")
        + f"\n(0 - {T_RAIN} d, then 0)", ha="center", va="bottom",
        fontsize=9, color=C_WATER, fontweight="bold")

# bottom flux BC
ax.add_patch(FancyArrowPatch((x0 + w / 2, -0.1), (x0 + w / 2, -1.0),
                             arrowstyle="-|>", mutation_scale=14,
                             color=C_BC, lw=2))
ax.text(x0 + w / 2 + 0.1, -0.75, "baseflow sink (Neumann)\n"
        f"q = {Q_BASE_MOL} mol/s = {Q_BASE:.1e} m/s", va="center",
        fontsize=8.5, color=C_BC)

# side BCs
for xs, ha, dx in [(x0, "right", -0.06), (x0 + w, "left", 0.06)]:
    ax.text(xs + dx, 4.5, "no flux", rotation=90, ha=ha, va="center",
            fontsize=8.5, color=C_BC)

# grid annotation with dimension lines
ax.annotate("", xy=(x0 + w + 0.45, 0), xytext=(x0 + w + 0.45, H),
            arrowprops=dict(arrowstyle="<->", color="k", lw=0.9))
ax.text(x0 + w + 0.55, 5.0, f"H = {H:.0f} m\n{NZ} cells\n"
        f"$\\Delta z$ = {DZ:.1f} m\n\n(thick lines\nevery 10 cells)",
        va="center", fontsize=9)
ax.annotate("", xy=(x0, -1.35), xytext=(x0 + w, -1.35),
            arrowprops=dict(arrowstyle="<->", color="k", lw=0.9))
ax.text(x0 + w / 2, -1.55, "1 m  (1 x 1 m footprint)", ha="center", va="top",
        fontsize=8.5)
ax.text(x0 - 0.18, 0, "z = 0", ha="right", va="center", fontsize=8.5)
ax.text(x0 - 0.18, H, "z = 10 m", ha="right", va="center", fontsize=8.5)

ax.set_xlim(-1.3, 3.4)
ax.set_ylim(-2.0, H + 2.1)
ax.set_aspect("auto")
ax.axis("off")
ax.set_title("(a) Domain, mesh and boundary conditions", loc="left",
             fontsize=11, fontweight="bold")

# ---- (b) initial pressure profile -------------------------------------------
axp = fig.add_subplot(gs[0, 1])
z = np.linspace(0, H, 201)
p = P_ATM - RHO_G * (z - Z_WT)
axp.plot((p - P_ATM) / 1e3, z, color=C_WATER, lw=2)
axp.axvline(0, color="k", lw=0.8)
axp.axhline(Z_WT, color=C_WATER, ls="--", lw=1)
axp.fill_betweenx(z, 0, (p - P_ATM) / 1e3, where=list(z <= Z_WT), color=C_SAT,
                  alpha=0.3)
axp.set_xlabel(r"$p - p_{atm}$ [kPa]")
axp.set_ylabel("z [m]")
axp.set_ylim(0, H)
axp.text(0.97, 0.95, "hydrostatic:\n" r"$p = p_{atm} - \rho g\,(z - 9)$",
         transform=axp.transAxes, ha="right", va="top", fontsize=8.5,
         bbox=dict(fc="white", ec="none", pad=1))
axp.set_title("(b) Initial condition", loc="left", fontsize=11,
              fontweight="bold")

# ---- (c) forcing time series ------------------------------------------------
axf = fig.add_subplot(gs[1, 1])
t = [0, T_RAIN, T_RAIN, T_END]
axf.plot(t, [RAIN * 1e6, RAIN * 1e6, 0, 0], color=C_WATER, lw=2,
         label="rain (top)")
axf.fill_between(t, [RAIN * 1e6, RAIN * 1e6, 0, 0], color=C_WATER, alpha=0.2)
axf.plot([0, T_END], [Q_BASE * 1e6] * 2, color=C_BC, lw=2,
         label="baseflow sink (bottom)")
axf.set_xlim(0, T_END)
axf.set_ylim(0, RAIN * 1e6 * 1.3)
axf.set_xlabel("time [d]")
axf.set_ylabel(r"flux [$10^{-6}$ m/s]")
axf.legend(fontsize=8.5, loc="upper right", frameon=False)
axf.set_title("(c) Forcing", loc="left", fontsize=11, fontweight="bold")

here = os.path.dirname(os.path.abspath(__file__))
fig.savefig(os.path.join(here, "column_conceptual.png"), dpi=200,
            bbox_inches="tight")
print("saved column_conceptual.png")
