#include <Arduino.h>
#include <Wire.h>
#include "AS5600.h"

#define BAUDRATE  115200
#define LARGEUR   14
#define HAUTEUR   14

#define TCA_ADDR  0x70
#define CANAL_X   0
#define CANAL_Y   1

AS5600 capteurX;
AS5600 capteurY;

const float RAP_X = 4096.0 * 1219.0 / (202.0 * 360.0);
const float RAP_Y = 4096.0 * 1600.0 / (266.0 * 360.0);
const float PAS_X = 14.0;
const float PAS_Y = 14.0;

const long ORIGINE_X = 0;
const long ORIGINE_Y = 1800;

const int DIR_A = 12, PWM_A = 3,  BRAKE_A = 9;
const int DIR_B = 13, PWM_B = 11, BRAKE_B = 8;
const int SWITCH_X = 2, SWITCH_Y = 4;

const int PWM_MAX = 255;
const int PWM_MIN = 60;
const int SEUIL   = 15;

void tcaSelect(uint8_t canal) {
  Wire.beginTransmission(TCA_ADDR);
  Wire.write(1 << canal);
  Wire.endTransmission();
}

long lireAngleX() { tcaSelect(CANAL_X); return capteurX.getCumulativePosition(); }
long lireAngleY() { tcaSelect(CANAL_Y); return capteurY.getCumulativePosition(); }

long consigneX(int x) { return ORIGINE_X - (long)(x * PAS_X * RAP_X); }
long consigneY(int y) { return ORIGINE_Y + (long)(y * PAS_Y * RAP_Y); }

void allerX(int x) {
  long cible = consigneX(x);
  while (true) {
    long err = cible - lireAngleX();
    if (abs(err) <= SEUIL) break;
    int pwm = constrain((int)(abs(err) / 2), PWM_MIN, PWM_MAX);
    digitalWrite(BRAKE_B, LOW);
    digitalWrite(DIR_B, err >= 0 ? LOW : HIGH);
    analogWrite(PWM_B, pwm);
  }
  digitalWrite(BRAKE_B, HIGH);
  analogWrite(PWM_B, 0);
}

void allerY(int y) {
  long cible = consigneY(y);
  while (true) {
    long err = cible - lireAngleY();
    if (abs(err) <= SEUIL) break;
    int pwm = constrain((int)(abs(err) / 2), PWM_MIN, PWM_MAX);
    digitalWrite(BRAKE_A, LOW);
    digitalWrite(DIR_A, err >= 0 ? LOW : HIGH);
    analogWrite(PWM_A, pwm);
  }
  digitalWrite(BRAKE_A, HIGH);
  analogWrite(PWM_A, 0);
}

void allerEn(int x, int y) { allerX(x); allerY(y); }

void priseOrigine() {
  digitalWrite(BRAKE_B, LOW); digitalWrite(DIR_B, LOW); analogWrite(PWM_B, 200);
  while (digitalRead(SWITCH_X) == 0);
  digitalWrite(BRAKE_B, HIGH); analogWrite(PWM_B, 0);
  tcaSelect(CANAL_X); capteurX.resetCumulativePosition(0);
  Serial.println("Origine X etablie.");

  digitalWrite(BRAKE_A, LOW); digitalWrite(DIR_A, HIGH); analogWrite(PWM_A, 250);
  while (digitalRead(SWITCH_Y) == 0);
  digitalWrite(BRAKE_A, HIGH); analogWrite(PWM_A, 0);
  tcaSelect(CANAL_Y); capteurY.resetCumulativePosition(0);
  Serial.println("Origine Y etablie.");
}

void setup() {
  Serial.begin(BAUDRATE);
  Wire.begin();

  tcaSelect(CANAL_X); capteurX.begin(); capteurX.setDirection(AS5600_CLOCK_WISE);
  tcaSelect(CANAL_Y); capteurY.begin(); capteurY.setDirection(AS5600_CLOCK_WISE);

  pinMode(SWITCH_X, INPUT); pinMode(SWITCH_Y, INPUT);
  pinMode(DIR_A, OUTPUT); pinMode(PWM_A, OUTPUT); pinMode(BRAKE_A, OUTPUT);
  pinMode(DIR_B, OUTPUT); pinMode(PWM_B, OUTPUT); pinMode(BRAKE_B, OUTPUT);

  priseOrigine();
  allerEn(0, 0);
  Serial.println("Debut parcours pourtour...");
}

void loop() {
  allerX(LARGEUR - 1);           // haut gauche → haut droite
  allerY(HAUTEUR - 1);           // haut droite → bas droite
  allerX(0);                     // bas droite  → bas gauche
  allerY(0);                     // bas gauche  → haut gauche
  Serial.println("Tour complet.");
}
