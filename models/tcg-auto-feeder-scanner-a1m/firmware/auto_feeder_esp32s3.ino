#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

// =============================================================================
// Minimal 1-Servo TCG Auto-Feeder Firmware (Mault Electronics Subset)
// Hardware:
//   - ESP32-S3-WROOM-1 (USB-C Serial @ 115200 baud)
//   - PCA9685 16ch I2C PWM Driver (SDA=GPIO8, SCL=GPIO9, 50Hz)
//     * External 6V 3A PSU -> PCA9685 V+ / GND (NEVER power servo from ESP32!)
//     * Common GND between External 6V PSU, PCA9685, and ESP32-S3
//   - 1x 360-deg Continuous Servo (MG90S 360 / FS90R) -> PCA9685 Channel 0
//   - 1x FC-51 / TCRT5000 IR Obstacle Sensor -> VCC=3.3V ONLY!, GND=GND, OUT=GPIO4
//
// Serial Commands (newline-terminated):
//   NEXT        -> Feed exactly 1 card, stop on trailing edge, emit card_ready JSON
//   STOP        -> Immediate stop & disable auto-loop
//   NUDGE       -> Brief 120ms forward jog
//   REV         -> Brief 300ms reverse pulse (unjam)
//   AUTO_ON     -> Standalone test loop (feed 1 card every 1500ms)
//   AUTO_OFF    -> Disable standalone test loop
//   SPEED <us>  -> Set forward pulse width in us (default 1720; swap <1500 to reverse dir)
//   STATUS      -> Print current sensor state & config JSON
// =============================================================================

constexpr int PIN_I2C_SDA = 8;
constexpr int PIN_I2C_SCL = 9;
constexpr int PIN_IR_SENSOR = 4;
constexpr bool IR_ACTIVE_LOW = true;

constexpr uint8_t SERVO_CH = 0;
constexpr float SERVO_FREQ_HZ = 50.0f;

int feedPulseUs = 1720;
int reversePulseUs = 1280;
constexpr int DEBOUNCE_ENTER_MS = 20;
constexpr int DEBOUNCE_EXIT_MS = 25;
constexpr int SETTLE_MS = 320;
constexpr unsigned long EMPTY_TIMEOUT_MS = 2500;
constexpr unsigned long JAM_TIMEOUT_MS = 2200;
constexpr unsigned long AUTO_INTERVAL_MS = 1500;

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);

enum class State {
  IDLE,
  FEED_WAIT_ENTER,
  FEED_WAIT_EXIT,
  SETTLING
};

State state = State::IDLE;
unsigned long stateStartMs = 0;
unsigned long debounceStartMs = 0;
unsigned long lastAutoTriggerMs = 0;
uint32_t cardSeq = 0;
bool autoLoop = false;
String cmdBuf;

bool isCardDetected() {
  int raw = digitalRead(PIN_IR_SENSOR);
  return IR_ACTIVE_LOW ? (raw == LOW) : (raw == HIGH);
}

void setServoPulseUs(int us) {
  uint16_t ticks = static_cast<uint16_t>((us * 4096.0f) / (1000000.0f / SERVO_FREQ_HZ));
  pwm.setPWM(SERVO_CH, 0, ticks);
}

void stopServo() {
  pwm.setPWM(SERVO_CH, 0, 0);
}

void startFeed() {
  if (state != State::IDLE) return;
  state = State::FEED_WAIT_ENTER;
  stateStartMs = millis();
  debounceStartMs = 0;
  setServoPulseUs(feedPulseUs);
}

void emitStatus() {
  Serial.print("{\"event\":\"status\",\"card_over_ir\":");
  Serial.print(isCardDetected() ? "true" : "false");
  Serial.print(",\"seq\":");
  Serial.print(cardSeq);
  Serial.print(",\"feed_us\":");
  Serial.print(feedPulseUs);
  Serial.print(",\"auto\":");
  Serial.print(autoLoop ? "true" : "false");
  Serial.println("}");
}

