#include <DHT.h>
#include <WiFi.h>
#include "time.h"
#include "sensors.h"
#include "config.h"

#define LDR_PIN 34

// NTP settings (configured for Philippine Standard Time: UTC+8 = 28800 seconds)
const char* NTP_SERVER      = "pool.ntp.org";
const long  GMT_OFFSET_SEC  = 28800; // 8 hours * 3600 seconds
const int   DAYLIGHT_OFFSET = 0;     // No Daylight Saving Time

String getFormattedTimestamp();

void setup() {
  Serial.begin(115200);
  delay(2000); // Give DHT11 2 secs to stabilize after power-on
  dht11.begin();

  // Connect to Wi-Fi (NTP requires internet access)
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
  // put your main code here, to run repeatedly:
  double lux = readLuxLDR(LDR_PIN);
  double tempC = readTempDHT();
  double humidity = readHumiDHT();

  String readableTime = getFormattedTimestamp();

  if (isnan(tempC) || isnan(humidity)) {
    Serial.println("Warning: Failed to read from DHT11 sensor!");
  } else {
    printReadings(readableTime, lux, tempC, humidity);
  }

  delay(2500); // interval between DHT11 polls
}

// Returns ISO-8601 string e.g. "2026-12-07 00:56:12" 
String getFormattedTimestamp() {
  struct tm timeinfo;
  if (!getLocalTime(&timeinfo)) {
    return "1970-01-01 00:00:00";
  }
  char timeStr[25];
  strftime(timeStr, sizeof(timeStr), "%Y-%m-%d %H:%M:%S", &timeinfo);
  return String(timeStr);
}