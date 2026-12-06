"""Exercise 13.3: summarize expected and predicted labels."""

from collections import Counter

import numpy as np

from .Exercise1 import fixture
from .Exercise2 import classify


def main() -> None:
    # Use one evaluation fixture for each intended label and two ways to get
    # Unknown. An empirical live test needs varied poses and backgrounds.
    examples = [("Open", [fixture(True)] * 4),
                ("Fist", [fixture(False)] * 4),
                ("Point", [fixture(True), *([fixture(False)] * 3)]),
                ("Unknown", [fixture(True)] * 2 + [fixture(False)] * 2),
                ("Unknown", [np.zeros((4, 2))] + [fixture(False)] * 3)]
    counts = Counter((expected, classify(chains)) for expected, chains in examples)
    for (expected, predicted), count in sorted(counts.items()):
        print(f"Expected {expected:7} predicted {predicted:7}: {count}")
    assert all(expected == predicted for expected, predicted in counts)


if __name__ == "__main__":
    main()
