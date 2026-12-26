// Face-tracking camera: Arduino side.
// Reads the horizontal error (in pixels) sent by face_tracker.py and turns
// the pan servo toward the face using proportional control.

#include <Servo.h>

Servo panServo;
int currentAngle = 90;  // start facing forward
int minAngle = 10;      // keep the servo away from its mechanical limits
int maxAngle = 170;
float Kp = 0.01;        // proportional gain: degrees per pixel of error

void setup() {
  Serial.begin(9600);  // must match BAUD_RATE in face_tracker.py
  panServo.attach(9);
  panServo.write(currentAngle);
}

void loop() {
  if (Serial.available() > 0) {
    // One message per line, e.g. "-120\n"
    String data = Serial.readStringUntil('\n');
    int error = data.toInt();

    if (error != 0) {
      // Note: the conversion to int drops the fraction, so errors under
      // 100 px give a step of 0. See "Known limitation" in the README.
      int step = error * Kp;
      currentAngle = currentAngle - step;

      if (currentAngle < minAngle) {
        currentAngle = minAngle;
      } else if (currentAngle > maxAngle) {
        currentAngle = maxAngle;
      }

      panServo.write(currentAngle);
    }
  }
}
