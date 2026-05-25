import cv2
from pyzbar import pyzbar
from vidstab import VidStab
from datetime import datetime

USE_USB_CAMERA = True

stabilizer = VidStab()

if USE_USB_CAMERA:
    cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
else:
    from picamera2 import Picamera2
    picam2 = Picamera2()
    picam2.configure(picam2.create_preview_configuration(main={"size": (640, 480)}))
    picam2.start()

print("Camera starting. Point it at a QR code. Press 'q' to quit.")

scanned = False

while True:
    if USE_USB_CAMERA:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame from USB camera.")
            break
    else:
        frame = picam2.capture_array()

    # Stabilize the frame
    stabilized_frame = stabilizer.stabilize_frame(
        input_frame=frame, 
        border_type='reflect', 
        smoothing_window=30
    )
    if stabilized_frame is None:
        continue

    if not scanned:
        qr_codes = pyzbar.decode(stabilized_frame)
        for qr_code in qr_codes:
            (x, y, w, h) = qr_code.rect
            qr_data = qr_code.data.decode("utf-8")

            print(f"Data found: {qr_data}")

            # Save QR data to file (append mode)
            with open("scanned_qr.txt", "a") as file:
                file.write(f"{datetime.now()} - {qr_data}\n")

            cv2.rectangle(stabilized_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(stabilized_frame, qr_data, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            scanned = True
            # Visual feedback for 1 second before closing
            cv2.imshow("QR Code Scanner (Stabilized)", stabilized_frame)
            cv2.waitKey(1000)
            break

    cv2.imshow("QR Code Scanner (Stabilized)", stabilized_frame)

    # Quit if 'q' is pressed OR after one scan
    if (cv2.waitKey(1) & 0xFF == ord('q')) or scanned:
        break

print("Closing camera and windows.")
if USE_USB_CAMERA:
    cap.release()
else:
    picam2.stop()

cv2.destroyAllWindows()



#on the rasberry pi4 install these following steps
#pip3 install pyzbar opencv-python vidstab
#sudo apt install libzbar0

