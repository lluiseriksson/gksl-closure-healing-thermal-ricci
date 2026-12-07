# Universal Non-Hermitian GKSL Commutator-Closure Criterion, Coherent Hamiltonian Healing, Exact Bohr–RWA Invariance, Thermal Spin-$j$ Curvature, and the Davies Thermal Sign-Change & Connectivity Paradox

[![CI — Lean 4.36.0 & Zero-Float Exact Verification](https://github.com/lluiseriksson/gksl-closure-healing-thermal-ricci/actions/workflows/ci.yml/badge.svg)](https://github.com/lluiseriksson/gksl-closure-healing-thermal-ricci/actions/workflows/ci.yml)

**AIRR Persistent Identifier:** `ARR-2026-6SB2173Z9888AVC0` (v1)  
**Author:** Lluis Eriksson (Independent Researcher, Östersund, Sweden · `editor@airr.science`)  
**Canonical Record:** https://airr.science/papers/ARR-2026-6SB2173Z9888AVC0/

## Main Results
1. **Theorem 3.1 (Universal Non-Hermitian GKSL Commutator-Closure Criterion):** For any finite-dimensional GKSL generator $\mathcal{L}(X) = i[H, X] + \sum_{a=1}^m (L_a^* X L_a - \frac{1}{2}\{L_a^* L_a, X\})$ with effective Hamiltonian $K := \frac{1}{2}\sum_a L_a^* L_a + iH$ and $\mathcal{S}_2(\mathcal{L}) := \mathrm{span}_{\mathbb{C}}\{I_d, L_a, L_a L_b\}$,
   $$\kappa_{\mathrm{BE}}^{\mathrm{cb}}(\mathcal{L}) > -\infty \iff [K, L_a] \in \mathcal{S}_2(\mathcal{L}) \quad \forall\, a = 1, \dots, m.$$
   - **Corollary 3.2 (Exact Bohr / Davies RWA Invariance):** Whenever $[H, L_a] = \omega_a L_a$ ($\omega_a \in \mathbb{R}$), $\Gamma_2^{\mathrm{cb}}(\mathcal{L}_H) \equiv \Gamma_2^{\mathrm{cb}}(\mathcal{L}_0)$ identically.
   - **Corollary 3.3 (Constructive Hamiltonian Healing & Chiral Time-Reversal Asymmetry):** Explicit rational $d=3$ two-jump dissipator with $\kappa(\mathcal{L}_0) = -\infty$, healed to finite $\kappa(\mathcal{L}_{+H_{\mathrm{heal}}}) \in [-63, -62)$ while $\kappa(\mathcal{L}_{-H_{\mathrm{heal}}}) = -\infty$.
2. **Theorem 4.1 (Exact Thermal Qubit GAD + Dephasing + Bohr Drift Law):** Closed-form $2\times 2$ curvature for all $(p, g, \omega)$, proving exact thermal invariance $\kappa(p, 0, \omega) \equiv \frac{1}{2}$, exact zero-temperature piecewise law $\kappa(0, g, \omega) = \min(\frac{1}{2}, 2g)$ ($g > 0$, discontinuous jump to $\frac{1}{2}$ at $g = 0$), and an exact isospectral crossing at $g = \frac{1}{4}$ with rational curvature $\kappa(p, \frac{1}{4}, \omega) = \frac{1}{2} + p(1 - p)$.
3. **Theorem 5.1 (Universal All-$j \ge 1$ Thermal Spin-Ladder Law):** Explicit 3-term analytic subdiagonal witness proving $\kappa_{\mathrm{BE}}^{\mathrm{cb}}(\mathcal{L}_{j,g,p,\omega}) \le \frac{1}{2} - \frac{1}{4g} - (j + \frac{1}{2})|1 - 2p|$ for all $j \ge 1, g > 0, p \in [0, 1], \omega \in \mathbb{R}$ (with exact global attainment certified over $\mathbb{Q}(i)$ for $j = 1, \frac{3}{2}$).
4. **Theorems 6.1–6.3 & Corollary 6.2 (Universal Davies Edge Curvature, Cascade Obstruction & Connectivity Paradox):** Exact edge-curvature formula on arbitrary weighted graphs, universal obstruction $\limsup_{\beta\to\infty}\kappa \le -\frac{1}{2}$ whenever $G$ contains the triangle $(0,1,2)$ (including $K_d\;\forall d\ge 3$), contrasted with exact global positivity $\kappa_{\mathrm{BE}}^{\mathrm{cb}}(\mathcal{L}_{P_3}^{\mathrm{Gl}}(\beta)) = \frac{3}{10}\frac{e^{-\beta}}{1+e^{-\beta}} > 0\;\forall\beta \ge 0$ (and certified $P_4 > 0$ vs. $K_4 < 0$ in $d = 4$).
5. **Theorem 7.1 (Exact Rational Qutrit Heat-Bath Law & Zero-Temperature Directional Essential Singularity):** Exact global rational law $\kappa_0(p_0, p_1, p_2)$ on $p_0 \ge p_1 \ge p_2 > 0$, Gibbs sign change at $\beta_c^{\mathrm{HB}} \approx 1.3364$, directional limit $-\frac{r^2-r+1}{2(r^2+3r+1)} \in (-\frac{1}{2}, -\frac{1}{10}]$ as $p_0 \to 1, p_1/p_2 = r$, and discontinuous $+1$ jump to $\kappa_{\mathrm{HB}}(1,0,0) = +\frac{1}{2}$.

## Dual Machine Verification
- **Layer 1 (Lean 4.36.0, `Init`-only):** `lean/GKSLClosureThermalRicci.lean` — 16 substantive all-parameter theorems, zero Mathlib, zero `sorry`, zero `native_decide`, zero custom axioms:
  ```bash
  lean -DwarningAsError=true lean/GKSLClosureThermalRicci.lean
  ```
- **Layer 2 (Zero-Float Exact $\mathbb{Q}(i)$ Verification):** `verify/verify_zero_float.py` (standard library only, `ZERO_FLOAT_AST_CLEAN`, 5 exact suites):
  ```bash
  python3 verify/verify_zero_float.py
  ```
  Produces `verify/c16_exact_certificate.json` with deterministic digest:
  `master_sha256: d49c0da02e7399a0eee7510abdd295a33ed8255135d65afbf1ebbc0853aa84df`
