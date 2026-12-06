from contextlib import contextmanager
import time


# Reimplement ExecutionTimer using contextlib (no class)
@contextmanager
def execution_timer(label: str = "Block"):
    start_time = time.perf_counter()
    try:
        # Everything before yield runs on __enter__
        yield
    finally:
        # Ensure cleanup occurs even when an exception is raised
        # Everything in finally runs on __exit__
        elapsed = time.perf_counter() - start_time
        print(f"[{label}] Elapsed time: {elapsed:.6f}s")


# --- Testing normal and error execution ---

# 1. Normal execution
with execution_timer("Data Processing"):
    time.sleep(0.1)

print("-" * 30)

# 2. Execution with an exception
try:
    with execution_timer("Failing Task"):
        time.sleep(0.05)
        raise ValueError("Bad input data")
except ValueError as e:
    print(f"Caught error outside block: {e}")
