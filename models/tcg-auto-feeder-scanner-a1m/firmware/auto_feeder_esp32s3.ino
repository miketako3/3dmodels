// =============================================================================
// Ultra-Simple Sensorless 1-Servo TCG Auto-Feeder Firmware (Zero Libraries!)
// Hardware (ONLY 3 WIRES TOTAL — No IR Sensor, No PCA9685 Needed!):
//   - ESP32-S3-WROOM-1 (USB-C)
//   - 1x 360-deg Continuous Servo (MG90S 360 / FS90R)
//   - 1x External DC 6V 3A PSU:
//       * 6V (+)  -> Servo Red (VCC)   [NEVER power servo from ESP32!]
//       * 6V (-)  -> Servo Brown (GND) + ESP32-S3 GND (Common GND!)
//       * GPIO 4  -> Servo Orange (PWM Signal)
//
// How it works:
//   The eccentric 27T cam + 15T exit roller mechanically paces 1 card per cam
//   revolution with a built-in ~1.2s still window between cards. Simply keep
//   the iPhone camera running and let your app detect settled cards!
//
// Serial Commands (115200 baud, optional — works standalone too!):
//   R         -> Run slow continuous feed (default on boot if AUTO_START=true)
//   S         -> Stop servo immediately (0 PWM, zero buzz/creep)
//   1         -> Single timed pulse (feeds ~1 card then stops)
//   + / -     -> Slightly faster / slower feed speed
//   F         -> Flip rotation direction (clockwise <-> counter-clockwise)
// =============================================================================

constexpr int PIN_SERVO = 4;
constexpr int PWM_FREQ_HZ = 50;
constexpr int PWM_RES_BITS = 14;
constexpr bool AUTO_START = false;

int feedOffsetUs = 140;
int direction = 1;
unsigned long singlePulseMs = 1100;
bool running = false;
unsigned long pulseStopAtMs = 0;

void writeServoUs(int us) {
  if (us <= 0) {
    ledcWrite(PIN_SERVO, 0);
    return;
  }
  uint32_t maxDuty = (1UL << PWM_RES_BITS) - 1;
  uint32_t duty = static_cast<uint32_t>((static_cast<uint64_t>(us) * maxDuty) / 20000ULL);
  ledcWrite(PIN_SERVO, duty);
}

void startRun() {
  running = true;
  pulseStopAtMs = 0;
  int us = 1500 + direction * feedOffsetUs;
  writeServoUs(us);
  Serial.print("{\"state\":\"running\",\"us\":");
  Serial.print(us);
  Serial.println("}");
}

void stopRun() {
  running = false;
  pulseStopAtMs = 0;
  writeServoUs(0);
  Serial.println("{\"state\":\"stopped\"}");
}

void setup() {
  Serial.begin(115200);
  ledcAttach(PIN_SERVO, PWM_FREQ_HZ, PWM_RES_BITS);
  writeServoUs(0);
  delay(200);
  Serial.println("{\"event\":\"boot\",\"mode\":\"sensorless_1servo_v1\"}");
  if (AUTO_START) startRun();
}

void loop() {
  if (pulseStopAtMs > 0 && millis() >= pulseStopAtMs) {
    stopRun();
  }

  while (Serial.available()) {
    char c = toupper(static_cast<char>(Serial.read()));
    if (c == 'R') {
      startRun();
    } else if (c == 'S') {
      stopRun();
    } else if (c == '1') {
      startRun();
      pulseStopAtMs = millis() + singlePulseMs;
    } else if (c == '+') {
      feedOffsetUs = min(450, feedOffsetUs + 20);
      if (running) startRun();
    } else if (c == '-') {
      feedOffsetUs = max(60, feedOffsetUs - 20);
      if (running) startRun();
    } else if (c == 'F') {
      direction = -direction;
      if (running) startRun();
    }
  }
}
