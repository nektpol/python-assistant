"""Exercise 28.1: pass application arguments as data."""

import json
import subprocess
import sys


def main() -> None:
    argument = "two words & a literal symbol"
    # Use the known interpreter and a fixed argument list. The ampersand
    # is part of the argument rather than a shell control operator.
    reply = subprocess.run([sys.executable, "-c", "import json,sys; print(json.dumps(sys.argv[1:]))", argument],
                           check=True, capture_output=True, text=True, timeout=5)
    assert json.loads(reply.stdout) == [argument]
    print(f"Child received: {reply.stdout.strip()}")


if __name__ == "__main__":
    main()
