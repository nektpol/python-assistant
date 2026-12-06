import cv2
import numpy as np

# 1. Create a completely black 512 × 512 color image (3 channels, 8-bit unsigned int)
img = np.zeros((512, 512, 3), dtype=np.uint8)

# 2. Change the pixel at coordinate (x=100, y=200) to white
# Note: NumPy indexes as [row (y), column (x)]
img[200, 100] = [255, 255, 255]

# 3. Create a red 100 × 100 square using array manipulation
# In OpenCV BGR format, Red is [0, 0, 255]
img[50:150, 50:150] = [0, 0, 255]

# 4. Create a green square and a blue square (each 100 × 100)
img[50:150, 200:300] = [0, 255, 0]   # Green in BGR
img[200:300, 200:300] = [255, 0, 0]  # Blue in BGR

# 5. Save the generated image to disk
cv2.imwrite("generated_squares.png", img)