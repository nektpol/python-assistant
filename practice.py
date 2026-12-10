from io import StringIO

stream = StringIO("")
try:
    if not stream.read():
        raise ValueError("Empty input")
finally:
    print("Closing stream")
    stream.close()