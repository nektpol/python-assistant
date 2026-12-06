"""Exercise 13.2: classify four-finger patterns with an abstention result."""

from .Exercise1 import extended, fixture


LABELS = {(True, True, True, True): "Open", (False, False, False, False): "Fist",
          (True, False, False, False): "Point"}


def classify(chains) -> str:
    # Order is index, middle, ring, pinky. A pattern absent from the table,
    # including one with a None observation, yields Unknown.
    features = tuple(map(extended, chains))
    return LABELS.get(features, "Unknown")


def main() -> None:
    for pattern in (*LABELS, (True, True, False, False)):
        prediction = classify([fixture(value) for value in pattern])
        print(f"{pattern} -> {prediction}")
        assert prediction == LABELS.get(pattern, "Unknown")


if __name__ == "__main__":
    main()
