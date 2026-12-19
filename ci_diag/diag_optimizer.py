"""Temporary diagnostic (not for main): optimizer loops per seed, with failure counts and timings."""
import argparse
import os
import platform
import time
import warnings

import numpy as np
import torch
from botorch.test_functions import Branin, BraninCurrin
from botorch.test_functions.synthetic import Hartmann
from torch.quasirandom import SobolEngine

from fanopt.bo import backbone as bb

SETTINGS = {
    "test": dict(num_restarts=4, raw_samples=32, mc_samples=32),
    "default": dict(),  # the function's own defaults: 8 / 128 / 128
    "full": dict(num_restarts=10, raw_samples=512, mc_samples=128),
}
LOW2, HIGH2 = np.array([-5.0, 0.0]), np.array([10.0, 15.0])
BR, H6, BC = Branin(), Hartmann(dim=6), BraninCurrin(negate=True)
BC_REF = np.array([-18.0, -6.0])


def sob(n, seed, dim):
    return SobolEngine(dim, scramble=True, seed=seed).draw(n, dtype=torch.double).numpy()


def branin(x):
    return BR(torch.as_tensor(x)).numpy()[:, None]


def h6(x):
    return H6(torch.as_tensor(x)).numpy()[:, None]


def bc(x):
    return BC(torch.as_tensor((x - LOW2) / (HIGH2 - LOW2))).numpy()


def count(ws):
    msgs = [str(w.message) for w in ws]
    return {
        "fail1": sum("Optimization failed in" in m for m in msgs),
        "fail2": sum("second try" in m for m in msgs),
        "abnormal": sum(m.count("ABNORMAL") for m in msgs),
        "jitter": sum(m.count("added jitter") for m in msgs),
        "other": sum(("Optimization failed" not in m) for m in msgs),
    }


MINIMISERS = np.array([[-np.pi, 12.275], [np.pi, 2.275], [9.42478, 2.475]])


def single(f, low, high, n0, n, seed, kw, noise_sd=0.0, tr=False, opt=None, sign=-1.0):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    d = len(low)
    x = low + sob(n0, seed, d) * (high - low)
    r = f(x) + noise_sd * rng.normal(size=(n0, 1))
    state = bb.TrustRegionState(dim=d) if tr else None
    for _ in range(n):
        y = bb.to_maximization(r, signs=(sign,))
        c = bb.propose_candidates(bb.fit_gp(x, y, low, high), x, y, low, high, tr_state=state, **kw)
        rc = f(c) + noise_sd * rng.normal(size=(1, 1))
        if state is not None:
            state.update(improved=bool(sign * rc[0, 0] > y.max()))
            if state.restart_triggered:
                state = bb.TrustRegionState(dim=d)
        x = np.vstack([x, c])
        r = np.vstack([r, rc])
    true = f(x)[:, 0]
    xn = (x - low) / (high - low)
    new = xn[n0:]
    dmin = [np.abs(new[i] - np.vstack([xn[:n0], new[:i]])).max(axis=1).min() for i in range(n)]
    extra = {
        "dup": int(sum(v < 1e-6 for v in dmin)),
        "edge": float(np.mean((new < 1e-9) | (new > 1 - 1e-9))),
        "best_step": int(true.argmin()) - n0 + 1,
    }
    if d == 2:
        extra["dist"] = round(float(np.linalg.norm(MINIMISERS - x[true.argmin()], axis=1).min()), 3)
    sob_true = f(low + sob(n0 + n, seed, d) * (high - low))
    if sign > 0:
        return float(true.max()), float(sob_true.max()), extra
    return float(true.min()) - opt, float(sob_true.min()) - opt, extra


