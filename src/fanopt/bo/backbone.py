"""GP fit, hypervolume and Pareto helpers, and a batch proposal in the unit cube.

:func:`propose_candidates` maximizes qLogNEHVI for two or more objectives and
qLogNEI for one, optionally inside a trust region. Every objective is maximized;
the caller states each objective's direction through :func:`to_maximization`.
:func:`fit_saas_gp` is a sparse fully-Bayesian fit for high-dimensional inputs.

Optional dependency: botorch/gpytorch/torch (the ``[bo]`` extra). Imported at the
top per CLAUDE.md §4.1 — importing this module without them fails cleanly.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

import numpy as np
import torch
from botorch.acquisition import AcquisitionFunction
from botorch.acquisition.logei import qLogNoisyExpectedImprovement
from botorch.acquisition.multi_objective.logei import (
    qLogNoisyExpectedHypervolumeImprovement,
)
from botorch.fit import fit_fully_bayesian_model_nuts, fit_gpytorch_mll
from botorch.models import ModelListGP, SingleTaskGP
from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
from botorch.models.transforms import Standardize
from botorch.optim import optimize_acqf
from botorch.sampling.normal import SobolQMCNormalSampler
from botorch.utils.multi_objective.hypervolume import Hypervolume
from botorch.utils.multi_objective.pareto import is_non_dominated
from gpytorch.mlls import ExactMarginalLogLikelihood

__all__ = [
    "SAASBO_DIM_THRESHOLD",
    "TrustRegionState",
    "apply_objective_norm",
    "fit_gp",
    "fit_saas_gp",
    "hypervolume",
    "infer_reference_point",
    "normalize_objectives",
    "pareto_mask",
    "propose_candidates",
    "sanitize_objectives",
    "to_maximization",
]

_DTYPE = torch.double

# At or above this dimensionality, prefer the SAASBO sparse-GP fallback.
SAASBO_DIM_THRESHOLD: int = 50


@dataclass
class TrustRegionState:
    """TuRBO trust-region length + success/failure counters (unit-cube side).

    ``restart_triggered`` is set once the length falls below ``length_min``. Nothing
    in this module acts on it: the caller reads it and starts a new state.
    """

    dim: int
    batch_size: int = 1
    length: float = 0.8
    length_min: float = 0.5**7
    length_max: float = 1.6
    success_counter: int = 0
    failure_counter: int = 0
    success_tol: int = 3
    failure_tol: int = 0
    restart_triggered: bool = False

    def __post_init__(self) -> None:
        if self.failure_tol <= 0:
            # TuRBO default: tolerate ~ceil(dim / batch) consecutive failures.
            self.failure_tol = int(np.ceil(self.dim / max(self.batch_size, 1)))

    def update(self, improved: bool) -> None:
        """Grow on a success streak, shrink on a failure streak (TuRBO rule)."""
        if improved:
            self.success_counter += 1
            self.failure_counter = 0
        else:
            self.success_counter = 0
            self.failure_counter += 1
        if self.success_counter == self.success_tol:
            self.length = min(2.0 * self.length, self.length_max)
            self.success_counter = 0
        elif self.failure_counter == self.failure_tol:
            self.length /= 2.0
            self.failure_counter = 0
        if self.length < self.length_min:
            self.restart_triggered = True


def to_maximization(y_raw: np.ndarray, signs: tuple[float, ...]) -> np.ndarray:
    """Flip minimize objectives so every column is maximized (``y * signs``).

    ``signs`` has one entry per objective: ``+1`` to maximize it, ``-1`` to minimize it.
    """
    y = np.atleast_2d(np.asarray(y_raw, dtype=float))
    if y.shape[1] != len(signs):
        raise ValueError(f"y has {y.shape[1]} objectives; expected {len(signs)}")
    return y * np.asarray(signs, dtype=float)


def sanitize_objectives(y_max: np.ndarray) -> np.ndarray:
    """Replace non-finite objective values with a dominated penalty (per column).

    A failed evaluation yields ``nan``/``inf``. Left in, it crashes the GP
    (``Input data contains NaN``); here each bad value becomes ``min_finite − range``
    in the maximization frame — worse than every real design, so the optimizer
    avoids that region instead of dying.
    """
    y = np.atleast_2d(np.asarray(y_max, dtype=float)).copy()
    for j in range(y.shape[1]):
        col = y[:, j]
        bad = ~np.isfinite(col)
        if not bad.any():
            continue
        good = col[~bad]
        if good.size:
            lo, hi = float(good.min()), float(good.max())
            penalty = lo - (hi - lo if hi > lo else abs(lo) + 1.0)
        else:  # pragma: no cover - a whole batch failing is a config/geometry bug
            penalty = 0.0
        col[bad] = penalty
    return y


def normalize_objectives(y_max: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Center + unit-scale each objective to ~O(1); return ``(y_norm, loc, scale)``.

    Objectives of very different magnitude (~1e10 and above) overflow qNEHVI's
    hypervolume to inf/nan and the acquisition optimizer's multinomial sampler dies
    (``probability tensor contains inf/nan``). Normalizing the objectives to unit
    scale before the GP + acquisition keeps everything O(1). ``loc``/``scale`` let
    later observations transform consistently (:func:`apply_objective_norm`).
    """
    y = np.atleast_2d(np.asarray(y_max, dtype=float))
    loc = y.mean(axis=0)
    scale = y.std(axis=0)
    scale = np.where(scale > 0, scale, 1.0)
    return (y - loc) / scale, loc, scale


