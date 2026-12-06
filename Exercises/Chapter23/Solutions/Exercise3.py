"""Exercise 23.3: stop a wait cooperatively and propagate a worker error."""

from concurrent.futures import ThreadPoolExecutor
from threading import Event


def worker(stop: Event, ready: Event, fail: bool) -> str:
    if fail:
        raise RuntimeError("synthetic capture failure")
    ready.set()
    # Use an interruptible wait without polling or spinning while idle.
    stop.wait()
    return "stopped"


def main() -> None:
    stop, ready = Event(), Event()
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(worker, stop, ready, False)
        try:
            assert ready.wait(timeout=2)
        finally:
            stop.set()
        assert future.result(timeout=2) == "stopped"
        failure = pool.submit(worker, stop, ready, True)
        try:
            failure.result(timeout=2)
        except RuntimeError as error:
            print(f"Caller observed: {error}")
        else:
            raise AssertionError("Expected the worker error to reach the caller.")


if __name__ == "__main__":
    main()
