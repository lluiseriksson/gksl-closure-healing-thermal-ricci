#!/usr/bin/env python3
"""
Generate the 2 publication-quality vector figures for Cycle 16 (ARR-2026-3NYEJP0PESPZA7NN).
Runs on OVH Limburgo (Matplotlib Agg, pdf.fonttype=42 -> 0 Type-3 fonts).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "font.family": "serif",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "legend.fontsize": 8.0,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "axes.linewidth": 0.8,
})

# ============================================================================
# FIGURE 1: Qubit GAD + g*sigma_z (Thm 4.1) & Spin-j Thermal Ladder (Thm 5.1)
# ============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.1), dpi=200)

# Panel (a): Qubit GAD + g*sigma_z exact formula
def kappa_gad(p, g):
    if g <= 0:
        return 0.5
    vals = []
    for r in (p, 1.0 - p):
        a11 = (3.0 - 2.0 * r) / 2.0
        a22 = 2.0 * g + r + r * (1.0 - r) / (4.0 * g)
        a12 = 0.5 * (1.0 - r) * np.sqrt(r / g) if r > 0 else 0.0
        tr = a11 + a22
        det = a11 * a22 - a12 * a12
        vals.append(0.5 * (tr - np.sqrt(max(0.0, tr * tr - 4.0 * det))))
    return min(vals)

gs = np.linspace(0.005, 1.5, 400)
colors_a = ["#1f4e79", "#2e8b57", "#d95f02", "#7b2cbf"]
p_list = [(0.5, r"$p = 1/2$ (infinite $T$)"),
          (0.3, r"$p = 3/10$"),
          (0.1, r"$p = 1/10$"),
          (0.0, r"$p = 0$ ($T=0$: $\min(\frac{1}{2}, 2g)$ for $g>0$)")]
for (pv, lbl), col in zip(p_list, colors_a):
    ys = [kappa_gad(pv, gv) for gv in gs]
    ls = "--" if pv == 0.0 else "-"
    ax1.plot(gs, ys, label=lbl, color=col, lw=1.9, ls=ls)
    # Mark exact rational isospectral crossing at g = 1/4: 1/2 + p(1-p)
    ax1.scatter([0.25], [0.5 + pv * (1.0 - pv)], color=col, s=28, zorder=5, edgecolor="white", linewidth=0.5)

ax1.axvline(0.25, color="#555555", ls=":", lw=1.2)
ax1.scatter([0.0], [0.5], color="#7b2cbf", s=34, zorder=6, edgecolor="white", linewidth=0.6)
ax1.annotate(
    "Isospectral crossing $g = 1/4$\n$\\kappa = \\frac{1}{2} + p(1-p) \\in \\mathbb{Q}$",
    xy=(0.25, 0.75), xytext=(0.54, 0.31),
    fontsize=7.9,
    arrowprops=dict(arrowstyle="->", color="#444444", lw=0.9),
    bbox=dict(boxstyle="round,pad=0.25", fc="#f8f9fa", ec="#cccccc", lw=0.7),
)
ax1.set_title(r"(a) Qubit GAD $+ g\sigma_z + \frac{\omega}{2}\sigma_z$ (Theorem 4.1)")
ax1.set_xlabel(r"Dephasing weight $g$ (invariant under Bohr drift $\omega$)")
ax1.set_ylabel(r"Exact $\kappa_{\mathrm{BE}}^{\mathrm{cb}}(p, g, \omega)$")
ax1.set_xlim(-0.02, 1.5)
ax1.set_ylim(0.0, 1.06)
ax1.grid(alpha=0.25, lw=0.6)
ax1.legend(loc="lower right", frameon=True, framealpha=0.94, fontsize=7.6)

# Panel (b): Spin-j Thermal Ladder + g*Jz (Thm 5.1)
gs2 = np.linspace(0.22, 2.5, 400)
# Infinite-T Berger curves at p = 1/2:
# Boson (integer j >= 1): min(1/2 - 1/(4g), 1/(4g))
k_boson_infT = np.minimum(0.5 - 1.0 / (4.0 * gs2), 1.0 / (4.0 * gs2))
ax2.plot(gs2, k_boson_infT, color="#333333", lw=1.8, ls="--", label=r"$p=1/2$ integer $j\geq 1$ (Berger $\min(\frac{1}{2}-\frac{1}{4g}, \frac{1}{4g})$)")

# Finite-T thermal branch at p = 0.3 (|1 - 2p| = 0.4): 1/2 - 1/(4g) - (j+1/2)*0.4
spin_specs = [
    (1.0, r"$j = 1,\; p = 3/10$: $\frac{1}{2}-\frac{1}{4g}-\frac{3}{5}$", "#1f4e79"),
    (1.5, r"$j = 3/2,\; p = 3/10$: $\frac{1}{2}-\frac{1}{4g}-\frac{4}{5}$", "#d95f02"),
    (2.0, r"$j = 2,\; p = 3/10$: $\frac{1}{2}-\frac{1}{4g}-1$", "#b2182b"),
]
for jv, lbl, col in spin_specs:
    ys = 0.5 - 1.0 / (4.0 * gs2) - (jv + 0.5) * 0.4
    ax2.plot(gs2, ys, color=col, lw=1.9, label=lbl)
    # Mark certified Q(i) exact points at g = 0.5, 1.0, 2.0 (for j=1, 3/2)
    if jv <= 1.5:
        pts_g = [0.5, 1.0, 2.0]
        pts_k = [0.5 - 1.0 / (4.0 * gv) - (jv + 0.5) * 0.4 for gv in pts_g]
        ax2.scatter(pts_g, pts_k, color=col, s=26, zorder=5, edgecolor="white", linewidth=0.5)

ax2.axhline(0.0, color="#666666", ls=":", lw=0.9)
ax2.annotate(
    r"$g \to 0^+$: $-\frac{1}{4g} \to -\infty$" + "\n(closure fails at $g=0$)",
    xy=(0.24, -1.35), xytext=(0.38, -1.78),
    fontsize=7.6,
    arrowprops=dict(arrowstyle="->", color="#444444", lw=0.9),
    bbox=dict(boxstyle="round,pad=0.22", fc="#f8f9fa", ec="#cccccc", lw=0.7),
)
ax2.set_title(r"(b) Spin-$j$ Thermal Ladder $+ g J_z + \omega J_z$ (Theorem 5.1)")
ax2.set_xlabel(r"Dephasing weight $g$ ($p = 3/10$, $|1-2p| = 2/5$)")
ax2.set_ylabel(r"Exact $\kappa_{\mathrm{BE}}^{\mathrm{cb}}(j, g, p, \omega)$")
ax2.set_xlim(0.2, 2.5)
ax2.set_ylim(-1.95, 0.45)
ax2.grid(alpha=0.25, lw=0.6)
ax2.legend(loc="lower right", frameon=True, framealpha=0.94, fontsize=7.4)

fig.tight_layout(pad=1.2)
fig.savefig("fig1_qubit_gad_and_spin_j_thermal.pdf")
fig.savefig("fig1_preview.png", dpi=160)
plt.close(fig)

# ============================================================================
# FIGURE 2: Connectivity Paradox (Thm 6.3) & Heat-Bath Essential Singularity (Thm 7.1)
# ============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.1), dpi=200)

# Panel (a): P_3 vs K_3 Glauber & K_3 Heat-Bath vs beta
betas = np.linspace(0.0, 4.5, 400)
xs = np.exp(-betas)

# Exact P_3 Glauber: (3/10) * x / (1 + x)
k_p3 = 0.3 * xs / (1.0 + xs)

# Exact K_3 Heat-Bath kappa_0(1, x, x^2) / (1 + x + x^2)
def k_hb_gibbs(x):
    p0, p1, p2 = 1.0, x, x * x
    s = p0 + p1 + p2
    p0, p1, p2 = p0 / s, p1 / s, p2 / s
    num = (-p0**3 * (p1**2 - p1*p2 + p2**2)
           + p0**2 * (p1**3 + 5*p1**2*p2 + 5*p1*p2**2 + p2**3)
           + 3*p0*p1*p2 * (p1**2 + 3*p1*p2 + p2**2)
           + p1**2*p2**2 * (p1 + p2))
    den = 2.0 * ((p0*p1 + p0*p2 + p1*p2)**2 + p0*p1*p2*(p0 + p1 + p2))
    return num / den

k_hb = np.array([k_hb_gibbs(xv) for xv in xs])

# Exact K_3 Glauber: min of edge (0,1,2) and Schur blocks
# Note: for x <= 0.35 edge (0,1,2) is exact global min; at small beta, compute exact curve from Schur poly!
# Let's compute exact K_3 Glauber minimum across the 3 Schur quadratics + edge (0,1,2) directly!
k_gl_edge = (5*xs**3 + 3*xs**2 + 3*xs - 1.0) / (2.0 * (xs + 1.0) * (xs**2 + 1.0))
# Block 0 & 2 quadratic from symbolic output:
def k_gl_exact(x):
    e012 = (5*x**3 + 3*x**2 + 3*x - 1.0) / (2.0 * (x + 1.0) * (x**2 + 1.0))
    # Block 0 (same root set as Block 2):
    A0 = (20*x**15 + 84*x**14 + 304*x**13 + 744*x**12 + 1472*x**11 + 2440*x**10 + 3316*x**9 + 3908*x**8
          + 3908*x**7 + 3316*x**6 + 2440*x**5 + 1472*x**4 + 744*x**3 + 304*x**2 + 84*x + 20)
    B0 = -(40*x**15 + 164*x**14 + 676*x**13 + 1696*x**12 + 3652*x**11 + 6224*x**10 + 8956*x**9 + 10876*x**8
           + 11272*x**7 + 9956*x**6 + 7476*x**5 + 4760*x**4 + 2444*x**3 + 1064*x**2 + 300*x + 76)
    C0 = (15*x**15 + 81*x**14 + 342*x**13 + 946*x**12 + 1990*x**11 + 3454*x**10 + 4673*x**9 + 5493*x**8
          + 5167*x**7 + 4277*x**6 + 2868*x**5 + 1716*x**4 + 796*x**3 + 332*x**2 + 85*x + 21)
    r0 = (-B0 - np.sqrt(max(0.0, B0*B0 - 4*A0*C0))) / (2*A0)
    # Block 1:
    A1 = (20*x**10 + 44*x**9 + 116*x**8 + 192*x**7 + 248*x**6 + 296*x**5 + 248*x**4 + 192*x**3 + 116*x**2 + 44*x + 20)
    B1 = -(44*x**10 + 120*x**9 + 312*x**8 + 544*x**7 + 732*x**6 + 848*x**5 + 732*x**4 + 544*x**3 + 312*x**2 + 120*x + 44)
    C1 = (17*x**10 + 41*x**9 + 127*x**8 + 252*x**7 + 356*x**6 + 430*x**5 + 356*x**4 + 252*x**3 + 127*x**2 + 41*x + 17)
    r1 = (-B1 - np.sqrt(max(0.0, B1*B1 - 4*A1*C1))) / (2*A1)
    # Block 2 (reversed B0, C0):
    B2 = -(76*x**15 + 300*x**14 + 1064*x**13 + 2444*x**12 + 4760*x**11 + 7476*x**10 + 9956*x**9 + 11272*x**8
           + 10876*x**7 + 8956*x**6 + 6224*x**5 + 3652*x**4 + 1696*x**3 + 676*x**2 + 164*x + 40)
    C2 = (21*x**15 + 85*x**14 + 332*x**13 + 796*x**12 + 1716*x**11 + 2868*x**10 + 4277*x**9 + 5167*x**8
          + 5493*x**7 + 4673*x**6 + 3454*x**5 + 1990*x**4 + 946*x**3 + 342*x**2 + 81*x + 15)
    r2 = (-B2 - np.sqrt(max(0.0, B2*B2 - 4*A0*C2))) / (2*A0)
    return min(e012, r0, r1, r2)

k_gl = np.array([k_gl_exact(xv) for xv in xs])

ax1.axhline(0.0, color="#333333", lw=0.9, ls="-")
ax1.axhline(-0.5, color="#888888", lw=0.9, ls=":")
ax1.plot(betas, k_p3, color="#2e8b57", lw=2.1, label=r"$P_3$ NN-chain Glauber: $\frac{3}{10}\frac{e^{-\beta}}{1+e^{-\beta}} > 0\;\forall\beta$")
ax1.plot(betas, k_gl, color="#1f4e79", lw=2.0, label=r"$K_3$ Complete Glauber ($\beta_c^{\mathrm{Gl}} \approx 1.398$)")
ax1.plot(betas, k_hb, color="#b2182b", lw=1.9, ls="--", label=r"$K_3$ Heat-Bath ($\beta_c^{\mathrm{HB}} \approx 1.336$)")

# Mark exact zero-crossings
ax1.scatter([1.3978969], [0.0], color="#1f4e79", s=34, zorder=6, edgecolor="white", lw=0.6)
ax1.scatter([1.3364179], [0.0], color="#b2182b", s=34, zorder=6, edgecolor="white", lw=0.6)
ax1.annotate(
    "Connectivity Paradox:\nadding edge $0\\!\\leftrightarrow\\!2$ destroys\n$\\kappa > 0$ for $\\beta > 1.398$",
    xy=(2.2, -0.27), xytext=(2.05, 0.25),
    fontsize=7.9,
    arrowprops=dict(arrowstyle="->", color="#1f4e79", lw=0.9),
    bbox=dict(boxstyle="round,pad=0.25", fc="#f8f9fa", ec="#cccccc", lw=0.7),
)
ax1.set_title(r"(a) Thermal Sign-Change & Connectivity Paradox ($P_3$ vs $K_3$)")
ax1.set_xlabel(r"Inverse temperature $\beta$ (Gibbs $E = (0, 1, 2)$)")
ax1.set_ylabel(r"Exact $\kappa_{\mathrm{BE}}^{\mathrm{cb}}(\beta)$")
ax1.set_xlim(0.0, 4.5)
ax1.set_ylim(-0.56, 0.65)
ax1.grid(alpha=0.25, lw=0.6)
ax1.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=7.5)

# Panel (b): Directional Essential Singularity at (1, 0, 0) in Qutrit Heat-Bath
logr = np.linspace(-2.5, 2.5, 400)
rs = 10.0 ** logr
L_lim = -(rs**2 - rs + 1.0) / (2.0 * (rs**2 + 3.0 * rs + 1.0))

def kappa_hb_p0_r(p0_val, r_val):
    rem = 1.0 - p0_val
    p1 = rem * r_val / (1.0 + r_val)
    p2 = rem / (1.0 + r_val)
    num = (-p0_val**3 * (p1**2 - p1*p2 + p2**2)
           + p0_val**2 * (p1**3 + 5*p1**2*p2 + 5*p1*p2**2 + p2**3)
           + 3*p0_val*p1*p2 * (p1**2 + 3*p1*p2 + p2**2)
           + p1**2*p2**2 * (p1 + p2))
    den = 2.0 * ((p0_val*p1 + p0_val*p2 + p1*p2)**2 + p0_val*p1*p2)
    return num / den

y_90 = np.array([kappa_hb_p0_r(0.90, rv) for rv in rs])
y_99 = np.array([kappa_hb_p0_r(0.99, rv) for rv in rs])

ax2.axhline(0.5, color="#2e8b57", lw=1.7, ls="-.", label=r"Exact $T=0$ point $p=(1,0,0)$: $\kappa = +1/2$")
ax2.axhline(0.0, color="#333333", lw=0.8, ls="-")
ax2.plot(logr, y_90, color="#d95f02", lw=1.6, ls=":", label=r"Finite $p_0 = 0.90$")
ax2.plot(logr, y_99, color="#1f4e79", lw=1.8, ls="--", label=r"Near-$T=0$ $p_0 = 0.99$")
ax2.plot(logr, L_lim, color="#b2182b", lw=2.2, label=r"Limit $p_0 \to 1$: $-\frac{r^2-r+1}{2(r^2+3r+1)} \in [-\frac{1}{2}, -\frac{1}{10}]$")
ax2.scatter([0.0], [-0.1], color="#b2182b", s=34, zorder=6, edgecolor="white", lw=0.6)
ax2.annotate(
    "Discontinuous jump $+1$\nfrom $-1/2$ (Gibbs) to $+1/2$",
    xy=(2.05, 0.5), xytext=(0.75, 0.14),
    fontsize=7.7,
    arrowprops=dict(arrowstyle="<->", color="#2e8b57", lw=1.0),
    bbox=dict(boxstyle="round,pad=0.23", fc="#f8f9fa", ec="#cccccc", lw=0.7),
)
ax2.set_title(r"(b) Qutrit Heat-Bath Directional Essential Singularity ($p_0 \to 1$)")
ax2.set_xlabel(r"Directional ratio $\log_{10}(p_1 / p_2) = \log_{10} r$")
ax2.set_ylabel(r"Exact $\kappa_{\mathrm{HB}}(p_0, p_1, p_2)$")
ax2.set_xlim(-2.5, 2.5)
ax2.set_ylim(-0.58, 0.62)
ax2.grid(alpha=0.25, lw=0.6)
ax2.legend(loc="upper left", bbox_to_anchor=(0.01, 0.86), frameon=True, framealpha=0.94, fontsize=7.2)

fig.tight_layout(pad=1.2)
fig.savefig("fig2_connectivity_paradox_and_heat_bath_singularity.pdf")
fig.savefig("fig2_preview.png", dpi=160)
plt.close(fig)
print("GENERATED fig1 & fig2 PDF + PNG successfully!")