void handleCommand(String line) {
  line.trim();
  line.toUpperCase();
  if (line.length() == 0) return;

  if (line == "NEXT") {
    startFeed();
  } else if (line == "STOP") {
    autoLoop = false;
    stopServo();
    state = State::IDLE;
    Serial.println("{\"event\":\"stopped\"}");
  } else if (line == "NUDGE") {
    setServoPulseUs(feedPulseUs);
    delay(120);
    stopServo();
    Serial.println("{\"event\":\"nudged\"}");
  } else if (line == "REV") {
    setServoPulseUs(reversePulseUs);
    delay(300);
    stopServo();
    Serial.println("{\"event\":\"reversed\"}");
  } else if (line == "AUTO_ON") {
    autoLoop = true;
    lastAutoTriggerMs = 0;
    Serial.println("{\"event\":\"auto_enabled\"}");
  } else if (line == "AUTO_OFF") {
    autoLoop = false;
    Serial.println("{\"event\":\"auto_disabled\"}");
  } else if (line.startsWith("SPEED ")) {
    int val = line.substring(6).toInt();
    if (val >= 1000 && val <= 2000 && val != 1500) {
      feedPulseUs = val;
      reversePulseUs = 3000 - val;
      emitStatus();
    } else {
      Serial.println("{\"event\":\"error\",\"msg\":\"SPEED must be 1000..2000 (not 1500)\"}");
    }
  } else if (line == "STATUS") {
    emitStatus();
  } else {
    Serial.println("{\"event\":\"unknown_command\"}");
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_IR_SENSOR, INPUT_PULLUP);

  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  pwm.begin();
  pwm.setOscillatorFrequency(27000000);
  pwm.setPWMFreq(SERVO_FREQ_HZ);
  stopServo();

  delay(200);
  Serial.println("{\"event\":\"boot\",\"firmware\":\"niji_auto_feeder_1servo_v1\"}");
  emitStatus();
}

void loop() {
  while (Serial.available()) {
    char c = static_cast<char>(Serial.read());
    if (c == '\n' || c == '\r') {
      if (cmdBuf.length() > 0) {
        handleCommand(cmdBuf);
        cmdBuf = "";
      }
    } else if (cmdBuf.length() < 64) {
      cmdBuf += c;
    }
  }

  unsigned long now = millis();
  bool detected = isCardDetected();

  switch (state) {
    case State::IDLE:
      if (autoLoop && (lastAutoTriggerMs == 0 || now - lastAutoTriggerMs >= AUTO_INTERVAL_MS)) {
        lastAutoTriggerMs = now;
        startFeed();
      }
      break;

    case State::FEED_WAIT_ENTER:
      if (detected) {
        if (debounceStartMs == 0) debounceStartMs = now;
        if (now - debounceStartMs >= DEBOUNCE_ENTER_MS) {
          state = State::FEED_WAIT_EXIT;
          stateStartMs = now;
          debounceStartMs = 0;
        }
      } else {
        debounceStartMs = 0;
        if (now - stateStartMs >= EMPTY_TIMEOUT_MS) {
          stopServo();
          autoLoop = false;
          state = State::IDLE;
          Serial.println("{\"event\":\"hopper_empty\"}");
        }
      }
      break;

    case State::FEED_WAIT_EXIT:
      if (!detected) {
        if (debounceStartMs == 0) debounceStartMs = now;
        if (now - debounceStartMs >= DEBOUNCE_EXIT_MS) {
          stopServo();
          state = State::SETTLING;
          stateStartMs = now;
          debounceStartMs = 0;
        }
      } else {
        debounceStartMs = 0;
        if (now - stateStartMs >= JAM_TIMEOUT_MS) {
          stopServo();
          autoLoop = false;
          state = State::IDLE;
          Serial.println("{\"event\":\"jam_detected\"}");
        }
      }
      break;

    case State::SETTLING:
      if (now - stateStartMs >= SETTLE_MS) {
        cardSeq++;
        state = State::IDLE;
        lastAutoTriggerMs = now;
        Serial.print("{\"event\":\"card_ready\",\"seq\":");
        Serial.print(cardSeq);
        Serial.println("}");
      }
      break;
  }
}
