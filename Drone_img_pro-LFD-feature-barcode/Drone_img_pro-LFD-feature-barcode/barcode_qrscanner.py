import cv2
from pyzbar.pyzbar import decode, ZBarSymbol
import datetime

def decode_barcodes(frame):
    barcodes = decode(frame, symbols=[
        ZBarSymbol.QRCODE,
        ZBarSymbol.EAN13,
        ZBarSymbol.EAN8,
        ZBarSymbol.CODE128,
        ZBarSymbol.CODE39,
        ZBarSymbol.UPCA,
        ZBarSymbol.UPCE
    ])
    return barcodes


def draw_barcodes(frame, barcodes):
    """
    Draw bounding boxes and barcode data on the frame.
    """
    for barcode in barcodes:
        (x, y, w, h) = barcode.rect
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        barcode_data = barcode.data.decode('utf-8', errors='replace')
        barcode_type = barcode.type
        # Annotate the frame above detected barcode
        text = f"{barcode_type}: {barcode_data}"
        cv2.putText(
            frame, text, (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2
        )
    return frame

def save_barcode_info(barcode_data, barcode_type, file_path="barcodes_detected.txt"):
    """
    Appends decoded barcode info and timestamp to a text file.
    """
    with open(file_path, "a") as f:
        time_stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"{time_stamp} - {barcode_type}: {barcode_data}\n")

def main():
    cap = cv2.VideoCapture(0)  # Default camera
    detected_barcodes = set()  # For duplicate filtering

    print("Starting barcode/QR code scanner. Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame.")
            break

        barcodes = decode_barcodes(frame)
        frame = draw_barcodes(frame, barcodes)

        # Save unique barcode info
        for barcode in barcodes:
            barcode_data = barcode.data.decode('utf-8', errors='replace')
            barcode_type = barcode.type
            if barcode_data not in detected_barcodes:
                save_barcode_info(barcode_data, barcode_type)
                print(f"Detected {barcode_type}: {barcode_data}")
                detected_barcodes.add(barcode_data)

        cv2.imshow("Barcode/QR Code Scanner", frame)
        # Exit on 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Exiting scanner.")

if __name__ == "__main__":
    main()
