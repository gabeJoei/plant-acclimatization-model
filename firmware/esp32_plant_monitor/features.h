#pragma once
#include <math.h>

// Adjust BUFFER_SIZE based on your delta window:
// At 5-second polls, 12 slots = 1-minute rate-of-change window (12 * 16 bytes = 192 bytes RAM)
#define BUFFER_SIZE 12

struct SensorSample {
  float temp;
  float humi;
  float lux;
  float vpd;
};

// Computes Vapor Pressure Deficit (kPa) from Temp (C) and Relative Humidity (%)
float computeVPD(float tempC, float humiPct) {
  // Saturation Vapor Pressure (SVP) in kPa via Tetens formula
  float svp = 0.61078f * expf((17.27f * tempC) / (tempC + 237.3f));
  // Actual Vapor Pressure (AVP)
  float avp = svp * (humiPct / 100.0f);
  float vpd = svp - avp;
  return (vpd < 0.0f) ? 0.0f : vpd;
}

class CircularFeatureBuffer {
private:
  SensorSample buffer[BUFFER_SIZE];
  int head = 0;   // Next write position (also points to the oldest sample once full)
  int count = 0;  // Number of valid samples stored (0 to BUFFER_SIZE)

public:
  // Push a new reading into the ring buffer
  void push(float temp, float humi, float lux) {
    float vpd = computeVPD(temp, humi);
    buffer[head] = {temp, humi, lux, vpd};
    head = (head + 1) % BUFFER_SIZE;
    if (count < BUFFER_SIZE) {
      count++;
    }
  }

  bool isEmpty() const {
    return count == 0;
  }

  // Returns the most recently pushed sample
  SensorSample newest() const {
    int newestIdx = (head - 1 + BUFFER_SIZE) % BUFFER_SIZE;
    return buffer[newestIdx];
  }

  // Returns the oldest sample currently in the window
  SensorSample oldest() const {
    if (count < BUFFER_SIZE) {
      return buffer[0]; // Buffer not full yet; index 0 is the first sample
    }
    return buffer[head]; // Once full, 'head' wraps around to the oldest entry
  }

  // Populates the exact 8-element feature vector expected by Tier 1 model.h
  void getFeatureVector(float features[8]) const {
    if (count == 0) return;

    SensorSample curr = newest();
    SensorSample prev = oldest();

    features[0] = curr.temp;
    features[1] = curr.humi;
    features[2] = curr.lux;
    features[3] = curr.vpd;
    features[4] = curr.temp - prev.temp; // temperature_rate_of_change_deltas
    features[5] = curr.humi - prev.humi; // humidity_rate_of_change_deltas
    features[6] = curr.lux  - prev.lux;  // light_intensity_rate_of_change_deltas
    features[7] = curr.vpd  - prev.vpd;  // vpd_rate_of_change_deltas
  }
};