#include "sensors.h"

#define ldrPin 34

void setup() {
  // put your setup code here, to run once:
  pinMode(ldrPin, INPUT);
  Serial.begin(115200);
}

void loop() {
  // put your main code here, to run repeatedly:
  readLuxLDR(ldrPin);
  delay(1000);
}