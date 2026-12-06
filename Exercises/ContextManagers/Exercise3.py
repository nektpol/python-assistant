import time


class ExecutionTimer:
    def __init__(self, label: str = "Block"):
        self.label = label
        self.start_time = 0.0
        self.elapsed = 0.0

    def __enter__(self):
        # Record the starting time using time.perf_counter()
        self.start_time = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # Calculate the elapsed time when exiting
        self.elapsed = time.perf_counter() - self.start_time
        # Print the execution duration
        print(f"[{self.label}] Elapsed time: {self.elapsed:.6f}s")
        return False


# --- Verify that it works with nested context managers ---

with ExecutionTimer("Total Pipeline"):
    with ExecutionTimer("Step 1: Fetch Data"):
        time.sleep(0.15)

    with ExecutionTimer("Step 2: Process Data"):
        time.sleep(0.25)
