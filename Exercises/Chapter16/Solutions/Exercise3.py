"""Exercise 16.3: compare EMA step response under different sample rates."""

from math import exp, isclose

from .Exercise1 import Smoother


def main() -> None:
    for rate in (20, 80):
        ema = Smoother(tau=.3)
        ema.update(0, 0.)
        # All samples after the origin are a unit step. At .3 seconds the
        # product of the decay terms is exp(-1), independent of cadence.
        for index in range(1, round(.3 * rate) + 1):
            value = ema.update(index / rate, 1.)
        assert isclose(value, 1 - exp(-1), abs_tol=1e-10)
        print(f"{rate} samples/s -> {value:.5f} after one time constant")


if __name__ == "__main__":
    main()
