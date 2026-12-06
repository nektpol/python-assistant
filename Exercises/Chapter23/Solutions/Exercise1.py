"""Exercise 23.1: stop a bounded FIFO consumer with an end marker."""

from queue import Queue
from threading import Thread


def main() -> None:
    jobs: Queue[int | None] = Queue(maxsize=3)
    completed = []

    def worker() -> None:
        while True:
            job = jobs.get()
            try:
                # None is reserved for EOF and follows all submitted jobs.
                if job is None:
                    return
                completed.append(job * job)
            finally:
                jobs.task_done()

    thread = Thread(target=worker, name="square-worker")
    thread.start()
    for number in range(8):
        jobs.put(number)
    jobs.put(None)
    jobs.join()
    thread.join(timeout=2)
    assert not thread.is_alive() and completed == [x * x for x in range(8)]
    print(f"Ordered results: {completed}")


if __name__ == "__main__":
    main()
