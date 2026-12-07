#include <DHT.h>
#include <WiFi.h>
#include "time.h"
#include "sensors.h"
#include "features.h"
#include "config.h"

#define LDR_PIN 34

// NTP settings (Philippine Standard Time: UTC+8 = 28800 seconds)
const char* NTP_SERVER      = "pool.ntp.org";
const long  GMT_OFFSET_SEC  = 28800;
const int   DAYLIGHT_OFFSET = 0;

// Poll sensors every 5 seconds (12 samples in buffer = 1-minute delta window)
const unsigned long POLL_INTERVAL_MS = 5000UL;
unsigned long lastPollTime = 0;

CircularFeatureBuffer featureBuffer;
float tier1Features[8];

String getFormattedTimestamp();
void printFeatureVector(const String& timestamp, const float f[8]);

void setup() {
  Serial.begin(115200);
  delay(2000); // Give DHT11 2 secs to stabilize after power-on
  dht11.begin();

  // Connect to Wi-Fi
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWi-Fi connected!");

  // Initialize NTP time sync
  configTime(GMT_OFFSET_SEC, DAYLIGHT_OFFSET, NTP_SERVER);
  Serial.println("Waiting for NTP time sync...");
  
  struct tm timeinfo;
  while (!getLocalTime(&timeinfo)) {
    delay(500);
    Serial.print("*");
  }
  Serial.println("\nTime synced!");
}

void loop() {
  unsigned long now = millis();

  if (now - lastPollTime >= POLL_INTERVAL_MS) {
    lastPollTime = now;

    double lux = readLuxLDR(LDR_PIN);
    double tempC = readTempDHT();
    double humidity = readHumiDHT();

    if (isnan(tempC) || isnan(humidity)) {
      Serial.println("Warning: Failed to read from DHT11 sensor!");
      return;
    }

    // add reading to circular buffer
    featureBuffer.push((float)tempC, (float)humidity, (float)lux);

    // extract the 8 ordered features for Tier 1 inference & Tier 2 JSON sync
    featureBuffer.getFeatureVector(tier1Features);

    // print engineered features to Serial Monitor
    String readableTime = getFormattedTimestamp();
    printFeatureVector(readableTime, tier1Features);

    // TODO: export model.h, call:
    // int predictedClass = predict(tier1Features);
  }
}

void printFeatureVector(const String& timestamp, const float f[8]) {
  Serial.print(timestamp);
  Serial.print(" | T: ");    Serial.print(f[0], 1);
  Serial.print("C | RH: ");  Serial.print(f[1], 1);
  Serial.print("% | Lux: "); Serial.print(f[2], 0);
  Serial.print(" | VPD: ");  Serial.print(f[3], 2);
  Serial.print(" kPa || Deltas -> dT: "); Serial.print(f[4], 2);
  Serial.print(" | dRH: ");  Serial.print(f[5], 2);
  Serial.print(" | dLux: "); Serial.print(f[6], 1);
  Serial.print(" | dVPD: "); Serial.println(f[7], 3);
}

String getFormattedTimestamp() {
  struct tm timeinfo;
  if (!getLocalTime(&timeinfo)) {
    return "1970-01-01 00:00:00";
  }
  char timeStr[25];
  strftime(timeStr, sizeof(timeStr), "%Y-%m-%d %H:%M:%S", &timeinfo);
  return String(timeStr);
}