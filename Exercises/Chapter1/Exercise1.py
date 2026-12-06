import cv2
import sys
from Exercises import ExercisesPaths as ep

stringPath = ep.getPathToAsset("JarvisImage.jpg")

if not stringPath :
    raise RuntimeError("Path is not valid")

# Load a local image using OpenCV.
image1 = cv2.imread(stringPath, cv2.IMREAD_COLOR)

# Display the image in a window.
cv2.imshow("Jarvis Image", image1)


# Print its width, height and channel count.
height, width, channels = image1.shape

print(f"Width: {width}")
print(f"Height: {height}")
print(f"Channels: {channels}")

# Underlying pixel data type (e.g., uint8, float32)
print(image1.dtype)

# Total uncompressed memory size in bytes
size_bytes = image1.nbytes
print(f"Size: {size_bytes} bytes ({size_bytes / (1024**2):.2f} MB)")


# calculate the actual array data size.
nbytes_size = image1.nbytes
manual_size = image1.size * image1.itemsize
total_obj_size = sys.getsizeof(image1)

print(f"img.nbytes:            {nbytes_size:,} bytes")
print(f"img.size * itemsize:   {manual_size:,} bytes")
print(f"sys.getsizeof(img):    {total_obj_size:,} bytes")
print(f"Object header overhead: {total_obj_size - nbytes_size} bytes")

# Wait for a key press before closing the window
cv2.waitKey(0)
cv2.destroyAllWindows()