def multi(seed, kw, noise_fraction=0.0):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    sd = noise_fraction * bc(LOW2 + sob(512, 999, 2) * (HIGH2 - LOW2)).std(axis=0)
    x = LOW2 + sob(6, seed, 2) * (HIGH2 - LOW2)
    y = bc(x) + sd * rng.normal(size=(6, 2))
    for _ in range(24):
        c = bb.propose_candidates(bb.fit_gp(x, y, LOW2, HIGH2), x, y, LOW2, HIGH2, BC_REF, **kw)
        x = np.vstack([x, c])
        y = np.vstack([y, bc(c) + sd * rng.normal(size=(1, 2))])
    hv = bb.hypervolume(bc(x), BC_REF)
    return hv, bb.hypervolume(bc(LOW2 + sob(30, seed, 2) * (HIGH2 - LOW2)), BC_REF), {}


BRANIN_SD = 0.1 * float(branin(LOW2 + sob(512, 999, 2) * (HIGH2 - LOW2)).std())
CASES = {
    "branin": lambda s, kw: single(branin, LOW2, HIGH2, 6, 24, s, kw, opt=0.397887),
    "branin_noisy": lambda s, kw: single(branin, LOW2, HIGH2, 6, 24, s, kw, noise_sd=BRANIN_SD, opt=0.397887),
    "branin_tr": lambda s, kw: single(branin, LOW2, HIGH2, 6, 24, s, kw, tr=True, opt=0.397887),
    "hartmann6": lambda s, kw: single(h6, np.zeros(6), np.ones(6), 12, 30, s, kw, opt=-3.32237),
    "branin_max": lambda s, kw: single(branin, LOW2, HIGH2, 6, 24, s, kw, sign=1.0),
    "branin_tr_short": lambda s, kw: single(branin, LOW2, HIGH2, 6, 12, s, kw, tr=True, opt=0.397887),
    "branin_short": lambda s, kw: single(branin, LOW2, HIGH2, 6, 14, s, kw, opt=0.397887),
    "hartmann6_24": lambda s, kw: single(h6, np.zeros(6), np.ones(6), 12, 24, s, kw, opt=-3.32237),
    "hartmann6_short": lambda s, kw: single(h6, np.zeros(6), np.ones(6), 12, 18, s, kw, opt=-3.32237),
    "bc": lambda s, kw: multi(s, kw),
    "bc_noisy": lambda s, kw: multi(s, kw, 0.1),
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", required=True)
    ap.add_argument("--settings", default="test")
    ap.add_argument("--seeds", default="0-19")
    ap.add_argument("--threads", type=int, default=0)
    a = ap.parse_args()
    if a.threads:
        torch.set_num_threads(a.threads)
    lo, hi = (int(v) for v in a.seeds.split("-"))
    print(
        f"ENV {platform.platform()} cpu_count={os.cpu_count()} torch={torch.__version__} "
        f"torch_threads={torch.get_num_threads()} interop={torch.get_num_interop_threads()} "
        f"OMP={os.environ.get('OMP_NUM_THREADS')} MKL={os.environ.get('MKL_NUM_THREADS')}",
        flush=True,
    )
    if lo == 0:
        print(torch.__config__.parallel_info(), flush=True)
    vals, sobs, times = [], [], []
    for seed in range(lo, hi + 1):
        t = time.time()
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            v, s, extra = CASES[a.case](seed, SETTINGS[a.settings])
        dt = time.time() - t
        vals.append(v), sobs.append(s), times.append(dt)
        print(
            f"ROW case={a.case} settings={a.settings} threads={torch.get_num_threads()} seed={seed} "
            f"value={v:.4f} sobol={s:.4f} {count(ws)} {extra} t={dt:.1f}",
            flush=True,
        )
    v, s = np.array(vals), np.array(sobs)
    better = (v > s) if a.case.startswith("bc") or a.case == "branin_max" else (v < s)
    print(
        f"SUMMARY case={a.case} settings={a.settings} threads={torch.get_num_threads()} n={len(v)} "
        f"min={v.min():.4f} q25={np.quantile(v, .25):.4f} median={np.median(v):.4f} "
        f"q75={np.quantile(v, .75):.4f} max={v.max():.4f} sorted={np.round(np.sort(v), 3).tolist()} "
        f"beats_sobol={int(better.sum())}/{len(v)} t_median={np.median(times):.1f} t_max={max(times):.1f} "
        f"t_total={sum(times):.0f}",
        flush=True,
    )