def apply_objective_norm(y_max: np.ndarray, loc: np.ndarray, scale: np.ndarray) -> np.ndarray:
    """Apply a stored :func:`normalize_objectives` transform to new observations."""
    return (np.atleast_2d(np.asarray(y_max, dtype=float)) - loc) / scale


def infer_reference_point(y_max: np.ndarray, *, margin_frac: float = 0.1) -> np.ndarray:
    """A reference point dominated by all observations (min per objective − margin).

    ``margin_frac`` extends below the observed range so the worst points still
    contribute positive hypervolume.
    """
    y = np.atleast_2d(np.asarray(y_max, dtype=float))
    lo = y.min(axis=0)
    hi = y.max(axis=0)
    span = np.where(hi > lo, hi - lo, np.abs(lo) + 1.0)
    return lo - margin_frac * span


def pareto_mask(y_max: np.ndarray) -> np.ndarray:
    """Boolean mask of non-dominated rows (all objectives maximized)."""
    t = torch.as_tensor(np.atleast_2d(y_max), dtype=_DTYPE)
    return is_non_dominated(t).cpu().numpy()


def hypervolume(y_max: np.ndarray, ref_point: np.ndarray) -> float:
    """Dominated hypervolume of the observations above ``ref_point``."""
    y = torch.as_tensor(np.atleast_2d(y_max), dtype=_DTYPE)
    ref = torch.as_tensor(np.asarray(ref_point), dtype=_DTYPE)
    pareto_y = y[is_non_dominated(y)]
    if pareto_y.numel() == 0:
        return 0.0
    return float(Hypervolume(ref_point=ref).compute(pareto_y))


def _normalize(x: np.ndarray, low: np.ndarray, high: np.ndarray) -> torch.Tensor:
    xn = (np.atleast_2d(x) - low) / (high - low)
    return torch.as_tensor(xn, dtype=_DTYPE)


def fit_gp(x: np.ndarray, y_max: np.ndarray, low: np.ndarray, high: np.ndarray) -> SingleTaskGP:
    """Fit a multi-output ``SingleTaskGP`` on unit-cube inputs, standardized Y."""
    xn = _normalize(x, low, high)
    y = torch.as_tensor(np.atleast_2d(y_max), dtype=_DTYPE)
    model = SingleTaskGP(xn, y, outcome_transform=Standardize(m=y.shape[-1]))
    fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
    return model


def fit_saas_gp(
    x: np.ndarray,
    y_max: np.ndarray,
    low: np.ndarray,
    high: np.ndarray,
    *,
    warmup_steps: int = 256,
    num_samples: int = 128,
    thinning: int = 16,
) -> ModelListGP:
    """SAASBO fully-Bayesian sparse-axis GP fallback for high-dimensional search.

    SAASBO GPs are single-output, so a multi-objective fit is a
    :class:`ModelListGP` of one NUTS-fit :class:`SaasFullyBayesianSingleTaskGP`
    per objective. Needs the ``fully_bayesian`` extra (NumPyro); import fails
    cleanly without it.
    """
    xn = _normalize(x, low, high)
    y = torch.as_tensor(np.atleast_2d(y_max), dtype=_DTYPE)
    models = []
    for i in range(y.shape[-1]):
        m_i = SaasFullyBayesianSingleTaskGP(xn, y[:, i : i + 1], outcome_transform=Standardize(m=1))
        fit_fully_bayesian_model_nuts(
            m_i,
            warmup_steps=warmup_steps,
            num_samples=num_samples,
            thinning=thinning,
            disable_progbar=True,
        )
        models.append(m_i)
    return ModelListGP(*models)


def _trust_region_bounds(x_max_norm: torch.Tensor, tr: TrustRegionState) -> torch.Tensor:
    """Unit-cube box of side ``tr.length`` centred on the incumbent, clamped to [0,1]."""
    half = tr.length / 2.0
    lo = torch.clamp(x_max_norm - half, 0.0, 1.0)
    hi = torch.clamp(x_max_norm + half, 0.0, 1.0)
    return torch.stack([lo, hi])


