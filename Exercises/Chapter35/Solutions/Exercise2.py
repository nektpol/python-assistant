"""Exercise 35.2: round-trip a validated profile through a safe replacement."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

from .Exercise1 import Profile, load_profile


def save_profile(path: Path, profile: Profile) -> None:
    document = {"version": 1, "name": profile.name, "sensitivity": profile.sensitivity,
                "bindings": dict(profile.bindings)}
    load_profile(document)  # Ensure the staged data satisfies the same rules as reads.
    pending = None
    try:
        # Keep the draft in the same directory. Close it before replacing the
        # destination to avoid problems with a still-open handle on Windows.
        with NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as file:
            pending = Path(file.name)
            json.dump(document, file, indent=2)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        os.replace(pending, path)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)


def read_profile(path: Path) -> Profile:
    return load_profile(json.loads(path.read_text(encoding="utf-8")))


def main() -> None:
    with TemporaryDirectory() as directory:
        path = Path(directory) / "profile.json"
        for profile in (Profile("Navigation", 1., (("pinch", "select"),)),
                        Profile("Drawing", .8, (("pinch", "place_point"),))):
            save_profile(path, profile)
            assert read_profile(path) == profile
        assert list(path.parent.iterdir()) == [path]
        print(f"Final profile: {read_profile(path)}")


if __name__ == "__main__":
    main()
