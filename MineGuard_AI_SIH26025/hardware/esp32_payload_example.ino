/*
  MineGuard ESP32 payload example (illustrative only).
  Replace placeholders with a calibrated displacement sensor and secure transport.
  This sketch prints a JSON-like record to Serial; it does not connect to a server.
*/
#include <Arduino.h>

const char* SENSOR_ID = "ESP32-SENSOR-01";

void setup() {
  Serial.begin(115200);
}

void loop() {
  float displacementMm = 2.4; // TODO: replace with actual sensor reading
  Serial.printf("{\"sensor_id\":\"%s\",\"timestamp_ms\":%lu,\"displacement_mm\":%.2f}\n",
                SENSOR_ID, millis(), displacementMm);
  delay(60000);
}
