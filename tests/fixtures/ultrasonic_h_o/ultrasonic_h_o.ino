#include <MPython.h>
#include <DFRobot_URM10.h>

DFRobot_URM10 ultrasonic;

void setup() {
  Serial.begin(115200);
}

void loop() {
  float distanceCm = ultrasonic.getDistanceCM(P_H, P_O);
  if (distanceCm > 0.0f) {
    Serial.printf("distance=%.1f cm\n", distanceCm);
  } else {
    Serial.println("ultrasonic timeout or wiring error");
  }
  delay(100);
}
