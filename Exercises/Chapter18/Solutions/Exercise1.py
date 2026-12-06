"""Exercise 18.1: inspect the error trade-off of three score thresholds."""


def errors(records: list[tuple[float, bool]], threshold: float) -> tuple[int, int]:
    # The fixture contains labeled negatives and positives. Evaluate every
    # cutoff against the same records to keep comparisons fair.
    false_positive = sum(score >= threshold and not truth for score, truth in records)
    missed = sum(score < threshold and truth for score, truth in records)
    return false_positive, missed


def main() -> None:
    records = [(.15, False), (.42, False), (.68, False), (.73, True), (.82, True), (.92, True)]
    results = [errors(records, threshold) for threshold in (.5, .7, .85)]
    assert results == [(1, 0), (0, 0), (0, 2)]
    for threshold, (extra, missed) in zip((.5, .7, .85), results):
        print(f"Threshold {threshold:.2f}: {extra} false positives and {missed} misses")


if __name__ == "__main__":
    main()
