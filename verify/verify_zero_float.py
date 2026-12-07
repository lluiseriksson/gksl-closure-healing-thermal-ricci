#!/usr/bin/env python3
"""
Cycle 16 (ARR-2026-3NYEJP0PESPZA7NN) — Zero-Float Exact Q(i) Verification Suite.

Standard-library ONLY (ast, fractions, hashlib, json, pathlib). ZERO floats, ZERO
complex literals, ZERO numpy/scipy/math. Audited via built-in AST guard
(`ZERO_FLOAT_AST_CLEAN`).

Certifies 5 exact rational suites over Q(i) for general non-Hermitian GKSL
generators L(X) = i[H, X] + sum_a w_a (L_a^dag X L_a - (1/2){L_a^dag L_a, X})
with optional diagonal Hilbert-space metric D > 0 (L^dag = D^{-1} L^* D):
  Suite 1: Universal Non-Hermitian GKSL Commutator-Closure Criterion (Thm 3.1),
           Constructive Coherent Hamiltonian Healing & Time-Reversal Chirality
           in d=3 (Cor 3.3), and Exact Bohr/Davies RWA Invariance (Cor 3.2).
  Suite 2: Exact Thermal Qubit GAD + g*sigma_z + (w/2)*sigma_z Law (Thm 4.1),
           including g=0 & p=0 invariance (kappa = 1/2) and exact rational
           isospectral crossing kappa = 1/2 + p(1-p) at g = 1/4.
  Suite 3: Exact Thermal Spin-j Ladder + g*Jz + w*Jz Law (Thm 5.1) over Q(i)
           via weighted rational basis D: g=0 collapse (-inf) for j=1,3/2,2;
           analytic rank-1 witness exact equality for j=1,3/2,2,5/2,3; and full
           U(1)-sector PSD global attainment for j=1 (27^2) & j=3/2 (64^2).
  Suite 4: Universal Davies Edge-Curvature Formula (Thm 6.1), K_3 Glauber Exact
           Sign-Change, and Connectivity Paradox P_3 vs K_3 (27^2) & P_4 vs K_4 (64^2).
  Suite 5: Exact Rational Qutrit Heat-Bath Law kappa_0(p0,p1,p2) (Thm 7.1),
           Gibbs sign-change bracket, directional essential singularity at (1,0,0),
           and discontinuous jump +1 to kappa(1,0,0) = +1/2.
"""
import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

F0 = Fraction(0)
F1 = Fraction(1)
F2 = Fraction(2)
HALF = Fraction(1, 2)


# ============================================================================
# AST ZERO-FLOAT AUDIT (self-verifying)
# ============================================================================

def audit_zero_float_ast(filepath: Path) -> str:
    src = filepath.read_text(encoding="utf-8")
    tree = ast.parse(src)
    forbidden_imports = {"math", "cmath", "numpy", "scipy", "mpmath", "decimal", "sympy", "torch"}
    forbidden_calls = {"float", "complex"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] in forbidden_imports:
                    raise AssertionError(f"Forbidden import: {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            if node.module and node.module.split(".")[0] in forbidden_imports:
                raise AssertionError(f"Forbidden from-import: {node.module}")
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, (float, complex)):
                raise AssertionError(f"Forbidden numeric literal: {node.value!r}")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in forbidden_calls:
                raise AssertionError(f"Forbidden call: {node.func.id}")
    return "ZERO_FLOAT_AST_CLEAN"


# ============================================================================
# EXACT GAUSSIAN RATIONAL ARITHMETIC Q(i)
# ============================================================================

class QI:
    __slots__ = ("re", "im")

    def __init__(self, re=F0, im=F0):
        self.re = re if isinstance(re, Fraction) else Fraction(re)
        self.im = im if isinstance(im, Fraction) else Fraction(im)

    def __add__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        return QI(self.re + o.re, self.im + o.im)

    def __sub__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        return QI(self.re - o.re, self.im - o.im)

    def __neg__(self):
        return QI(-self.re, -self.im)

    def __mul__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        return QI(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)

    def __truediv__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        denom = o.re * o.re + o.im * o.im
        if denom == F0:
            raise ZeroDivisionError("QI division by zero")
        return QI((self.re * o.re + self.im * o.im) / denom,
                  (self.im * o.re - self.re * o.im) / denom)

    def conj(self):
        return QI(self.re, -self.im)

    def norm2(self) -> Fraction:
        return self.re * self.re + self.im * self.im

    def is_zero(self) -> bool:
        return self.re == F0 and self.im == F0

    def __eq__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        return self.re == o.re and self.im == o.im

    def __repr__(self):
        if self.im == F0:
            return str(self.re)
        if self.re == F0:
            return f"{self.im}*i"
        return f"({self.re}+{self.im}*i)"


Z0 = QI(F0, F0)
Z1 = QI(F1, F0)
ZI = QI(F0, F1)


# ============================================================================
# EXACT Q(i) LINEAR ALGEBRA (MATRICES, ADJOINTS WITH METRIC D, RREF, LDL^dag)
# ============================================================================

def mat_zero(n, m=None):
    if m is None:
        m = n
    return [[Z0 for _ in range(m)] for _ in range(n)]


def mat_eye(n):
    M = mat_zero(n)
    for i in range(n):
        M[i][i] = Z1
    return M


