# Part 1: Normal execution
with open("example.txt", "w") as file:
    file.write("Testing file lifecycle.")
    # Print whether the file is closed inside the block
    print("Inside block (normal):", file.closed)  # Output: False

# Print whether the file is closed outside the block
print("Outside block (normal):", file.closed)     # Output: True

file_err = None
# Part 2: Deliberately raising an exception
try:
    with open("example.txt", "w") as file_err:
        print("Inside block (before error):", file_err.closed)  # Output: False
        # Deliberately raise an exception inside the block
        raise RuntimeError("Something went wrong!")
except RuntimeError as error:
    print(f"Caught exception: {error}")

# Verify that the file closes even after an exception
print("Outside block (after error):", file_err.closed)          # Output: True
