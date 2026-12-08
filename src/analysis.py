"""Group comparison, permutation test, bootstrap interval and rank statistics. Standard library only."""
import itertools
import random
import statistics

SEED = 12345


def mean_diff(base, tuned):
    return statistics.fmean(base) - statistics.fmean(tuned)


def permutation_p(base, tuned, n_perm=20000, seed=SEED):
    """One-sided p values for base mean > tuned mean and for base mean < tuned mean."""
    rng = random.Random(seed)
    pooled = list(base) + list(tuned)
    observed = mean_diff(base, tuned)
    ge = le = 0
    for _ in range(n_perm):
        rng.shuffle(pooled)
        d = mean_diff(pooled[:len(base)], pooled[len(base):])
        ge += d >= observed - 1e-12
        le += d <= observed + 1e-12
    return (ge + 1) / (n_perm + 1), (le + 1) / (n_perm + 1)


def bootstrap_ci(base, tuned, n_boot=10000, seed=SEED, level=0.95):
    rng = random.Random(seed)
    diffs = sorted(
        mean_diff([rng.choice(base) for _ in base], [rng.choice(tuned) for _ in tuned]) for _ in range(n_boot)
    )
    lo = diffs[int((1 - level) / 2 * n_boot)]
    hi = diffs[int((1 + level) / 2 * n_boot) - 1]
    return lo, hi


def _ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def spearman(xs, ys):
    rx, ry = _ranks(xs), _ranks(ys)
    return statistics.correlation(rx, ry)


def kendall_tau(xs, ys):
    conc = disc = 0
    for i, j in itertools.combinations(range(len(xs)), 2):
        s = (xs[i] - xs[j]) * (ys[i] - ys[j])
        conc += s > 0
        disc += s < 0
    return (conc - disc) / (conc + disc) if conc + disc else None


def pairwise_swaps(xs, ys):
    return sum((xs[i] - xs[j]) * (ys[i] - ys[j]) < 0 for i, j in itertools.combinations(range(len(xs)), 2))


def verdict(diff, p_greater, p_less, ci, target=0.8, tie_margin=0.4, alpha=0.05):
    if diff >= target and p_greater < alpha:
        return "supported"
    if diff <= -target and p_less < alpha:
        return "reversed"
    if -tie_margin <= ci[0] and ci[1] <= tie_margin:
        return "tie"
    return "inconclusive"
