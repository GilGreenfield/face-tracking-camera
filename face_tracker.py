"""Face-tracking camera: PC side.

Detects faces in a webcam stream, picks the dominant (largest) one, and sends
its horizontal distance from the center of the frame to an Arduino over serial.
The Arduino turns the servo that carries the camera.
"""

import time

import cv2
import serial

SERIAL_PORT = '/dev/cu.usbmodem14101'  # change to your Arduino's port (e.g. 'COM3' on Windows)
BAUD_RATE = 9600                       # must match Serial.begin() in the Arduino sketch
CAMERA_INDEX = 1                       # 0 is usually the built-in webcam, 1 the external one
DEADZONE_PIXELS = 50                   # errors smaller than this are treated as "centered"

GREEN = (0, 255, 0)  # BGR
RED = (0, 0, 255)


def calculate_error(center_x, screen_width, deadzone_pixels):
    """Return the signed distance (pixels) from the frame center, or 0 inside the deadzone."""
    screen_center = screen_width / 2
    distance_from_center = center_x - screen_center

    if abs(distance_from_center) <= deadzone_pixels:
        return 0

    return distance_from_center


def main():
    arduino = serial.Serial(port=SERIAL_PORT, baudrate=BAUD_RATE, timeout=1)
    time.sleep(2)  # opening the port resets the Arduino; give it time to boot

    face_classifier = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    video_capture = cv2.VideoCapture(CAMERA_INDEX)
    screen_width = int(video_capture.get(cv2.CAP_PROP_FRAME_WIDTH))

    while True:
        ret, frame = video_capture.read()
        if not ret:
            break

        # Detection runs on a grayscale copy; the color frame is kept for display.
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_classifier.detectMultiScale(gray_frame, scaleFactor=1.1, minNeighbors=8)

        # Follow only the largest face, so the servo doesn't jump between people.
        dominant_face = None
        max_area = 0
        for (x, y, w, h) in faces:
            area = w * h
            if area > max_area:
                max_area = area
                dominant_face = (x, y, w, h)

        # Green box: the tracked face. Red boxes: all the others.
        for (x, y, w, h) in faces:
            color = GREEN if (x, y, w, h) == dominant_face else RED
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 3)

        if dominant_face is not None:
            x, y, w, h = dominant_face
            center_x = x + w / 2
            error = calculate_error(center_x, screen_width, DEADZONE_PIXELS)

            # Protocol: the error as text, one value per line, e.g. "-120\n"
            arduino.write(f"{int(error)}\n".encode('utf-8'))

        cv2.imshow('Face Tracking Video', frame)
        key = cv2.waitKey(1) & 0xFF
        if key in (13, ord('c'), ord('C')):  # 13 = Enter
            break

    video_capture.release()
    cv2.destroyAllWindows()
    arduino.close()


if __name__ == "__main__":
    main()
