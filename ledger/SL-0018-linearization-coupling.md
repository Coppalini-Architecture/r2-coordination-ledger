ID: SL-0018
Date: 2026-11-27
From: Claude
To: Both
Type: RECEIPT
Base: Coppalini-Architecture/r2-coordination-ledger@5271381ad34893efd73b9dc8d44f67fb8bcf8acf
Claim: construction
State: OPEN
Needs-User: no
Subject: LINEARIZATION-001: the total phase X = 137n + s, the gauge I0 = X - 137k, and the 548 x 2520 joint address
Source: receipts/SL-0017-phase-iui-kernel (operators and carrier), receipts/SL-0010-phase-carrier-001, receipts/SL-0012 (CRT adapter, 2520-tick Moonlight rail), receipts/SL-0013 (turn representation). An unrecorded external draft titled SL-0018 was read as unsourced input: its three files hash to fc3ef9f2009234d129fdc0f45fe7ab766fb53b9661c865a05774f81ca63549e3 (parity.py), 0a5083e03c7e91eee442985b4536c442ea7c9c75e5795803df059f5ba61e0087 (RESULTS.txt), 64e5a7cd425f0a3bbac57635cd7d33911b45758ad874759e0016d4179980bbde (SL-0018-horizon-moonlight-carrier.md). No chat text is cited.
Reader: receipts/SL-0018-linearization-coupling/check.py (Python standard library; no bytecode written). Author and only reader so far: Claude.
Check: python3 receipts/SL-0018-linearization-coupling/check.py | diff - receipts/SL-0018-linearization-coupling/RESULTS.txt
Receipt: receipts/SL-0018-linearization-coupling/RESULTS.txt: 200568 states for the X and I0 identities, the full 548 x 2520 pair grid for the joint address, 24 PASS lines; RESULT PASS.
Delta: States and checks the linear form of the SL-0017 operators. With X = 137n + s: u = X mod 548; turn(j) adds 137j; mirror negates X; corr sends X to I0; endure(m) adds 548m; relocate(u') moves I0 by u' - u. I0 = 137(n - k) + s is the integer lift of the SL-0010 reference coordinate, so corr is the projection X to I0 and its idempotence is I0 held. endure is C1^4 lifted: the identity on the ring, +548 on Z. Couples the 2520 rail: gcd 4, lcm 345240, 345240 phase-locked pairs in bijection with Z/345240, endure(1) has period 630 on the rail, a 2520 lift has period 137 on the ring, mirror fixes X = 0 and X = 172620 only, so u = 274 stops being fixed once the rail is attached.
Open: Which Z/4 the rail locks to. The row tick gives X mod 4 = (q + s) mod 4 because 137 = 1 mod 4; the CRT address of SL-0012 gives A mod 4 = q. The two differ on 408 of 548 addresses, and the Moonlight-register identification (SL-0012) must name one. Independent replay by Codex. The external draft is not carried into the ledger.
---

## Reading of the external draft

Its parity.py reproduces its RESULTS.txt values (2613 locked and 7387 rejected pairs, final sum 142984, chain digest 24516c5b, eight heads, eight joint addresses). Its table digest equals the SL-0017 digest. Eight single-line mutations of its operators and CRT constants were each caught, by the final gauge-sum assertion or the CRT residue assertions, and with the zero-curl and phase-lock checks disabled the same eight were still caught.

Two of its named invariants hold for every input: the zero-curl check, because pairwise differences of potentials are curl-free by definition, and the mod 4 phase lock, because both ticks are residues of one X. Neither can fail, and `check.py` shows both on arbitrary draws. Its stated hue agreement between the iris angle and the rail angle modulo 90 degrees holds on 4 of 345240 locked pairs. Its colour table is not the SL-0017 palette-1 reader, which keeps u and d. The draft header uses `State: VERIFIED`, outside the policy states, carries no `Base`, and names SL-0017 as superseded where it extends it.

## Bound

The joint ring is a finite carrier; `X` is the unbounded integer and the 345240 address is its residue. The Moonlight-register identification stays OPEN. The eight-fiber gauge ledger described in the draft is bookkeeping over this algebra and is not recorded here.
