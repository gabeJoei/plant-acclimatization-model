#pragma once
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// Replace with your Mac's local IP (`ipconfig getifaddr en0`)
const char* SERVER_URL   = "http://192.168.1.11:8000/sync";
const char* PLANT_ID     = "esp32_plant_01";
const char* CONDITION_TAG = "indoor_shade"; // Update when switching collection phases

struct QueuedReading {
  String timestamp;
  float features[8];
  int tier1Prediction;
};

// Holds up to 20 readings in RAM if Wi-Fi or the laptop server temporarily drops
const int QUEUE_CAPACITY = 20;
QueuedReading syncQueue[QUEUE_CAPACITY];
int queueCount = 0;

// Add a completed time-step feature vector to the RAM queue
void enqueueReading(const String& timestamp, const float features[8], int tier1Pred = -1) {
  if (queueCount >= QUEUE_CAPACITY) {
    // Drop the oldest queued item (shift left) so newest readings are never lost
    for (int i = 1; i < QUEUE_CAPACITY; i++) {
      syncQueue[i - 1] = syncQueue[i];
    }
    queueCount = QUEUE_CAPACITY - 1;
  }

  syncQueue[queueCount].timestamp = timestamp;
  memcpy(syncQueue[queueCount].features, features, sizeof(float) * 8);
  syncQueue[queueCount].tier1Prediction = tier1Pred;
  queueCount++;
}

// Sends one flat JSON record 
bool postSingleRecord(const QueuedReading& item) {
  if (WiFi.status() != WL_CONNECTED) return false;

  HTTPClient http;
  http.begin(SERVER_URL);
  http.addHeader("Content-Type", "application/json");
  http.setTimeout(5000); // 5-second timeout so network stalls never freeze sensor polling

  JsonDocument doc;
  doc["timestamp"] = item.timestamp;
  doc["plant_id"] = PLANT_ID;
  doc["condition_tag"] = CONDITION_TAG;
  doc["tier1_prediction"] = item.tier1Prediction;

  doc["temperature"] = item.features[0];
  doc["humidity"] = item.features[1];
  doc["light_intensity"] = item.features[2];
  doc["vpd"] = item.features[3];
  doc["temperature_rate_of_change_deltas"] = item.features[4];
  doc["humidity_rate_of_change_deltas"] = item.features[5];
  doc["light_intensity_rate_of_change_deltas"] = item.features[6];
  doc["vpd_rate_of_change_deltas"] = item.features[7];

  String jsonBody;
  serializeJson(doc, jsonBody);

  unsigned long syncStartMs = millis();
  int httpCode = http.POST(jsonBody);
  unsigned long syncLatencyMs = millis() - syncStartMs;

  if (httpCode == 200) {
  String response = http.getString();
  Serial.printf("Tier 2 Response (%lu ms): %s\n", syncLatencyMs, response.c_str());
  } else {
    Serial.printf("Sync failed (HTTP %d, %lu ms): %s\n", httpCode, syncLatencyMs, http.getString().c_str());
  }

  http.end();
  return (httpCode == 200);
}

// Flushes all queued readings to FastAPI; keeps unsent items if a request fails
void flushSyncQueue() {
  if (queueCount == 0) return;

  int sentCount = 0;
  while (sentCount < queueCount) {
    if (postSingleRecord(syncQueue[sentCount])) {
      sentCount++;
    } else {
      break; // Stop early if server is unreachable; retry remaining items next cycle
    }
  }

  // Remove successfully sent items from the front of the queue
  if (sentCount > 0) {
    int remaining = queueCount - sentCount;
    for (int i = 0; i < remaining; i++) {
      syncQueue[i] = syncQueue[sentCount + i];
    }
    queueCount = remaining;
    Serial.printf("Flushed %d record(s) to Tier 2. Remaining in queue: %d\n", sentCount, queueCount);
  }
}