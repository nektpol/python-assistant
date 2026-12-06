class DebugContext:
    def __init__(self, name: str):
        # Accept a name through its constructor
        self.name = name

    def __enter__(self):
        # Print the name when entering
        print(f"[ENTER] {self.name}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # Print exception information when an exception occurs
        if exc_type is not None:
            print(f"[ERROR in {self.name}] {exc_type.__name__}: {exc_val}")

        # Print the name when exiting
        print(f"[EXIT]  {self.name}")

        # Ensure exceptions are not suppressed
        return False


# --- Testing the context manager ---

# 1. Normal execution
with DebugContext("Database Sync"):
    print("  Syncing records...")

print("-" * 30)

# 2. Execution with an exception
try:
    with DebugContext("File Upload"):
        print("  Starting upload...")
        raise ConnectionError("Lost network connection")
except ConnectionError:
    print("Caught the propagated ConnectionError outside the block!")
