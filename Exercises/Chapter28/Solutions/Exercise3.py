"""Exercise 28.3: bound a stalled child's shutdown."""

import subprocess
import sys


def main() -> None:
    with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)"],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as child:
        try:
            child.communicate(timeout=.15)
        except subprocess.TimeoutExpired:
            # Operate on the Popen object created above. No process search,
            # title match, or process-wide kill command is needed.
            child.terminate()
            try:
                child.communicate(timeout=2)
            except subprocess.TimeoutExpired:
                child.kill()
                child.communicate()
        else:
            raise AssertionError("The controlled child should exceed the timeout.")
        assert child.returncode is not None
        print(f"Timed-out child was collected, exit code {child.returncode}.")


if __name__ == "__main__":
    main()
