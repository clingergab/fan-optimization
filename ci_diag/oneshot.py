"""Temporary diagnostic: single-proposal quantities the trust-region and noise tests assert on."""
import warnings

import numpy as np
import torch
from botorch.test_functions import Branin
from torch.quasirandom import SobolEngine

from fanopt.bo import backbone as bb

warnings.filterwarnings("ignore")
LOW, HIGH = np.array([-5.0, 0.0]), np.array([10.0, 15.0])
BR = Branin()


def sob(n, seed):
    return SobolEngine(2, scramble=True, seed=seed).draw(n, dtype=torch.double).numpy()


def branin(x):
    return BR(torch.as_tensor(x)).numpy()[:, None]


def offsets(data_seed, length):
    x = LOW + sob(8, data_seed) * (HIGH - LOW)
    y = bb.to_maximization(branin(x), signs=(1.0,))
    m = bb.fit_gp(x, y, LOW, HIGH)
    best = ((x - LOW) / (HIGH - LOW))[int(np.argmax(y[:, 0]))]
    out = []
    for seed in range(6):
        tr = None if length is None else bb.TrustRegionState(dim=2, length=length)
        c = bb.propose_candidates(m, x, y, LOW, HIGH, tr_state=tr, num_restarts=4, raw_samples=32, mc_samples=32, seed=seed)
        out.append(round(float(np.abs((c - LOW) / (HIGH - LOW) - best).max()), 4))
    return out


print("ONESHOT no_tr data_seed=3", offsets(3, None))
for L in (0.1, 0.2, 0.4):
    print("ONESHOT tr data_seed=2 length", L, offsets(2, L))
sd = 0.1 * float(branin(LOW + sob(512, 999) * (HIGH - LOW)).std())
ratios = []
for seed in range(10):
    x = np.repeat(LOW + sob(20, seed) * (HIGH - LOW), 3, axis=0)
    y = -(branin(x) + np.random.default_rng(seed).normal(0.0, sd, (60, 1)))
    m = bb.fit_gp(x, y, LOW, HIGH)
    ratios.append(round(float(m.likelihood.noise.sqrt() * m.outcome_transform.stdvs) / sd, 3))
print("ONESHOT noise ratios seeds 0-9", ratios)
