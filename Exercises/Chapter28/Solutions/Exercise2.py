"""Exercise 28.2: stop a child through a cooperative message."""

import subprocess
import sys


def main() -> None:
    code = "import sys; message=sys.stdin.readline().strip(); print(message); sys.exit(0 if message=='stop' else 1)"
    with subprocess.Popen([sys.executable, "-u", "-c", code], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as worker:
        assert worker.poll() is None
        # communicate closes stdin after writing, drains both output pipes,
        # and reaps this exact child after its protocol returns.
        try:
            stdout, stderr = worker.communicate("stop\n", timeout=5)
        except subprocess.TimeoutExpired:
            worker.kill()
            worker.communicate()
            raise
        assert worker.returncode == 0 and stdout.strip() == "stop" and not stderr
        print(f"Owned child {worker.pid} exited with {worker.returncode} after: {stdout.strip()}")


if __name__ == "__main__":
    main()
