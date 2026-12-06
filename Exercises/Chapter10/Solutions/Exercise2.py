"""Exercise 10.2: measure finger bends under a common coordinate scale."""

import numpy as np

from .Exercise1 import joint_angle


def chain_angles(points: np.ndarray) -> list[float | None]:
    # Every consecutive triple forms an angle at the middle landmark. Four
    # landmarks therefore give the two internal bend angles of this chain.
    return [joint_angle(a, joint, b) for a, joint, b in zip(points, points[1:], points[2:])]


def main() -> None:
    straight = np.array([[0., 0.], [1., 0.], [2., 0.], [3., 0.]])
    bent = np.array([[0., 0.], [1., 0.], [1., 1.], [2., 1.]])
    assert chain_angles(straight) == [180, 180]
    assert chain_angles(bent) == [90, 90]

    # A common rotation and scale affect both vectors equally. Translation
    # is canceled by subtraction at the joint.
    rotation = np.array([[0., -1.], [1., 0.]])
    moved = (bent @ rotation.T) * 2.5 + (8., -3.)
    assert np.allclose(chain_angles(bent), chain_angles(moved))
    print(f"Straight: {chain_angles(straight)}; bent: {chain_angles(bent)}; moved bent: {chain_angles(moved)}")


if __name__ == "__main__":
    main()
