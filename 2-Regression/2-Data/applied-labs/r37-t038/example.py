"""R37-T038: MAE and RMSE for paired real-valued observations and predictions.

Local, deterministic, standard library only. All data is FICTIONAL, hand-written
(simulation): no model is trained and no data is downloaded.

Residual for pair i: truth[i] - prediction[i].
  MAE  = mean(|residual|)
  RMSE = sqrt(mean(residual ** 2))
Both are in the SAME UNITS as the values being compared. RMSE >= MAE, and RMSE
grows faster when a few residuals are large.

Documented invalid / missing-data policy (nothing is silently repaired):
  - inputs must be a list or tuple             -> MetricInputError
  - lengths differ                             -> MetricInputError
  - empty input (0 pairs; mean of nothing)     -> MetricInputError
  - a value is None, not a real number, bool,
    NaN or infinite                            -> MetricInputError naming the
                                                  position, e.g. "prediction[1]"
MetricInputError is a ValueError. The functions keep no state, so the next valid
call works normally (recovery). Skipping bad pairs is NOT done automatically:
it would change the denominator without telling the caller.
"""
import math
import numbers


class MetricInputError(ValueError):
    """Raised for input the metrics are not defined for."""


def _validate(truth, prediction):
    for name, seq in (("truth", truth), ("prediction", prediction)):
        if not isinstance(seq, (list, tuple)):
            raise MetricInputError(
                f"{name} must be a list or tuple, got {type(seq).__name__}")
    if len(truth) != len(prediction):
        raise MetricInputError(
            f"length mismatch: truth has {len(truth)} values, "
            f"prediction has {len(prediction)}")
    if len(truth) == 0:
        raise MetricInputError(
            "empty input: need at least one (truth, prediction) pair")
    for name, seq in (("truth", truth), ("prediction", prediction)):
        for i, v in enumerate(seq):
            if v is None:
                raise MetricInputError(f"{name}[{i}] is missing (None)")
            if isinstance(v, bool) or not isinstance(v, numbers.Real):
                raise MetricInputError(
                    f"{name}[{i}] is not a real number: {v!r}")
            if not math.isfinite(v):
                raise MetricInputError(f"{name}[{i}] is not finite: {v!r}")


def _residuals(truth, prediction):
    _validate(truth, prediction)
    return [t - p for t, p in zip(truth, prediction)]


def mae(truth, prediction):
    diffs = _residuals(truth, prediction)
    return sum(abs(d) for d in diffs) / len(diffs)


def rmse(truth, prediction):
    diffs = _residuals(truth, prediction)
    return math.sqrt(sum(d * d for d in diffs) / len(diffs))


def evaluate(truth, prediction):
    return {"mae": mae(truth, prediction), "rmse": rmse(truth, prediction)}


def format_result(truth, prediction):
    try:
        r = evaluate(truth, prediction)
    except MetricInputError as e:
        return f"ERROR {e}"
    return f"MAE={r['mae']:.6f} RMSE={r['rmse']:.6f}"


# FICTIONAL fixture (simulation). The last case repeats the first valid input
# AFTER the failures, to show recovery.
CASES = [
    ("valid", [1, 2, 3], [1, 3, 2]),
    ("identical", [1, 2, 3], [1, 2, 3]),
    ("length_mismatch", [1, 2, 3], [1, 2]),
    ("missing_value", [1, 2, 3], [1, None, 3]),
    ("empty", [], []),
    ("recovered", [1, 2, 3], [1, 3, 2]),
]


def main():
    for name, truth, prediction in CASES:
        print(f"{name}: {format_result(truth, prediction)}")


if __name__ == "__main__":
    main()
