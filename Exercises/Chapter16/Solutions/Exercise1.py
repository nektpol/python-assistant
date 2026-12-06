"""Exercise 16.1: smooth a scalar feature using elapsed time."""

from math import expm1, isfinite


class Smoother:
    def __init__(self, tau: float = .12, max_gap: float = .25) -> None:
        if not (isfinite(tau) and tau > 0 and isfinite(max_gap) and max_gap > 0):
            raise ValueError("Tau and maximum gap must be finite and positive.")
        self.tau, self.max_gap = tau, max_gap
        self.last = self.value = None

    def update(self, seconds: float, measured: float | None) -> float | None:
        if measured is None:
            self.last = self.value = None
            return None
        if not (isfinite(seconds) and isfinite(measured)):
            raise ValueError("Use finite observations and timestamps.")
        if self.last is None or seconds - self.last > self.max_gap:
            self.value = measured
        else:
            dt = seconds - self.last
            if dt <= 0:
                raise ValueError("Timestamps must increase.")
            # expm1 preserves precision when dt/tau is very small.
            alpha = -expm1(-dt / self.tau)
            self.value += alpha * (measured - self.value)
        self.last = seconds
        return self.value


def main() -> None:
    ema = Smoother()
    assert ema.update(0, 0.) == 0.
    print(f"Small step response: {ema.update(.04, 1.):.3f}")
    assert ema.update(.08, None) is None
    assert ema.update(.12, 4.) == 4.
    assert ema.update(.70, 5.) == 5.


if __name__ == "__main__":
    main()
