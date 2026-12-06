#pragma once
#include <math.h>
#include <DHT.h>

#define DHT_PIN 4
#define DHT_TYPE DHT11

const float FIXED_RESISTOR_OHMS = 10000.0; // 10k resistor on LDR modules

DHT dht11(DHT_PIN, DHT_TYPE);

double percentageToLux(double pct) {
  // clamp to avoid division by zero at 0% or 100%
  if (pct < 0.1) pct = 0.1;
  if (pct > 99.9) pct = 99.9;

  double vRatio = pct / 100.0;
  double rLdr = FIXED_RESISTOR_OHMS * ((1.0 - vRatio) / vRatio);

  // Standard GL5528 power-law approximation (R_10lux = 15k, gamma = 0.7)
  double lux = 10.0 * pow((15000.0 / rLdr), (1.0 / 0.7));
  return lux;
}

double readLuxLDR(int ldrPin) {
  int rawValue = analogRead(ldrPin);
  double percentage = (rawValue / 4095.0) * 100.0;
  return percentageToLux(percentage);
}

double readTempDHT() {
  return dht11.readTemperature(); // returns Celsius
}

double readHumiDHT() {
  return dht11.readHumidity();    // returns Relative Humidity (%)
}

void printReadings(String timestamp, double lux, double tempC, double humi) {
  Serial.print(timestamp);
  Serial.print(" | ");
  Serial.print(lux);
  Serial.print(" | ");
  Serial.print(tempC);
  Serial.print(" | ");
  Serial.print(humi);
  Serial.println("");
}