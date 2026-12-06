import cv2
import numpy as np

# 1. Load a color photograph (OpenCV loads in BGR order by default)
img = cv2.imread("C:/Jarvis/Exercises/Chapter1/JarvisImage.jpg",)

# 2. Extract the three individual color channels
# Using NumPy slicing (faster than cv2.split):
blue = img[:, :, 0]
green = img[:, :, 1]
red = img[:, :, 2]
# Alternative: blue, green, red = cv2.split(img)

# 3. Display each channel as a separate grayscale image
# Single-channel 2D arrays automatically render as grayscale in imshow
cv2.imshow("Blue Channel (Grayscale)", blue)
cv2.imshow("Green Channel (Grayscale)", green)
cv2.imshow("Red Channel (Grayscale)", red)

# 4. Reconstruct the original image using the separated channels
reconstructed = np.dstack([blue, green, red])
# Alternative: reconstructed = cv2.merge([blue, green, red])
cv2.imshow("Reconstructed Original", reconstructed)

# 5. Swap the red and blue channels (BGR -> RGB) and observe the result
swapped = np.dstack([red, green, blue])
# Fast one-liner alternative: swapped = img[:, :, ::-1]
cv2.imshow("Swapped Red & Blue (Smurf Effect)", swapped)

cv2.waitKey(0)
cv2.destroyAllWindows()