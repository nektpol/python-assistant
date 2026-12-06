import cv2
import numpy as np

# 1. Create a 1D ramp from 0 to 255
ramp = np.arange(256, dtype=np.uint8)

# 2. Initialize a black 256 × 256 color image (BGR format)
img = np.zeros((256, 256, 3), dtype=np.uint8)

# 3. Assign channels using NumPy broadcasting (no loops needed)
# Blue channel (index 0) remains 0
img[:, :, 1] = ramp[:, np.newaxis]  # Green increases vertically (along rows/Y)
img[:, :, 2] = ramp[np.newaxis, :]  # Red increases horizontally (along columns/X)

# Save the result
cv2.imwrite("gradient.png", img)