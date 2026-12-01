"""Chronological train/validation/test split fixture.
SIMULATION: small local data only. No real forecasting model is trained."""
from fractions import Fraction


def split_chronological(observations):
    """Direct implementation: sort by time, then cut with integer arithmetic.
    Train = first floor(60% of n), validation = up to floor(80% of n),
    test = the rest. Every test timestamp is later than every train one."""
    obs = list(observations)
    for item in obs:
        if not (isinstance(item, (tuple, list)) and len(item) == 2):
            raise TypeError("each observation must be a (timestamp, value) pair")
    stamps = [t for t, _ in obs]
    if len(set(stamps)) != len(stamps):
        raise ValueError("duplicate timestamps are not allowed")
    ordered = sorted(obs, key=lambda o: o[0])
    n = len(ordered)
    train_end = n * 60 // 100
    val_end = n * 80 // 100
    return {
        "train": ordered[:train_end],
        "validation": ordered[train_end:val_end],
        "test": ordered[val_end:],
    }


def split_by_rank(observations):
    """Independent second approach: walk the sorted data one item at a time
    and decide each item's split from its exact position, using fractions."""
    ordered = sorted(observations, key=lambda o: o[0])
    n = len(ordered)
    out = {"train": [], "validation": [], "test": []}
    for i, obs in enumerate(ordered):
        position = Fraction(i + 1, n)
        if position <= Fraction(3, 5):
            out["train"].append(obs)
        elif position <= Fraction(4, 5):
            out["validation"].append(obs)
        else:
            out["test"].append(obs)
    return out


if __name__ == "__main__":
    data = [(t, "v%d" % t) for t in (7, 3, 10, 1, 5, 9, 2, 8, 4, 6)]
    r = split_chronological(data)
    print({k: [t for t, _ in v] for k, v in r.items()})
