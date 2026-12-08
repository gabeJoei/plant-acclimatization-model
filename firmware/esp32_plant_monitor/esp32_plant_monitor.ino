#include <DHT.h>
#include <WiFi.h>
#include "time.h"
#include "sensors.h"
#include "features.h"
#include "wifi_sync.h"
#include "config.h"
#include "model.h"

#define LDR_PIN 34

// NTP settings (Philippine Standard Time: UTC+8 = 28800 seconds)
const char* NTP_SERVER      = "pool.ntp.org";
const long  GMT_OFFSET_SEC  = 28800;
const int   DAYLIGHT_OFFSET = 0;

// Poll sensors every 5 seconds (12 samples in buffer = 1-minute delta window)
// Timing intervals (non-blocking millis timers)
const unsigned long SAMPLE_INTERVAL_MS = 5000UL;   // Poll sensors every 5 seconds
const unsigned long STEP_INTERVAL_MS   = 15000UL;  // Commit 1 time step every 15s (change to 900000UL for 15-min deployment)
const int FLUSH_EVERY_N_STEPS          = 4;        // Batch-send every 4 time steps (every 1 minute at 15s steps)

unsigned long lastSampleTime = 0;
unsigned long lastStepTime   = 0;
int stepsSinceLastFlush      = 0;

// Running accumulators to average out sensor noise between time steps
double sumTemp = 0.0, sumHumi = 0.0, sumLux = 0.0;
int validSamples = 0;

CircularFeatureBuffer featureBuffer;
float tier1Features[8];

String getFormattedTimestamp();
void printFeatureVector(const String& timestamp, const float f[8]);
void runTier1BenchmarkAndParityTest();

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

  // run benchmarking test
  runTier1BenchmarkAndParityTest();
}

void loop() {
  unsigned long now = millis();

  // samples every 5 seconds
  if (now - lastSampleTime >= SAMPLE_INTERVAL_MS) {
    lastSampleTime = now;

    double lux = readLuxLDR(LDR_PIN);
    double tempC = readTempDHT();
    double humidity = readHumiDHT();

    if (isnan(tempC) || isnan(humidity)) {
      Serial.println("Warning: Failed to read from DHT11 sensor!");
    } else {
      sumTemp += tempC;
      sumHumi += humidity;
      sumLux  += lux;
      validSamples++;
    }
  }

  // Model Time Step (every 15 seconds during collection/demo)
  if (now - lastStepTime >= STEP_INTERVAL_MS) {
    lastStepTime = now;

    if (validSamples == 0) {
      Serial.println("Skipping time step: no valid sensor samples collected.");
      return;
    }

    // Compute clean interval averages and reset accumulators
    float avgTemp = (float)(sumTemp / validSamples);
    float avgHumi = (float)(sumHumi / validSamples);
    float avgLux  = (float)(sumLux  / validSamples);
    sumTemp = sumHumi = sumLux = 0.0;
    validSamples = 0;

    // Update circular buffer & extract the 8 ordered features
    featureBuffer.push(avgTemp, avgHumi, avgLux);
    featureBuffer.getFeatureVector(tier1Features);

    unsigned long infStartUs = micros();
    int tier1Pred = predictStress(tier1Features);
    unsigned long infTimeUs = micros() - infStartUs;

    String readableTime = getFormattedTimestamp();
    printFeatureVector(readableTime, tier1Features);
    Serial.printf("Tier 1 Prediction: %s (class %d) in %lu us\n",
              CLASS_NAMES[tier1Pred], tier1Pred, infTimeUs);

    // Queue reading in RAM
    enqueueReading(readableTime, tier1Features, tier1Pred);
    stepsSinceLastFlush++;

    // 3. Batch Flush to Tier 2 FastAPI Server every N steps
    if (stepsSinceLastFlush >= FLUSH_EVERY_N_STEPS) {
      stepsSinceLastFlush = 0;
      flushSyncQueue();
    }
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

void runTier1BenchmarkAndParityTest() {
  // 5 deterministic test vectors covering all 4 classes in model.h
  const float testVectors[5][8] = {
    {24.0f, 75.0f,  100.0f, 0.74f,  0.00f,  0.0f,   0.0f,  0.00f}, // Expected: 0 (Dormant: vpd<=1.24, lux<=155.3)
    {26.5f, 65.0f, 1200.0f, 1.21f,  0.05f, -0.2f,  10.0f,  0.01f}, // Expected: 3 (Optimal Acclimatization)
    {28.0f, 60.0f, 1500.0f, 1.51f,  0.10f, -0.5f,  15.0f,  0.02f}, // Expected: 2 (Mild Stress: 1.24 < vpd <= 1.79)
    {34.0f, 40.0f, 5000.0f, 3.19f,  1.20f, -5.0f, 300.0f,  0.40f}, // Expected: 1 (High Shock: vpd > 1.79)
    {25.0f, 80.0f,  800.0f, 0.63f, -0.10f,  2.0f, -20.0f, -0.05f}  // Expected: 2 (Mild Stress: vpd<=0.72, dVPD<=-0.032)
  };

  Serial.println("\n--- TIER 1 PARITY TEST VECTORS ---");
  for (int i = 0; i < 5; i++) {
    int pred = predictStress(testVectors[i]);
    Serial.printf("Vector %d -> Class %d (%s)\n", i, pred, CLASS_NAMES[pred]);
  }

  // Benchmark inference latency across 100 predictions
  volatile int sink = 0; // Prevents compiler from optimizing away the benchmark loop
  unsigned long t0 = micros();
  for (int i = 0; i < 100; i++) {
    sink += predictStress(testVectors[i % 5]);
  }
  unsigned long elapsedUs = micros() - t0;
  Serial.printf("Tier 1 Inference Latency (100 runs): total = %lu us | avg = %.2f us/pred\n\n",
                elapsedUs, elapsedUs / 100.0f);
}