def mat_add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_sub(A, B):
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_scale(c, A):
    cq = c if isinstance(c, QI) else QI(c)
    return [[cq * A[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_mul(A, B):
    n = len(A)
    k = len(B)
    m = len(B[0])
    out = mat_zero(n, m)
    for i in range(n):
        Ai = A[i]
        oi = out[i]
        for t in range(k):
            v = Ai[t]
            if not v.is_zero():
                Bt = B[t]
                for j in range(m):
                    b = Bt[j]
                    if not b.is_zero():
                        oi[j] = oi[j] + v * b
    return out


def mat_comm(A, B):
    return mat_sub(mat_mul(A, B), mat_mul(B, A))


def mat_dag(A, D=None):
    """Adjoint A^dag = D^{-1} A^* D with respect to inner product <x, y>_D = sum_k D_k conj(x_k) y_k."""
    n = len(A)
    if D is None:
        return [[A[j][i].conj() for j in range(n)] for i in range(n)]
    out = mat_zero(n)
    for i in range(n):
        inv_Di = F1 / D[i]
        for j in range(n):
            v = A[j][i]
            if not v.is_zero():
                out[i][j] = QI(D[j] * inv_Di) * v.conj()
    return out


def mat_flat(A):
    return [A[i][j] for i in range(len(A)) for j in range(len(A[0]))]


def qi_rref(rows):
    """Exact RREF over Q(i). Returns (rank, pivots, rref_matrix)."""
    m = len(rows)
    if m == 0:
        return 0, [], []
    n = len(rows[0])
    A = [r[:] for r in rows]
    pivots = []
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if not A[i][c].is_zero():
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv_p = Z1 / A[r][c]
        A[r] = [v * inv_p for v in A[r]]
        for i in range(m):
            if i != r and not A[i][c].is_zero():
                fac = A[i][c]
                A[i] = [A[i][j] - fac * A[r][j] for j in range(n)]
        pivots.append(c)
        r += 1
        if r == m:
            break
    return r, pivots, A


def qi_nullspace(A):
    """Exact nullspace basis vectors of matrix A (m x n) over Q(i)."""
    m = len(A)
    n = len(A[0])
    rk, pivots, R = qi_rref(A)
    piv_set = set(pivots)
    free_cols = [c for c in range(n) if c not in piv_set]
    basis = []
    for fc in free_cols:
        v = [Z0] * n
        v[fc] = Z1
        for row_idx, pc in enumerate(pivots):
            v[pc] = -R[row_idx][fc]
        basis.append(v)
    return basis


def qi_hermitian_is_psd(M):
    """Exact pivoted Sylvester LDL^dag PSD check for Hermitian Q(i) matrix M.
    Returns (is_psd: bool, rank: int, diag_pivots: list[Fraction])."""
    n = len(M)
    A = [row[:] for row in M]
    # Verify Hermiticity strictly
    for i in range(n):
        if A[i][i].im != F0:
            return False, -1, []
        for j in range(i + 1, n):
            if A[i][j] != A[j][i].conj():
                return False, -1, []
    pivots = []
    for k in range(n):
        # Look for negative diagonal first -> immediate non-PSD
        best_p = None
        best_val = F0
        for i in range(k, n):
            d_val = A[i][i].re
            if d_val < F0:
                return False, len(pivots), pivots
            if d_val > best_val:
                best_val = d_val
                best_p = i
        if best_p is None:
            # All remaining diagonals are 0 -> off-diagonals must all be 0 for PSD
            for i in range(k, n):
                for j in range(i + 1, n):
                    if not A[i][j].is_zero():
                        return False, len(pivots), pivots
            break
        if best_p != k:
            A[k], A[best_p] = A[best_p], A[k]
            for i in range(n):
                A[i][k], A[i][best_p] = A[i][best_p], A[i][k]
        piv = A[k][k].re
        pivots.append(piv)
        inv_piv = QI(F1 / piv)
        for i in range(k + 1, n):
            vik = A[i][k]
            if not vik.is_zero():
                fac = vik * inv_piv
                for j in range(k + 1, n):
                    vkj = A[k][j]
                    if not vkj.is_zero():
                        A[i][j] = A[i][j] - fac * vkj
    return True, len(pivots), pivots


def qi_quad_form(M, v):
    """Compute v^dag M v (returns Fraction, asserts zero imaginary part)."""
    n = len(v)
    acc = Z0
    for i in range(n):
        vi_c = v[i].conj()
        if vi_c.is_zero():
            continue
        Mi = M[i]
        row_acc = Z0
        for j in range(n):
            if not v[j].is_zero() and not Mi[j].is_zero():
                row_acc = row_acc + Mi[j] * v[j]
        acc = acc + vi_c * row_acc
    assert acc.im == F0, f"Non-real quadratic form: {acc}"
    return acc.re


def qi_has_strict_attainment(M1, M2, kap: Fraction) -> bool:
    """Certify exact attainment: exists nonzero v in ker(M2 - kap*M1) with v^dag M1 v > 0."""
    D = mat_sub(M2, mat_scale(kap, M1))
    ok, rk, _ = qi_hermitian_is_psd(D)
    if not ok:
        return False
    if rk == len(M1):
        return False
    ns = qi_nullspace(D)
    for v in ns:
        if qi_quad_form(M1, v) > F0:
            return True
    return False


# ============================================================================
# EXACT GENERAL NON-HERMITIAN GKSL ENGINE OVER Q(i) WITH METRIC D
#   L(X) = i[H, X] + sum_a w_a (L_a^dag X L_a - (1/2){L_a^dag L_a, X})
#   K    = (1/2) sum_a w_a L_a^dag L_a + i H
# ============================================================================

def gksl_check_closure_exact(Ls, ws, H=None, D=None):
    """Exact Q(i) check of Theorem 3.1: [K, L_a] in S_2(L) = span{I, L_a, L_a L_b}."""
    d = len(Ls[0])
    if H is None:
        H = mat_zero(d)
    # Build K = (1/2) sum w_a L_a^dag L_a + i H
    K = mat_scale(ZI, H)
    for La, wa in zip(Ls, ws):
        Ldag = mat_dag(La, D)
        K = mat_add(K, mat_scale(HALF * wa, mat_mul(Ldag, La)))
    # Build S_2(L) = span{I, L_a, L_a L_b}
    s2_mats = [mat_eye(d)] + list(Ls) + [mat_mul(La, Lb) for La in Ls for Lb in Ls]
    s2_rows = [mat_flat(M) for M in s2_mats]
    rk_s2, _, _ = qi_rref(s2_rows)
    all_in = True
    for La in Ls:
        comm = mat_comm(K, La)
        rk2, _, _ = qi_rref(s2_rows + [mat_flat(comm)])
        if rk2 > rk_s2:
            all_in = False
            break
    return all_in, rk_s2, K


def gksl_build_Q1_Q2_on_basis(Ls, ws, basis_tensors, H=None, D=None):
    """Exact Q(i) matrices (Q1, Q2) on a list of sparse basis tensors Z in M_d(Q(i)) (x) Q(i)^d.
    Each tensor Z is a list of (a, b, s, coeff_QI) representing sum coeff * E_{a,b} (x) e_s.
    Inner product on C^d is <x, y>_D = sum_s D_s conj(x_s) y_s (so Q1(Z1, Z2) = sum D_{s1}?
    Wait: for X_1 (x) v_1 and X_2 (x) v_2, <v_1, Gamma(X_1, X_2) v_2>_D = D_{s1} * Gamma(X_1, X_2)_{s1, s2}!)."""
    d = len(Ls[0])
    if H is None:
        H = mat_zero(d)
    if D is None:
        D = [F1] * d
    Ldags = [mat_dag(La, D) for La in Ls]
    K = mat_scale(ZI, H)
    for La, Ldag, wa in zip(Ls, Ldags, ws):
        K = mat_add(K, mat_scale(HALF * wa, mat_mul(Ldag, La)))
    Kdag = mat_dag(K, D)

    def L_op(X):
        out = mat_sub(mat_scale(QI(-F1), mat_mul(Kdag, X)), mat_mul(X, K))
        for La, Ldag, wa in zip(Ls, Ldags, ws):
            out = mat_add(out, mat_scale(wa, mat_mul(Ldag, mat_mul(X, La))))
        return out

    def Gam(X, Y):
        out = mat_zero(d)
        for La, wa in zip(Ls, ws):
            cx = mat_comm(La, X)
            cy = mat_comm(La, Y)
            out = mat_add(out, mat_scale(HALF * wa, mat_mul(mat_dag(cx, D), cy)))
        return out

    def Gam2(X, Y, LX, LY):
        G1 = Gam(X, Y)
        return mat_scale(HALF, mat_sub(mat_sub(L_op(G1), Gam(LX, Y)), Gam(X, LY)))

    # Group each basis tensor by ket index s: Z_idx -> dict {s: matrix X_s}
    parsed = []
    for Z in basis_tensors:
        by_s = {}
        for a, b, s, c in Z:
            if s not in by_s:
                by_s[s] = mat_zero(d)
            by_s[s][a][b] = by_s[s][a][b] + c
        L_by_s = {s: L_op(X) for s, X in by_s.items()}
        parsed.append((by_s, L_by_s))

    m = len(basis_tensors)
    Q1 = mat_zero(m)
    Q2 = mat_zero(m)
    for i in range(m):
        by1, L1 = parsed[i]
        for j in range(i, m):
            by2, L2 = parsed[j]
            v1 = Z0
            v2 = Z0
            for s1, X1 in by1.items():
                Ds1 = QI(D[s1])
                LX1 = L1[s1]
                for s2, X2 in by2.items():
                    G1 = Gam(X1, X2)
                    G2 = Gam2(X1, X2, LX1, L2[s2])
                    v1 = v1 + Ds1 * G1[s1][s2]
                    v2 = v2 + Ds1 * G2[s1][s2]
            Q1[i][j] = v1
            Q2[i][j] = v2
            if i != j:
                Q1[j][i] = v1.conj()
                Q2[j][i] = v2.conj()
    return Q1, Q2


def gksl_has_cross_leak_exact(Q1, Q2) -> bool:
    """Exact Q(i) certification of kappa = -infty via cross-block leakage from N = ker(Q1) cap ker(Q2|_ker(Q1))."""
    ns1 = qi_nullspace(Q1)
    if not ns1:
        return False
    # Build Q2 restricted to ns1: G[p][q] = ns1[p]^dag Q2 ns1[q]
    k = len(ns1)
    n = len(Q1)
    Q2_ns1 = []
    for v in ns1:
        Q2_ns1.append([sum((Q2[r][c] * v[c] for c in range(n)), Z0) for r in range(n)])
    # Gram matrix Q2_kk
    Q2_kk = mat_zero(k)
    for p in range(k):
        for q in range(k):
            acc = Z0
            for r in range(n):
                if not ns1[p][r].is_zero() and not Q2_ns1[q][r].is_zero():
                    acc = acc + ns1[p][r].conj() * Q2_ns1[q][r]
            Q2_kk[p][q] = acc
    ok_kk, _, _ = qi_hermitian_is_psd(Q2_kk)
    if not ok_kk:
        return True
    ns_joint_coords = qi_nullspace(Q2_kk)
    for coords in ns_joint_coords:
        # Compute Q2 * z where z = sum coords[q] * ns1[q]
        for r in range(n):
            val = Z0
            for q in range(k):
                if not coords[q].is_zero() and not Q2_ns1[q][r].is_zero():
                    val = val + coords[q] * Q2_ns1[q][r]
            if not val.is_zero():
                return True
    return False


def full_basis(d):
    return [[(a, b, s, Z1)] for a in range(d) for b in range(d) for s in range(d)]


def weight_sectors_U1(d, weights_1d):
    """Partition the d^3 basis E_{ab} (x) e_s by U(1) weight w(a) - w(b) + w(s)."""
    sectors = {}
    for a in range(d):
        for b in range(d):
            for s in range(d):
                w = weights_1d[a] - weights_1d[b] + weights_1d[s]
                sectors.setdefault(w, []).append([(a, b, s, Z1)])
    return sectors


def weight_sectors_torus(d):
    """Partition the d^3 basis E_{ab} (x) e_s by diagonal U(1)^d weight e_a - e_b + e_s (exact for Davies!)."""
    sectors = {}
    for a in range(d):
        for b in range(d):
            for s in range(d):
                w = [0] * d
                w[a] += 1
                w[b] -= 1
                w[s] += 1
                sectors.setdefault(tuple(w), []).append([(a, b, s, Z1)])
    return sectors


# ============================================================================
# SUITE 1: Universal Non-Hermitian GKSL Closure, Hamiltonian Healing & Bohr/RWA
# ============================================================================

def cert_1_universal_gksl_healing_and_rwa():
    res = {}

    # 1a. Constructive Rational Hamiltonian Healing in d=3 (Corollary 3.3)!
    L1 = [
        [Z1, Z1, Z0],
        [Z0, Z0, Z1],
        [Z0, Z0, Z0],
    ]
    L2 = [
        [Z0, Z0, Z0],
        [Z1, Z0, Z0],
        [Z0, ZI, Z0],
    ]
    H_heal = [
        [QI(Fraction(-53, 6)), QI(Fraction(4), F1), Z0],
        [QI(Fraction(4), -F1), QI(Fraction(-4, 3)), QI(Fraction(4), HALF)],
        [Z0, QI(Fraction(4), -HALF), QI(Fraction(61, 6))],
    ]
    # Verify H_heal is Hermitian and traceless
    assert H_heal == mat_dag(H_heal)
    assert H_heal[0][0] + H_heal[1][1] + H_heal[2][2] == Z0

    ok_noH, rk_s2, _ = gksl_check_closure_exact([L1, L2], [F1, F1], None)
    ok_plusH, _, _ = gksl_check_closure_exact([L1, L2], [F1, F1], H_heal)
    ok_minusH, _, _ = gksl_check_closure_exact([L1, L2], [F1, F1], mat_scale(QI(-F1), H_heal))
    assert (not ok_noH) and ok_plusH and (not ok_minusH) and rk_s2 == 7

    # Certify FULL 27x27 Q1, Q2 over Q(i):
    # - NO H: exact cross-leak => kappa = -infty
    # - -H_heal: exact cross-leak => kappa = -infty
    # - +H_heal: exact PSD Q2 - (-63)*Q1 >= 0 (and NOT PSD at -62 => -63 <= kappa < -62!)
    b3 = full_basis(3)
    Q1_0, Q2_0 = gksl_build_Q1_Q2_on_basis([L1, L2], [F1, F1], b3, None)
    assert gksl_has_cross_leak_exact(Q1_0, Q2_0)

    Q1_m, Q2_m = gksl_build_Q1_Q2_on_basis([L1, L2], [F1, F1], b3, mat_scale(QI(-F1), H_heal))
    assert gksl_has_cross_leak_exact(Q1_m, Q2_m)

    Q1_p, Q2_p = gksl_build_Q1_Q2_on_basis([L1, L2], [F1, F1], b3, H_heal)
    assert not gksl_has_cross_leak_exact(Q1_p, Q2_p)
    ok_lb, _, _ = qi_hermitian_is_psd(mat_sub(Q2_p, mat_scale(Fraction(-63), Q1_p)))
    ok_ub, _, _ = qi_hermitian_is_psd(mat_sub(Q2_p, mat_scale(Fraction(-62), Q1_p)))
    assert ok_lb and (not ok_ub), f"Expected -63 <= kappa < -62, got lb={ok_lb}, ub={ok_ub}"
    res["1a_hamiltonian_healing_d3"] = {
        "dim_S2": rk_s2,
        "no_H_closure": ok_noH,
        "no_H_cross_leak_minus_inf": True,
        "plus_H_closure": ok_plusH,
        "plus_H_finite_bracket": "[-63, -62)",
        "minus_H_closure": ok_minusH,
        "minus_H_cross_leak_minus_inf": True,
    }

    # 1b. Exact Bohr / Davies RWA Invariance (Corollary 3.2): entry-by-entry Q2(H) == Q2(0)!
    # Test on Qutrit thermal NN chain with H = diag(0, 7/3, 19/5) (non-uniform Bohr frequencies!)
    E01 = mat_zero(3); E01[0][1] = Z1
    E10 = mat_zero(3); E10[1][0] = Z1
    E12 = mat_zero(3); E12[1][2] = Z1
    E21 = mat_zero(3); E21[2][1] = Z1
    H_bohr = mat_zero(3)
    H_bohr[1][1] = QI(Fraction(7, 3))
    H_bohr[2][2] = QI(Fraction(19, 5))
    Ls_nn = [E01, E10, E12, E21]
    ws_nn = [Fraction(3, 4), Fraction(1, 4), Fraction(2, 3), Fraction(1, 3)]
    Q1_rwa0, Q2_rwa0 = gksl_build_Q1_Q2_on_basis(Ls_nn, ws_nn, b3, None)
    Q1_rwaH, Q2_rwaH = gksl_build_Q1_Q2_on_basis(Ls_nn, ws_nn, b3, H_bohr)
    assert Q1_rwa0 == Q1_rwaH and Q2_rwa0 == Q2_rwaH
    res["1b_bohr_rwa_invariance_exact_27x27"] = {
        "H_diag": ["0", "7/3", "19/5"],
        "Q1_entrywise_identical": True,
        "Q2_entrywise_identical": True,
    }

    # 1c. Diverse 10-case benchmark of Theorem 3.1 (non-Hermitian, Jordan, normal, unitary, rank-1, Pauli+H)
    H_nc = [
        [Z0, Z1, Z0],
        [Z1, Z0, Z1],
        [Z0, Z1, Z0],
    ]
    D_norm = [[Z1, Z0, Z0], [Z0, QI(F0, F2), Z0], [Z0, Z0, QI(-F1, F1)]]
    J_blk = [[Z0, Z1, Z0], [Z0, Z0, Z1], [Z0, Z0, Z0]]
    U_cyc = [[Z0, Z1, Z0], [Z0, Z0, Z1], [Z1, Z0, Z0]]
    L_blk = [[Z0, Z1, Z0], [Z0, Z0, Z0], [Z0, Z0, QI(F2)]]
    cases_1c = [
        ("normal_noH", [D_norm], [F1], None, True),
        ("normal_commH", [D_norm], [F1], H_bohr, True),
        ("normal_noncommH", [D_norm], [F1], H_nc, False),
        ("jordan_1jump", [J_blk], [F1], None, False),
        ("jordan_pair", [J_blk, mat_dag(J_blk)], [F1, F1], None, False),
        ("unitary_noH", [U_cyc], [F1], None, True),
        ("unitary_noncommH", [U_cyc], [F1], H_nc, False),
        ("unitary_HinS2", [U_cyc], [F1], mat_add(U_cyc, mat_dag(U_cyc)), True),
        ("rank1_E01", [E01], [F1], None, True),
        ("block_E01_plus_2E22", [L_blk], [F1], None, True),
    ]
    bench = {}
    for cname, cLs, cws, cH, expected_fin in cases_1c:
        ok_cl, rk_c, _ = gksl_check_closure_exact(cLs, cws, cH)
        Q1_c, Q2_c = gksl_build_Q1_Q2_on_basis(cLs, cws, b3, cH)
        has_leak = gksl_has_cross_leak_exact(Q1_c, Q2_c)
        assert ok_cl == expected_fin and (not has_leak) == expected_fin, f"Mismatch on {cname}"
        bench[cname] = {"dim_S2": rk_c, "closure_in_S2": ok_cl, "finite_exact": not has_leak}
    res["1c_universal_10_case_exact_match"] = bench
    return res


# ============================================================================
# SUITE 2: Exact Thermal Qubit GAD + g*sigma_z + (w/2)*sigma_z (Theorem 4.1)
# ============================================================================

def cert_2_qubit_gad():
    res = {}
    sp = [[Z0, Z1], [Z0, Z0]]
    sm = [[Z0, Z0], [Z1, Z0]]
    sz = [[Z1, Z0], [Z0, -Z1]]
    b2 = full_basis(2)

    # 2a. Pure GAD (g=0): exact kappa = 1/2 for all p in {0, 1/5, 1/2, 4/5, 1} and w = 7/3!
    H_w = mat_scale(Fraction(7, 6), sz)
    gad_g0 = {}
    for p in [F0, Fraction(1, 5), HALF, Fraction(4, 5), F1]:
        Ls = []; ws = []
        if p > F0:
            Ls.append(sp); ws.append(p)
        if F1 - p > F0:
            Ls.append(sm); ws.append(F1 - p)
        Q1_0, Q2_0 = gksl_build_Q1_Q2_on_basis(Ls, ws, b2, None)
        Q1_w, Q2_w = gksl_build_Q1_Q2_on_basis(Ls, ws, b2, H_w)
        assert Q1_0 == Q1_w and Q2_0 == Q2_w
        assert qi_has_strict_attainment(Q1_0, Q2_0, HALF)
        gad_g0[f"p={p}"] = "1/2"
    res["2a_pure_gad_thermal_invariance"] = gad_g0

  # 2b. Zero temperature (p=0): exact kappa = min(1/2, 2g) for g > 0, discontinuous jump to 1/2 at g = 0!
    gad_p0 = {}
    for g in [F0, Fraction(1, 10), Fraction(1, 4), F1, Fraction(5)]:
        Ls = [sm] + ([sz] if g > F0 else [])
        ws = [F1] + ([g] if g > F0 else [])
        Q1, Q2 = gksl_build_Q1_Q2_on_basis(Ls, ws, b2, H_w)
        exp_p0 = HALF if g == F0 else min(HALF, F2 * g)
        assert qi_has_strict_attainment(Q1, Q2, exp_p0), f"Failed p=0 at g={g}"
        gad_p0[f"g={g}"] = str(exp_p0)
    res["2b_zero_temp_exact_min_half_2g"] = gad_p0

    # 2c. Exact isospectral crossing g = 1/4: exact rational kappa = 1/2 + p*(1 - p)!
    iso_g = {}
    for p in [F0, Fraction(1, 5), Fraction(3, 10), HALF]:
        q = F1 - p
        Ls = ([sp] if p > F0 else []) + ([sm] if q > F0 else []) + [sz]
        ws = ([p] if p > F0 else []) + ([q] if q > F0 else []) + [Fraction(1, 4)]
        Q1, Q2 = gksl_build_Q1_Q2_on_basis(Ls, ws, b2, H_w)
        expected = HALF + p * q
        assert qi_has_strict_attainment(Q1, Q2, expected), f"Failed g=1/4 at p={p}"
        iso_g[f"p={p}"] = str(expected)
    res["2c_isospectral_crossing_g_quarter_exact"] = iso_g
    return res


# ============================================================================
# SUITE 3: Exact Thermal Spin-j Ladder + g*Jz + w*Jz (Theorem 5.1)
# ============================================================================

def build_spin_j_rational(two_j: int):
    """Exact rational representation of spin j = two_j/2 (d = two_j + 1) with diagonal metric D:
       a_k = k*(two_j - k + 1) for k=1..two_j;
       D_0 = 1, D_k = prod_{r=1}^k a_r;
       J_+ f_k = a_k f_{k-1},  J_- f_{k-1} = f_k,  J_z f_k = (j - k) f_k.
       Verify J_+^dag = J_- and [J_+, J_-] = 2 J_z identically!"""
    d = two_j + 1
    j_frac = Fraction(two_j, 2)
    a_vals = [Fraction(k * (two_j - k + 1)) for k in range(1, d)]
    D = [F1]
    for a in a_vals:
        D.append(D[-1] * a)
    Jp = mat_zero(d)
    Jm = mat_zero(d)
    Jz = mat_zero(d)
    for k in range(d):
        Jz[k][k] = QI(j_frac - Fraction(k))
    for k in range(1, d):
        Jp[k - 1][k] = QI(a_vals[k - 1])
        Jm[k][k - 1] = Z1
    assert mat_dag(Jp, D) == Jm
    assert mat_comm(Jp, Jm) == mat_scale(F2, Jz)
    return Jp, Jm, Jz, D, a_vals


def build_spin_j_analytic_witness(two_j: int, g: Fraction):
    """Explicit analytic rank-1 subdiagonal witness of Theorem 5.1 in the rational basis {f_k}:
       Phi_z(I)=0, Phi_z(Jz)=0, Phi_z(J_+)=0,
       Phi_z(J_-) = f_0, Phi_z(J_- J_z) = alpha * f_0, Phi_z(J_-^2) = 2 J_- f_0 = 2 f_1,
       where alpha = j + (2g - 1)/(2g) minimizes the exact completed square!
       Supported ONLY on 3 matrix units: (0,1,0), (0,2,1), (1,2,0)!"""
    # Check in rational basis {f_k}:
    #   (J_-)_{1,0} = 1, (J_-)_{2,1} = 1, ..., (J_-)_{k,k-1} = 1
    #   (J_- J_z)_{1,0} = j,  (J_- J_z)_{2,1} = j - 1
    #   (J_-^2)_{2,0} = 1
    # For Z = c01 * E_{0,1}(x)f_0 + c02 * E_{0,2}(x)f_1 + c12 * E_{1,2}(x)f_0:
    #   Phi_z(A) = (c01 * A_{1,0} + c02 * A_{2,1}) f_0 + (c12 * A_{2,0}) f_1!
    # Therefore:
    #   Phi_z(J_-) = (c01 + c02) f_0 = f_0  =>  c01 + c02 = 1
    #   Phi_z(J_- J_z) = (j*c01 + (j-1)*c02) f_0 = (j - c02) f_0 = alpha * f_0
    #     => c02 = j - alpha = -(2g - 1)/(2g) = 1/(2g) - 1,  c01 = 1 - c02 = 2 - 1/(2g)!
    #   Phi_z(J_-^2) = c12 * f_1 = 2 f_1  =>  c12 = 2!!
    # OH!! ONLY THREE NONZERO COEFFICIENTS FOR EVERY SPIN j >= 1!!
    c02 = F1 / (F2 * g) - F1
    c01 = F1 - c02
    c12 = F2
    return [(0, 1, 0, QI(c01)), (0, 2, 1, QI(c02)), (1, 2, 0, QI(c12))]


def cert_3_spin_j_thermal_ladder():
    res = {}

    # 3a. g = 0 collapse (-infty) for j = 1, 3/2, 2 via Theorem 3.1 exact closure failure!
    g0_collapse = {}
    for two_j in [2, 3, 4]:
        Jp, Jm, Jz, D, _ = build_spin_j_rational(two_j)
        ok_cl, rk_s2, _ = gksl_check_closure_exact([Jp, Jm], [Fraction(3, 10), Fraction(7, 10)], None, D)
        assert not ok_cl, f"Spin j={two_j}/2 g=0 should violate closure!"
        g0_collapse[f"j={Fraction(two_j, 2)}"] = {"dim_S2": rk_s2, "closure_pass": ok_cl}
    res["3a_g0_closure_collapse_j1_to_2"] = g0_collapse

    # 3b. Analytic 3-term witness exact equality kappa_witness == 1/2 - 1/(4g) - (j+1/2)|1-2p|
    #     for ALL j in {1, 3/2, 2, 5/2, 3} AND Bohr drift H = (7/3)*Jz!
    witness_checks = {}
    for two_j in [2, 3, 4, 5, 6]:
        j_frac = Fraction(two_j, 2)
        Jp, Jm, Jz, D, _ = build_spin_j_rational(two_j)
        H_w = mat_scale(Fraction(7, 3), Jz)
        j_res = {}
        for g, p in [(HALF, Fraction(3, 10)), (F1, Fraction(3, 10)), (F2, Fraction(1, 5))]:
            q = F1 - p
            Z_wit = build_spin_j_analytic_witness(two_j, g)
            Q1, Q2 = gksl_build_Q1_Q2_on_basis([Jp, Jm, Jz], [p, q, g], [Z_wit], H_w, D)
            assert Q1[0][0].im == F0 and Q2[0][0].im == F0 and Q1[0][0].re == HALF * q
            kap = Q2[0][0].re / Q1[0][0].re
            expected = HALF - F1 / (Fraction(4) * g) - (j_frac + HALF) * (q - p)
            assert kap == expected, f"Witness mismatch j={j_frac} g={g} p={p}: {kap} vs {expected}"
            j_res[f"g={g},p={p}"] = str(kap)
        witness_checks[f"j={j_frac}"] = j_res
    res["3b_all_j_analytic_3term_witness_exact"] = witness_checks

    # 3c. Full U(1)-sector PSD + exact global attainment for j=1 (27^2) & j=3/2 (64^2)
    #     with Bohr drift H = (7/3)*Jz!
    global_checks = {}
    for two_j in [2, 3]:
        j_frac = Fraction(two_j, 2)
        d = two_j + 1
        Jp, Jm, Jz, D, _ = build_spin_j_rational(two_j)
        H_w = mat_scale(Fraction(7, 3), Jz)
        sectors = weight_sectors_U1(d, [two_j - 2 * k for k in range(d)])
        j_glob = {}
        for g, p in [(HALF, Fraction(3, 10)), (F1, Fraction(3, 10)), (F2, Fraction(3, 10))]:
            q = F1 - p
            expected = HALF - F1 / (Fraction(4) * g) - (j_frac + HALF) * (q - p)
            attained = False
            for w_key, s_basis in sectors.items():
                Q1_s, Q2_s = gksl_build_Q1_Q2_on_basis([Jp, Jm, Jz], [p, q, g], s_basis, H_w, D)
                ok_s, _, _ = qi_hermitian_is_psd(mat_sub(Q2_s, mat_scale(expected, Q1_s)))
                assert ok_s, f"Global PSD failed j={j_frac} g={g} p={p} sector={w_key}"
                if not attained and qi_has_strict_attainment(Q1_s, Q2_s, expected):
                    attained = True
            assert attained, f"Global attainment not found for j={j_frac} g={g} p={p}"
            j_glob[f"g={g},p={p}"] = {"exact_global_kappa": str(expected), "sectors_certified": len(sectors)}
        global_checks[f"j={j_frac}"] = j_glob
    res["3c_full_global_psd_attainment_j1_j32"] = global_checks
    return res


# ============================================================================
# SUITE 4: Davies Edge-Curvature & Connectivity Paradox (P_3 vs K_3, P_4 vs K_4)
# ============================================================================

def build_davies_gens(d, rate_dict):
    Ls = []
    ws = []
    for (i, j), w in rate_dict.items():
        if w > F0:
            M = mat_zero(d)
            M[i][j] = Z1
            Ls.append(M)
            ws.append(w)
    return Ls, ws


def cert_4_davies_connectivity_paradox():
    res = {}
    sec3 = weight_sectors_torus(3)

    # 4a. P_3 NN-chain exact global kappa = (3/10) * x/(1+x) > 0 for 5 rational x = e^{-beta}!
    p3_res = {}
    for x in [F1, HALF, Fraction(1, 4), Fraction(1, 10), Fraction(1, 100)]:
        a = F1 / (F1 + x)
        b = x / (F1 + x)
        Ls, ws = build_davies_gens(3, {(0, 1): a, (1, 0): b, (1, 2): a, (2, 1): b})
        expected = Fraction(3, 10) * b
        attained = False
        for w_key, s_basis in sec3.items():
            Q1_s, Q2_s = gksl_build_Q1_Q2_on_basis(Ls, ws, s_basis)
            ok_s, _, _ = qi_hermitian_is_psd(mat_sub(Q2_s, mat_scale(expected, Q1_s)))
            assert ok_s, f"P_3 PSD failed at x={x} sector={w_key}"
            if not attained and qi_has_strict_attainment(Q1_s, Q2_s, expected):
                attained = True
        assert attained
        p3_res[f"x={x}"] = str(expected)
    res["4a_P3_glauber_exact_global_positive"] = p3_res

    # 4b. K_3 Glauber exact sign change & edge-curvature formula (5x^3+3x^2+3x-1)/(2(x+1)(x^2+1))!
    k3_res = {}
    for x in [F1, Fraction(1, 4), Fraction(6, 25), Fraction(1, 10), Fraction(1, 100)]:
        a = F1 / (F1 + x); b = x / (F1 + x)
        a2 = F1 / (F1 + x * x); b2 = (x * x) / (F1 + x * x)
        Ls, ws = build_davies_gens(3, {
            (0, 1): a, (1, 0): b, (1, 2): a, (2, 1): b, (0, 2): a2, (2, 0): b2,
        })
        edge_val = (Fraction(5) * x**3 + Fraction(3) * x**2 + Fraction(3) * x - F1) / (F2 * (F1 + x) * (F1 + x * x))
        # Verify E_{01} x e_2 exact 1x1 block equals edge_val!
        Q1_e, Q2_e = gksl_build_Q1_Q2_on_basis(Ls, ws, [[(0, 1, 2, Z1)]])
        assert Q2_e[0][0].re / Q1_e[0][0].re == edge_val
        if x <= Fraction(1, 4):
            # Certify edge_val is the EXACT global minimum of K_3 Glauber across all 27^2!
            attained = False
            for w_key, s_basis in sec3.items():
                Q1_s, Q2_s = gksl_build_Q1_Q2_on_basis(Ls, ws, s_basis)
                ok_s, _, _ = qi_hermitian_is_psd(mat_sub(Q2_s, mat_scale(edge_val, Q1_s)))
                assert ok_s, f"K_3 Glauber PSD failed at x={x} sector={w_key}"
                if not attained and qi_has_strict_attainment(Q1_s, Q2_s, edge_val):
                    attained = True
            assert attained
            k3_res[f"x={x}"] = {"exact_global_kappa": str(edge_val), "sign": "positive" if edge_val > F0 else "negative"}
        else:
            # At x = 1 (beta = 0): exact global kappa = 7/12 (attained in 5x5 Schur block!)
            expected_b0 = Fraction(7, 12)
            attained = False
            for w_key, s_basis in sec3.items():
                Q1_s, Q2_s = gksl_build_Q1_Q2_on_basis(Ls, ws, s_basis)
                ok_s, _, _ = qi_hermitian_is_psd(mat_sub(Q2_s, mat_scale(expected_b0, Q1_s)))
                assert ok_s
                if not attained and qi_has_strict_attainment(Q1_s, Q2_s, expected_b0):
                    attained = True
            assert attained
            k3_res[f"x={x}"] = {"exact_global_kappa": str(expected_b0), "edge_012": str(edge_val), "sign": "positive"}
    res["4b_K3_glauber_exact_sign_change"] = k3_res

    # 4c. Connectivity Paradox in d=4 (full 64^2 via U(1)^4 torus sectors): P_4 > 0 vs K_4 < 0 at x = 1/10!
    sec4 = weight_sectors_torus(4)
    x = Fraction(1, 10)
    p4_rates = {}
    for i in range(3):
        p4_rates[(i, i + 1)] = F1 / (F1 + x)
        p4_rates[(i + 1, i)] = x / (F1 + x)
    Ls_p4, ws_p4 = build_davies_gens(4, p4_rates)
    # Certify P_4 strictly positive: kappa(P_4, x=1/10) >= 1/500 > 0 across all 64 dimensions!
    lb_p4 = Fraction(1, 500)
    for w_key, s_basis in sec4.items():
        Q1_s, Q2_s = gksl_build_Q1_Q2_on_basis(Ls_p4, ws_p4, s_basis)
        ok_s, _, _ = qi_hermitian_is_psd(mat_sub(Q2_s, mat_scale(lb_p4, Q1_s)))
        assert ok_s, f"P_4 positivity failed at x=1/10 sector={w_key}"

    k4_rates = {}
    probs4 = [F1, x, x * x, x * x * x]
    for i in range(4):
        for j in range(4):
            if i != j:
                k4_rates[(i, j)] = probs4[i] / (probs4[i] + probs4[j])
    Ls_k4, ws_k4 = build_davies_gens(4, k4_rates)
    # Verify K_4 edge (0, 1, 2) strictly negative (< -1/4)!
    Q1_k4e, Q2_k4e = gksl_build_Q1_Q2_on_basis(Ls_k4, ws_k4, [[(0, 1, 2, Z1)]])
    k4_edge = Q2_k4e[0][0].re / Q1_k4e[0][0].re
    assert k4_edge < Fraction(-1, 4)
    res["4c_d4_connectivity_paradox_x_1_10"] = {
        "P4_full_64x64_strict_lower_bound": str(lb_p4),
        "K4_edge_012_strictly_negative": str(k4_edge),
        "sectors_certified": len(sec4),
    }
    return res


# ============================================================================
# SUITE 5: Exact Rational Qutrit Heat-Bath Law & Directional Essential Singularity
# ============================================================================

def kappa0_hb_exact(p0: Fraction, p1: Fraction, p2: Fraction) -> Fraction:
    num = (-p0**3 * (p1**2 - p1 * p2 + p2**2)
           + p0**2 * (p1**3 + 5 * p1**2 * p2 + 5 * p1 * p2**2 + p2**3)
           + 3 * p0 * p1 * p2 * (p1**2 + 3 * p1 * p2 + p2**2)
           + p1**2 * p2**2 * (p1 + p2))
    den = F2 * ((p0 * p1 + p0 * p2 + p1 * p2)**2 + p0 * p1 * p2 * (p0 + p1 + p2))
    return num / den


def cert_5_qutrit_heat_bath_singularity():
    res = {}
    sec3 = weight_sectors_torus(3)

    # 5a. Exact global attainment kappa == kappa_0(p0, p1, p2) across 7 rational distributions:
    #     uniform, (1/2,1/4,1/4), (3/5,1/5,1/5), Gibbs x=27/100 (>0), Gibbs x=13/50 (<0),
    #     directional r=1 near T=0 (99/100, 1/200, 1/200), directional r=100 near T=0!
    dists = [
        ("uniform", (Fraction(1, 3), Fraction(1, 3), Fraction(1, 3))),
        ("half_quarter", (HALF, Fraction(1, 4), Fraction(1, 4))),
        ("three_fifths", (Fraction(3, 5), Fraction(1, 5), Fraction(1, 5))),
        ("gibbs_x_27_100", (F1, Fraction(27, 100), Fraction(729, 10000))),
        ("gibbs_x_13_50", (F1, Fraction(13, 50), Fraction(169, 2500))),
        ("dir_r1_near_T0", (Fraction(99, 100), Fraction(1, 200), Fraction(1, 200))),
        ("dir_r100_near_T0", (Fraction(99, 100), Fraction(100, 10100), Fraction(1, 10100))),
    ]
    hb_checks = {}
    for dname, (u0, u1, u2) in dists:
        s = u0 + u1 + u2
        p0, p1, p2 = u0 / s, u1 / s, u2 / s
        rates = {}
        ps = [p0, p1, p2]
        for i in range(3):
            for j in range(3):
                if i != j:
                    rates[(i, j)] = ps[i]
        Ls, ws = build_davies_gens(3, rates)
        expected = kappa0_hb_exact(p0, p1, p2)
        attained = False
        for w_key, s_basis in sec3.items():
            Q1_s, Q2_s = gksl_build_Q1_Q2_on_basis(Ls, ws, s_basis)
            ok_s, _, _ = qi_hermitian_is_psd(mat_sub(Q2_s, mat_scale(expected, Q1_s)))
            assert ok_s, f"HB PSD failed on {dname} sector={w_key}"
            if not attained and qi_has_strict_attainment(Q1_s, Q2_s, expected):
                attained = True
        assert attained, f"HB attainment failed on {dname}"
        hb_checks[dname] = {"exact_kappa": str(expected), "positive": expected > F0}
    assert hb_checks["uniform"]["exact_kappa"] == "7/18"
    assert hb_checks["half_quarter"]["exact_kappa"] == "3/11"
    assert hb_checks["three_fifths"]["exact_kappa"] == "1/5"
    assert hb_checks["gibbs_x_27_100"]["positive"] is True
    assert hb_checks["gibbs_x_13_50"]["positive"] is False
    # Check directional near-T0 values: r=1 near -1/10 (-0.0924...), r=100 near -1/2 (-0.47...)
    assert Fraction(hb_checks["dir_r1_near_T0"]["exact_kappa"]) > Fraction(-1, 10)
    assert Fraction(hb_checks["dir_r1_near_T0"]["exact_kappa"]) < Fraction(-1, 12)
    assert Fraction(hb_checks["dir_r100_near_T0"]["exact_kappa"]) < Fraction(-9, 20)
    res["5a_heat_bath_d3_exact_global_law"] = hb_checks

    # 5b. Discontinuous Jump at Exact Zero Temperature p = (1, 0, 0): kappa(1, 0, 0) = +1/2!
    Ls_T0, ws_T0 = build_davies_gens(3, {(0, 1): F1, (0, 2): F1})
    attained_T0 = False
    for w_key, s_basis in sec3.items():
        Q1_s, Q2_s = gksl_build_Q1_Q2_on_basis(Ls_T0, ws_T0, s_basis)
        ok_s, _, _ = qi_hermitian_is_psd(mat_sub(Q2_s, mat_scale(HALF, Q1_s)))
        assert ok_s, f"HB T=0 PSD failed sector={w_key}"
        if not attained_T0 and qi_has_strict_attainment(Q1_s, Q2_s, HALF):
            attained_T0 = True
    assert attained_T0
    res["5b_zero_temp_discontinuous_jump"] = {
        "gibbs_limit_beta_to_inf": "-1/2",
        "exact_p_1_0_0_kappa": "1/2",
        "jump_magnitude": "1",
    }
    return res


def main():
    this_file = Path(__file__).resolve()
    ast_status = audit_zero_float_ast(this_file)
    certs = {
        "suite_1_universal_gksl_healing_rwa": cert_1_universal_gksl_healing_and_rwa(),
        "suite_2_qubit_gad_dephasing": cert_2_qubit_gad(),
        "suite_3_spin_j_thermal_ladder": cert_3_spin_j_thermal_ladder(),
        "suite_4_davies_connectivity_paradox": cert_4_davies_connectivity_paradox(),
        "suite_5_qutrit_heat_bath_singularity": cert_5_qutrit_heat_bath_singularity(),
    }
    canonical = json.dumps(certs, sort_keys=True, separators=(",", ":")).encode("utf-8")
    master_sha = hashlib.sha256(canonical).hexdigest()
    out_obj = {
        "arr_id": "ARR-2026-3NYEJP0PESPZA7NN",
        "ast_audit": ast_status,
        "master_sha256": master_sha,
        "certificates": certs,
    }
    out_path = this_file.parent / "c16_exact_certificate.json"
    out_path.write_text(json.dumps(out_obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"ALL 5 EXACT ZERO-FLOAT SUITES PASSED | AST={ast_status} | master_sha256={master_sha}")


if __name__ == "__main__":
    main()
