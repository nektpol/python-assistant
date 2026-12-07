import cv2
from jarvis.camera import CameraCapture

try:
    with CameraCapture(0) as capture:
        print("Camera opened:", capture.isOpened())

        success, frame = capture.read()
        if success:
            print(f"Shape: {frame.shape}")
            print(f"Type: {frame.dtype}")
            print(f"Size: {frame.nbytes}")

        while True:
            success, frame = capture.read() 

            if not success:
                break

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
            
            frame = cv2.flip(frame, 1)
            cv2.imshow("Camera Feed", frame)

except (RuntimeError, ValueError) as error:
    print(f"Caught exception outside block: {error}")
                
finally:
    cv2.destroyAllWindows()