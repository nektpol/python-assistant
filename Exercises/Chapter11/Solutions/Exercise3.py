"""Exercise 11.3: interpret handedness only under a checked input convention."""


def interpret(label: str, score: float, convention: dict[str, str], minimum: float = .85) -> str:
    # The mapping comes from examples labeled by the person performing the
    # test. Changing whether the model sees a mirror requires checking it again.
    if not 0 <= score <= 1 or score < minimum:
        return "Unknown"
    return convention.get(label, "Unknown")


def main() -> None:
    # Synthetic calibration records demonstrate the logic. They do not assert
    # that a particular camera or model will always swap its predictions.
    known_examples = [("Right", "Left"), ("Left", "Right")]
    mapping = dict(known_examples)
    for label, score, expected in [("Left", .96, "Right"), ("Right", .91, "Left"), ("Left", .55, "Unknown")]:
        physical = interpret(label, score, mapping)
        assert physical == expected
        print(f"Reported {label:5} at {score:.2f} -> {physical}")


if __name__ == "__main__":
    main()
