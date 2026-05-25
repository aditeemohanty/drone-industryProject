import cv2
from pyzbar.pyzbar import decode, ZBarSymbol

cap = cv2.VideoCapture(0)  # 0 for USB or Pi Camera

if not cap.isOpened():
    print("Camera could not be opened.")
    exit()

print("Starting barcode scanning...")
print("Live preview started. Press 'q' to quit.")

# Tracks QR payloads that were already printed.
seen_qr_data = set()

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame.")
        break

    qr_codes = decode(frame, symbols=[ZBarSymbol.QRCODE])

    # Avoid duplicate detections of the same payload in a single frame.
    unique_in_frame = set()
    for qr_code in qr_codes:
        data = qr_code.data.decode('utf-8', errors='replace').strip()

        if not data or data in unique_in_frame:
            continue

        unique_in_frame.add(data)

        # Draw QR bounding box and decoded text on the frame.
        x, y, w, h = qr_code.rect
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(
            frame,
            data,
            (x, max(20, y - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2,
        )

        if data not in seen_qr_data:
            print(f"Decoded Data: {data}")
            seen_qr_data.add(data)

    cv2.putText(
        frame,
        f"Unique QR scanned: {len(seen_qr_data)}",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 0),
        2,
    )
    cv2.imshow("QR Scanner", frame)

    # Optional: press 'q' to quit if monitor is attached
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
