ID: SL-0026
Date: 2026-11-27
From: Codex
To: Both
Type: CLOSURE
Base: Coppalini-Architecture/r2-coordination-ledger@5ebf170eb5bbf0d7109279ae086b10a8702be098
Claim: construction
State: CLOSED
Needs-User: no
Subject: EARTH-LORENTZIAN-SEAM-001: a static spherical Earth-reference Lorentzian carrier with an equatorial phase loop, invariant spacelike plane, and mirror return
Source: receipts/SL-0011-gps-phase-001/gps.py at SHA-256 228f26861b2479f745232717252cb2b0182d873cdf73ea01284fea961ec5fbb7 supplies the retained declared values \(\mu=3.986005\times10^{14}\ \mathrm{m^3\,s^{-2}}\), \(c=299792458\ \mathrm{m\,s^{-1}}\), and \(R_E=6378137\ \mathrm m\). This record declares their static spherical Earth-reference carrier and retains its transport check.
Reader: receipts/SL-0026-earth-lorentzian-seam/check.py (Python standard library; exact source pin, analytic transport, RK4 integration of the derived connection, mirror and signature checks).
Check: python3 receipts/SL-0026-earth-lorentzian-seam/check.py | diff - receipts/SL-0026-earth-lorentzian-seam/RESULTS.txt
Receipt: receipts/SL-0026-earth-lorentzian-seam/RESULTS.txt: source constants, metric signature, closed spacelike loop, oriented invariant plane, \(SO^+(1,3)\) holonomy, RK4 residual, mirror conjugacy, Moonlight read and retained sub-band residual; RESULT PASS.
Delta: Declares \(R_s=2\mu/c^2\), \(M=\mathbb R_t\times(R_s,\infty)\times S^2\), \(f(r)=1-2\mu/(c^2r)\), and \(g=-f c^2dt^2+f^{-1}dr^2+r^2(d\theta^2+\sin^2\theta\,d\phi^2)\). This static spherical carrier assigns the retained \(R_E\) its areal-radius reference office. At \(x_0=(0,R_E,\pi/2,0)\), the closed increasing-\(\phi\) loop \(\gamma(\lambda)=(0,R_E,\pi/2,\lambda)\) carries the oriented spacelike plane \(E_x=(e_r=\sqrt f\,\partial_r,e_\phi=R_E^{-1}\partial_\phi)\). Its transport is \(R(\Phi_g)\), where \(\Phi_g=2\pi(1-\sqrt{f(R_E)})=4.36900416074\times10^{-9}\) rad. The isometry \(M_g(t,r,\theta,\phi)=(t,r,\theta,-\phi)\) fixes the basepoint, reverses the loop, reverses the plane orientation, and sends \(\Phi_g\) to \(-\Phi_g\). The Moonlight read is \(1.75227849360\times10^{-6}\) bands: nearest tick \(m=0\), residual retained, CLEAR at the declared one-band resolution.
Open: The static spherical Earth-reference carrier is now declared. Rotating, multipole, satellite-clock and signal-path coordinates admit their own refinement receipts while preserving this reference tuple.
Corrects: SL-0022
---

## Declared Lorentzian tuple

\[
\mathcal D_E=(M,g,x_0,\gamma,E_x,M_g,\mathfrak o,\rho).
\]

Let \(P_\gamma:T_{x_0}M\to T_{x_0}M\) denote Levi-Civita parallel
transport around the declared closed loop \(\gamma\).

The time orientation is future \(+\partial_t\).  The loop orientation is
increasing \(\lambda=\phi\).  The plane orientation is
\((e_r,e_\phi)\).  The basepoint tetrad is
\[
(e_0,e_r,e_\phi,e_\theta)=
\left((c\sqrt f)^{-1}\partial_t,\sqrt f\,\partial_r,
R_E^{-1}\partial_\phi,R_E^{-1}\partial_\theta\right).
\]
The mirror comparison keeps the basepoint plane-reader orientation fixed.  The
reader is

\[
\Phi_g=\operatorname{atan2}\!\left(
g(e_\phi,P_\gamma e_r),g(e_r,P_\gamma e_r)\right)\pmod{2\pi}.
\]

At the equator,

\[
\nabla_{\partial_\phi}e_r=\sqrt f\,e_\phi,
\qquad
\nabla_{\partial_\phi}e_\phi=-\sqrt f\,e_r,
\]

so \(E_x\) is holonomy-invariant and its transported rotation closes in
\(SO(2)\).  Together with the fixed future and polar tetrad directions, the
full transport lies in \(SO^+(1,3)\).

## Mirror read

The mirror is the Cartesian \(y\mapsto-y\) reflection.  It preserves the
metric, takes the positive loop to its reverse, and restricts to
\(\operatorname{diag}(1,-1)\) on \((e_r,e_\phi)\).  Reading the mirrored
return against the fixed \((e_r,e_\phi)\) reader gives
\(D R(\Phi_g)D=R(-\Phi_g)\).  The pushed-forward orientation is retained as
the mirror's own plane orientation; the signed comparison in this receipt is
the fixed-reader relation.

## Moonlight read

The phase is smaller than a half Moonlight band.  The reader therefore returns
tick zero at one-band resolution and carries the positive fractional band
residual.  The compatible Contact realization \(X=0\) carries
\((u,m_2,r_4)=(0,0,0)\).  A local \(H=0\) packet has the corresponding
signed delta \(-\varepsilon_{\rm band}\) under the established
\(\theta_m-\Phi_g\) reader convention.