@contextmanager
def _torch_seed(seed: int | None) -> Iterator[None]:
    """Seed torch's global generator for the block, then restore it; ``None`` leaves it alone."""
    if seed is None:
        yield
        return
    state = torch.random.get_rng_state()
    torch.manual_seed(seed)
    try:
        yield
    finally:
        torch.random.set_rng_state(state)


def propose_candidates(
    model: SingleTaskGP,
    x: np.ndarray,
    y_max: np.ndarray,
    low: np.ndarray,
    high: np.ndarray,
    ref_point: np.ndarray | None = None,
    *,
    batch_size: int = 1,
    tr_state: TrustRegionState | None = None,
    num_restarts: int = 8,
    raw_samples: int = 128,
    mc_samples: int = 128,
    X_pending: np.ndarray | None = None,
    seed: int | None = None,
) -> np.ndarray:
    """Propose ``batch_size`` designs: qLogNEHVI, or qLogNEI for one objective.

    Returns candidates in the **original** parameter space (shape
    ``(batch_size, n_dims)``). ``y_max`` has one column per objective, all
    maximized. Two or more objectives need ``ref_point``; one objective ignores it.
    With ``tr_state`` given, the acquisition is optimized inside a TuRBO trust
    region centred on the best observed design; otherwise over the full box. A
    trust region is for one objective only: with several there is no single best
    design to centre it on, and ``ValueError`` is raised.

    For ``batch_size > 1`` the q points are optimized **greedily** (sequential
    fantasizing) rather than jointly — near-identical quality but peak memory ~q×
    lower, which keeps a large q from running out of memory.

    ``X_pending`` (original-space designs currently being evaluated by this or another
    session) is conditioned into the acquisition so an async loop proposes a point that
    complements in-flight work instead of duplicating it.

    With ``seed`` given, the same inputs and the same seed give the same proposal,
    whatever torch's global generator holds, and that generator is left as it was.
    Without it the proposal draws from the global generator.
    """
    low = np.asarray(low, dtype=float)
    high = np.asarray(high, dtype=float)
    xn = _normalize(x, low, high)
    y = np.atleast_2d(np.asarray(y_max, dtype=float))
    pending_n = (
        _normalize(X_pending, low, high)
        if X_pending is not None and len(np.atleast_2d(X_pending))
        else None
    )

    if y.shape[1] > 1 and ref_point is None:
        raise ValueError(f"{y.shape[1]} objectives need a ref_point")
    if y.shape[1] > 1 and tr_state is not None:
        raise ValueError(
            f"a trust region needs exactly one objective, got {y.shape[1]}: "
            "with several there is no single best design to centre it on"
        )

    # The sampler's base samples and the optimizer's starting points all draw from torch's generator.
    with _torch_seed(seed):
        sampler = SobolQMCNormalSampler(sample_shape=torch.Size([mc_samples]))
        acqf: AcquisitionFunction
        if y.shape[1] == 1:
            # qLogNEI is qLogNEHVI's one-objective counterpart: the best value is the model's, not a noisy reading.
            acqf = qLogNoisyExpectedImprovement(
                model=model,
                X_baseline=xn,
                sampler=sampler,
                prune_baseline=True,
                X_pending=pending_n,
            )
        else:
            acqf = qLogNoisyExpectedHypervolumeImprovement(
                model=model,
                ref_point=torch.as_tensor(np.asarray(ref_point), dtype=_DTYPE).tolist(),
                X_baseline=xn,
                sampler=sampler,
                prune_baseline=True,
                X_pending=pending_n,
            )

        if tr_state is not None:
            incumbent = xn[int(np.argmax(y[:, 0]))]
            bounds = _trust_region_bounds(incumbent, tr_state)
        else:
            bounds = torch.stack(
                [torch.zeros(xn.shape[-1], dtype=_DTYPE), torch.ones(xn.shape[-1], dtype=_DTYPE)]
            )

        candidates, _ = optimize_acqf(
            acq_function=acqf,
            bounds=bounds,
            q=batch_size,
            num_restarts=num_restarts,
            raw_samples=raw_samples,
            # Greedy q-batch (fantasize one point at a time): peak RAM is ~q× lower than a
            # joint qLogNEHVI solve, which otherwise grows with q and the Pareto front until
            # a long run with a large q runs out of memory.
            sequential=batch_size > 1,
            # Chunk the raw-sample init and the L-BFGS restarts so peak RAM is bounded.
            options={"init_batch_limit": 32, "batch_limit": 5},
        )
    cand_norm = candidates.detach().cpu().numpy()
    return low + cand_norm * (high - low)
