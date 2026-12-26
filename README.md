# Face-Tracking Camera

A webcam mounted on a servo that turns to follow a person's face in real time.
Python and OpenCV find the face, and an Arduino moves the camera.

![Demo: the camera turns to follow a face](docs/demo.gif)

*Green box: the face being tracked. Red box: other detected faces.*

## How it works

```
webcam -> Python + OpenCV -> error in pixels -> USB serial -> Arduino -> servo
   ^                                                                       |
   +------------------------ the servo turns the camera -------------------+
```

1. **Detect.** Each frame is converted to grayscale and searched for faces with OpenCV's pre-trained Haar cascade.
2. **Choose.** If there are several faces, only the largest is tracked, so the servo doesn't jump between people.
3. **Measure.** The program computes how far the face is from the center of the frame. Within 50 pixels it counts as centered (a deadzone that reduces servo jitter).
4. **Send.** The error goes to the Arduino as a line of text, for example `-120\n`, at 9600 baud.
5. **Move.** The Arduino changes the servo angle in proportion to the error, limited to 10-170 degrees.

## Hardware

- Arduino Uno
- Servo motor, signal wire on pin 9
- USB webcam mounted on the servo
- Computer running the Python program

## Running it

1. Upload `arduino/face_tracker/face_tracker.ino` to the Arduino.
2. Install the Python packages:
   ```
   pip install -r requirements.txt
   ```
3. In `face_tracker.py`, set `SERIAL_PORT` and `CAMERA_INDEX` for your computer.
4. Run `python face_tracker.py`. Press Enter or C to quit.

## Known limitation

The step is stored as an integer (`int step = error * Kp`, with `Kp = 0.01`), so any error below 100 pixels is cut down to a step of 0. The real deadzone is therefore about 100 pixels, not the 50 set in the Python code. Keeping the angle as a `float` would fix this, but the change has not been tested on the hardware, so the code here is the version that ran in the lab.

## Credits

Built by Gil Greenfield and Shai Katz Knoll in the Hardware Lab course at Tel Aviv University, May 2026. The lab brief specified the face selection and deadzone logic; we implemented it in Python and wrote the Arduino control code. Face detection uses OpenCV's pre-trained model.

References:
- [Face Tracker Using OpenCV and Arduino](https://www.hackster.io/shubhamsantosh99/face-tracker-using-opencv-and-arduino-55412e) (Hackster)
- [OpenCV cascade classifier tutorial](https://docs.opencv.org/4.x/db/d28/tutorial_cascade_classifier.html)
- [Face detection with a webcam](https://www.geeksforgeeks.org/python/face-detection-using-python-and-opencv-with-webcam/) (GeeksforGeeks)

The code was cleaned up after the course: comments translated to English and settings moved to the top of the file.
