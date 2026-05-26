// ======================================================
// 🧠 EYE CONTROLLED SMART WHEELCHAIR SYSTEM
// ======================================================
//
// FEATURES:
// ✅ Forward
// ✅ Backward
// ✅ Left
// ✅ Right
// ✅ Stop
// ✅ Bulb ON/OFF
// ✅ Emergency Alert
// ✅ Water Alert
// ✅ Help Alert
//
// ESP32:
//   → Motors
//   → Relay Bulb
//
// Arduino UNO:
//   → Buzzer System
//
// ======================================================


// ======================================================
// 🔧 MOTOR PINS
// ======================================================
#define IN1 14
#define IN2 27
#define IN3 26
#define IN4 25


// ======================================================
// 💡 RELAY PIN
// ======================================================
#define RELAY 33


// ======================================================
// 🔔 BUZZER PIN
// ======================================================
#define BUZZER 21


// ======================================================
// VARIABLES
// ======================================================
String command = "";

bool emergencyMode = false;


// ======================================================
// SETUP
// ======================================================
void setup() {

  Serial.begin(9600);

  // MOTOR PINS
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  // RELAY
  pinMode(RELAY, OUTPUT);

  // BUZZER
  pinMode(BUZZER, OUTPUT);

  stopMotors();

  // Relay OFF initially
  digitalWrite(RELAY, LOW);

  // Buzzer OFF initially
  digitalWrite(BUZZER, LOW);

  Serial.println("================================");
  Serial.println(" EYE CONTROL SYSTEM READY ");
  Serial.println("================================");
}


// ======================================================
// MAIN LOOP
// ======================================================
void loop() {

  // 🚨 EMERGENCY MODE
  if (emergencyMode) {

    emergencyAlert();

    // ONLY ALERT_OFF should work
    if (Serial.available()) {

      command = Serial.readStringUntil('\n');
      command.trim();

      Serial.print("Received: ");
      Serial.println(command);

      if (command == "ALERT_OFF") {

        emergencyMode = false;

        digitalWrite(BUZZER, LOW);

        Serial.println("Emergency Alert Stopped");
      }
    }

    return;
  }


  // ====================================================
  // NORMAL COMMANDS
  // ====================================================
  if (Serial.available()) {

    command = Serial.readStringUntil('\n');
    command.trim();

    Serial.print("Received: ");
    Serial.println(command);


    // ==================================================
    // 🚗 MOVEMENT
    // ==================================================

    if (command == "F") {

      forward();
    }

    else if (command == "B") {

      backward();
    }

    else if (command == "L") {

      left();
    }

    else if (command == "R") {

      right();
    }

    else if (command == "S") {

      stopMotors();
    }


    // ==================================================
    // 💡 BULB
    // ==================================================

    else if (command == "ON") {

      bulbOn();
    }

    else if (command == "OFF") {

      bulbOff();
    }


    // ==================================================
    // 🚨 ALERTS
    // ==================================================

    else if (command == "ALERT") {

      emergencyMode = true;

      stopMotors();

      Serial.println("Emergency Alert Activated");
    }

    else if (command == "WATER") {

      waterAlert();
    }

    else if (command == "HELP") {

      helpAlert();
    }

    else {

      Serial.println("Invalid Command");
    }
  }
}


// ======================================================
// 🚗 MOTOR FUNCTIONS
// ======================================================


// ✅ BOTH MOTORS FORWARD
void forward() {

  Serial.println("Moving Forward");

  // Motor 1
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);

  // Motor 2
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}


// ✅ BOTH MOTORS BACKWARD
void backward() {

  Serial.println("Moving Backward");

  // Motor 1
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);

  // Motor 2
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}


// ✅ ONLY MOTOR 2 RUNS (LEFT TURN)
void left() {

  Serial.println("Turning Left");

  // Motor 1 STOP
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);

  // Motor 2 FORWARD
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}


// ✅ ONLY MOTOR 1 RUNS (RIGHT TURN)
void right() {

  Serial.println("Turning Right");

  // Motor 1 FORWARD
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);

  // Motor 2 STOP
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}


// ✅ STOP ALL
void stopMotors() {

  Serial.println("Stopping Motors");

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);

  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}



// ======================================================
// 💡 BULB FUNCTIONS
// ======================================================

void bulbOn() {

  Serial.println("Bulb ON");

  digitalWrite(RELAY, HIGH);
}


void bulbOff() {

  Serial.println("Bulb OFF");

  digitalWrite(RELAY, LOW);
}



// ======================================================
// 🚨 EMERGENCY ALERT
// ======================================================

void emergencyAlert() {

  digitalWrite(BUZZER, HIGH);
  delay(300);

  digitalWrite(BUZZER, LOW);
  delay(100);
}



// ======================================================
// 💧 WATER ALERT
// ======================================================

void waterAlert() {

  Serial.println("Water Alert");

  for (int i = 0; i < 2; i++) {

    digitalWrite(BUZZER, HIGH);
    delay(150);

    digitalWrite(BUZZER, LOW);
    delay(150);
  }
}



// ======================================================
// 🆘 HELP ALERT
// ======================================================

void helpAlert() {

  Serial.println("Help Alert");

  digitalWrite(BUZZER, HIGH);
  delay(800);

  digitalWrite(BUZZER, LOW);
  delay(300);

  digitalWrite(BUZZER, HIGH);
  delay(800);

  digitalWrite(BUZZER, LOW);
}