#include <Arduino.h>
#include <RotaryEncoder.h>

// Encoders
RotaryEncoder encoder1(2, 3);
RotaryEncoder encoder2(5, 6);
RotaryEncoder encoder3(8, 9);
RotaryEncoder encoder4(11, 12);

// Encoder button pins
#define ENC1_SW 4
#define ENC2_SW 7
#define ENC3_SW 10
#define ENC4_SW 13

// Potentiometer pins
#define POT1 A0
#define POT2 A1
#define POT3 A2
#define POT4 A3

void readPotentiometers();
void sendPotData();
void readButtons();
void sendButtonData();
void updateEncoders();
bool checkEncoderChange();
bool checkPotChange();
bool checkButtonPress();
void sendEncoderData();

// States
int potVals[4];
int lastPotVals[4];

int encVals[4];
int lastEncVals[4];

bool btnStates[4];
bool lastBtnStates[4];

void setup() {
  Serial.begin(9600);

  pinMode(ENC1_SW, INPUT);
  pinMode(ENC2_SW, INPUT);
  pinMode(ENC3_SW, INPUT);
  pinMode(ENC4_SW, INPUT);

  // Initialize encoder positions
  encVals[0] = lastEncVals[0] = encoder1.getPosition();
  encVals[1] = lastEncVals[1] = encoder2.getPosition();
  encVals[2] = lastEncVals[2] = encoder3.getPosition();
  encVals[3] = lastEncVals[3] = encoder4.getPosition();

  // Initialize pots
  readPotentiometers();
  memcpy(lastPotVals, potVals, sizeof(potVals));

  // Initialize buttons
  readButtons();
  memcpy(lastBtnStates, btnStates, sizeof(btnStates));
}

void loop() {
  updateEncoders();
  if (checkEncoderChange()) sendEncoderData();

  readPotentiometers();
  if (checkPotChange()) sendPotData();

  readButtons();
  if (checkButtonPress()) sendButtonData();

  delay(10);
}


void updateEncoders() {
  encoder1.tick();
  encoder2.tick();
  encoder3.tick();
  encoder4.tick();

  encVals[0] = encoder1.getPosition();
  encVals[1] = encoder2.getPosition();
  encVals[2] = encoder3.getPosition();
  encVals[3] = encoder4.getPosition();
}

bool checkEncoderChange() {
  for (int i = 0; i < 4; i++) {
    if (encVals[i] != lastEncVals[i]) return true;
  }
  return false;
}

void sendEncoderData() {
  Serial.print("E");
  for (int i = 0; i < 4; i++) {
    Serial.print(" ");
    Serial.print(encVals[i]);
    lastEncVals[i] = encVals[i];
  }
  Serial.println();
}

void readPotentiometers() {
  potVals[0] = analogRead(POT1);
  potVals[1] = analogRead(POT2);
  potVals[2] = analogRead(POT3);
  potVals[3] = analogRead(POT4);
}

bool checkPotChange() {
  for (int i = 0; i < 4; i++) {
    if (abs(potVals[i] - lastPotVals[i]) > 3) return true; // threshold
  }
  return false;
}

void sendPotData() {
  Serial.print("P");
  for (int i = 0; i < 4; i++) {
    Serial.print(" ");
    Serial.print(potVals[i]);
    lastPotVals[i] = potVals[i];
  }
  Serial.println();
}

void readButtons() {
  btnStates[0] = digitalRead(ENC1_SW);
  btnStates[1] = digitalRead(ENC2_SW);
  btnStates[2] = digitalRead(ENC3_SW);
  btnStates[3] = digitalRead(ENC4_SW);
}

bool checkButtonPress() {
  for (int i = 0; i < 4; i++) {
    if (btnStates[i] && !lastBtnStates[i]) return true; // rising edge
  }
  return false;
}

void sendButtonData() {
  Serial.print("B");
  for (int i = 0; i < 4; i++) {
    Serial.print(" ");
    Serial.print(btnStates[i] ? 1 : 0);
    lastBtnStates[i] = btnStates[i];
  }
  Serial.println();
}
