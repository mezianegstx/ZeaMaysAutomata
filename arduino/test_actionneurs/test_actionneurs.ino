#include <Arduino.h>
#include <Wire.h>
#include "AS5600.h"
#include <Servo.h>

#define BAUDRATE   115200
#define LARGEUR    14
#define HAUTEUR    14
#define TAILLE     (LARGEUR * HAUTEUR)
#define N_BYTES    ((TAILLE + 7) / 8)
#define ACK        0x06

// ---- Servo ----
Servo monServo;
const int   PIN_SERVO    = 5;
const float RAYON_PIGNON = 21.0;
const float DIST_POUSSER = 40.0;
const float DIST_TIRER   = 45.0;
int anglePousser;
int angleTirer;

// ---- Moteurs & capteurs ----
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

const int DIR_A   = 12, PWM_A   = 3,  BRAKE_A = 9;
const int DIR_B   = 13, PWM_B   = 11, BRAKE_B = 8;
const int SWITCH_X = 2, SWITCH_Y = 4;

float kpX = 50.0, kpY = 50.0;
long  obj_aX = 0,  obj_aY = 0;

// ---- Grille ----
uint8_t grille[TAILLE];

// ==========================================
void tcaSelect(uint8_t canal) {
  Wire.beginTransmission(TCA_ADDR);
  Wire.write(1 << canal);
  Wire.endTransmission();
}

long lireAngleX() { tcaSelect(CANAL_X); return capteurX.getCumulativePosition(); }
long lireAngleY() { tcaSelect(CANAL_Y); return capteurY.getCumulativePosition(); }

void attendrePosition() {
  unsigned long t = millis();
  while (millis() - t < 3000) {
    long ex = obj_aX - lireAngleX();
    long ey = obj_aY - lireAngleY();

    if (abs(ex) > 20) {
      digitalWrite(BRAKE_B, LOW);
      digitalWrite(DIR_B, ex >= 0 ? LOW : HIGH);
      analogWrite(PWM_B, constrain((int)(kpX * abs(ex)), 30, 255));
    } else {
      digitalWrite(BRAKE_B, HIGH);
      analogWrite(PWM_B, 0);
    }

    if (abs(ey) > 20) {
      digitalWrite(BRAKE_A, LOW);
      digitalWrite(DIR_A, ey >= 0 ? LOW : HIGH);
      analogWrite(PWM_A, constrain((int)(kpY * abs(ey)), 30, 255));
    } else {
      digitalWrite(BRAKE_A, HIGH);
      analogWrite(PWM_A, 0);
    }

    if (abs(ex) <= 20 && abs(ey) <= 20) break;
  }
  digitalWrite(BRAKE_B, HIGH); analogWrite(PWM_B, 0);
  digitalWrite(BRAKE_A, HIGH); analogWrite(PWM_A, 0);
}

void allerEn(int x, int y) {
  obj_aX = ORIGINE_X - (long)(x * PAS_X * RAP_X);
  obj_aY = ORIGINE_Y + (long)(y * PAS_Y * RAP_Y);
  attendrePosition();
}

void pousser() {
  monServo.write(anglePousser);
  delay(400);
  monServo.write(0);
  delay(400);
}

void priseOrigine() {
  digitalWrite(BRAKE_B, LOW);
  digitalWrite(DIR_B, LOW);
  analogWrite(PWM_B, 200);
  while (digitalRead(SWITCH_X) == 0);
  digitalWrite(BRAKE_B, HIGH);
  analogWrite(PWM_B, 0);
  tcaSelect(CANAL_X);
  capteurX.resetCumulativePosition(0);
  Serial.println("Origine X etablie.");

  digitalWrite(BRAKE_A, LOW);
  digitalWrite(DIR_A, HIGH);
  analogWrite(PWM_A, 250);
  while (digitalRead(SWITCH_Y) == 0);
  digitalWrite(BRAKE_A, HIGH);
  analogWrite(PWM_A, 0);
  tcaSelect(CANAL_Y);
  capteurY.resetCumulativePosition(0);
  Serial.println("Origine Y etablie.");
}

void recevoirGrille() {
  Serial.println("Pret. En attente de la grille...");
  uint8_t packed[N_BYTES];
  Serial.setTimeout(10000);

  while (true) {
    if (Serial.available() < N_BYTES) continue;
    size_t lus = Serial.readBytes((char*)packed, N_BYTES);
    if ((int)lus < N_BYTES) {
      Serial.println("Erreur: timeout reception.");
      while (Serial.available()) Serial.read();
      continue;
    }
    for (int i = 0; i < TAILLE; i++)
      grille[i] = (packed[i / 8] >> (7 - (i % 8))) & 1;

    Serial.write(ACK);
    Serial.println("Grille recue.");
    return;
  }
}

// ==========================================
void setup() {
  Serial.begin(BAUDRATE);
  Wire.begin();

  monServo.attach(PIN_SERVO);
  anglePousser = constrain((int)((DIST_POUSSER * 180.0) / (PI * RAYON_PIGNON)), 0, 180);
  angleTirer   = constrain((int)((DIST_TIRER   * 180.0) / (PI * RAYON_PIGNON)), 0, 180);
  monServo.write(0);

  tcaSelect(CANAL_X); capteurX.begin(); capteurX.setDirection(AS5600_CLOCK_WISE);
  tcaSelect(CANAL_Y); capteurY.begin(); capteurY.setDirection(AS5600_CLOCK_WISE);

  pinMode(SWITCH_X, INPUT); pinMode(SWITCH_Y, INPUT);
  pinMode(DIR_A, OUTPUT);   pinMode(PWM_A, OUTPUT);   pinMode(BRAKE_A, OUTPUT);
  pinMode(DIR_B, OUTPUT);   pinMode(PWM_B, OUTPUT);   pinMode(BRAKE_B, OUTPUT);

  recevoirGrille();
  priseOrigine();
}

void loop() {
  Serial.println("Debut du parcours des cellules vivantes...");
  int count = 0;

  for (int y = 0; y < HAUTEUR; y++) {
    for (int x = 0; x < LARGEUR; x++) {
      if (grille[y * LARGEUR + x] == 1) {
        Serial.print("Cellule vivante en (");
        Serial.print(x); Serial.print(", ");
        Serial.print(y); Serial.println(")");
        allerEn(x, y);
        pousser();
        count++;
      }
    }
  }

  Serial.print("Parcours termine. Cellules actionnees : ");
  Serial.println(count);

  // Retour origine et arrêt
  allerEn(0, 0);
  while (true);
}
