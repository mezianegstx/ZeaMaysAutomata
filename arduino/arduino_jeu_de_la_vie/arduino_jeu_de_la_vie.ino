#include <Arduino.h>
#include <Wire.h>
#include "AS5600.h"
#include <Servo.h>

// ==========================================
// CONSTANTES
// ==========================================
#define BAUDRATE    115200
#define LARGEUR     14
#define HAUTEUR     14
#define TAILLE      (LARGEUR * HAUTEUR)   // 196
#define N_BYTES     ((TAILLE + 7) / 8)    // 25
#define ACK         0x06

// ==========================================
// MACHINE À ÉTATS
// ==========================================
enum EtatSysteme {
  CALCUL_GENERATION,
  INIT_DEPLACEMENT,
  MOUVEMENT_X,
  MOUVEMENT_Y,
  SERVO_ALLER,
  ATTENTE_SERVO_ALLER,
  ATTENTE_SERVO_RETOUR,
  ATTENTE_GENERATION,
  FIN_JEU
};

EtatSysteme etatCourant = CALCUL_GENERATION;

// ==========================================
// VARIABLES - GRILLE & JEU DE LA VIE
// ==========================================
uint8_t grille[TAILLE];
uint8_t grille_N_minus_1[TAILLE];
uint8_t grille_N_minus_2[TAILLE];

struct Changement {
  int8_t  x;
  int8_t  y;
  uint8_t nouvel_etat;
} __attribute__((packed));

Changement liste_changements[150];
int nb_changements = 0;
int index_changement_actuel = 0;

// ==========================================
// VARIABLES - SERVO
// ==========================================
Servo monServo;
const int   PIN_SERVO    = 5;
const float RAYON_PIGNON = 21.0;
const float DIST_POUSSER = 40.0;
const float DIST_TIRER   = 45.0;
int anglePousser;
int angleTirer;

unsigned long chronoServo = 0;
const unsigned long DELAI_SERVO = 400;

// ==========================================
// VARIABLES - MOTEURS & CAPTEURS
// ==========================================
#define TCA_ADDR  0x70
#define CANAL_X   0
#define CANAL_Y   1

AS5600 capteurX;
AS5600 capteurY;

// Rapports de conversion mm → ticks encodeur
const float RAP_X = 4096.0 * 1219.0 / (202.0 * 360.0);
const float RAP_Y = 4096.0 * 1600.0 / (266.0 * 360.0);
const float PAS_X = 14.0;  // mm entre deux cases
const float PAS_Y = 14.0;

// Positions d'origine (ticks après homing)
const long ORIGINE_X = 0;
const long ORIGINE_Y = 1800;

const int DIR_A   = 12, PWM_A   = 3,  BRAKE_A = 9;
const int DIR_B   = 13, PWM_B   = 11, BRAKE_B = 8;
const int SWITCH_X = 2, SWITCH_Y = 4;

// PID — à calibrer
float kpX = 50.0, kpY = 50.0;
float kiX = 0.0,  kiY = 0.0;
float kdX = 0.0,  kdY = 0.0;

long  angleX = 0,  angleY = 0;
float errX = 0,    errY = 0;
float piX = 0,     piY = 0;
long  obj_aX = 0,  obj_aY = 0;

unsigned long anc_tps = 0, nv_tps = 0, dt = 1;
unsigned long chronoGeneration = 0;
const unsigned long DELAI_GENERATION = 500;

// ==========================================
// UTILITAIRES CAPTEURS
// ==========================================
void tcaSelect(uint8_t canal) {
  if (canal > 7) return;
  Wire.beginTransmission(TCA_ADDR);
  Wire.write(1 << canal);
  Wire.endTransmission();
}

void initCapteur(AS5600 &capteur, uint8_t canal) {
  tcaSelect(canal);
  capteur.begin();
  capteur.setDirection(AS5600_CLOCK_WISE);
}

long lireAngleX() {
  tcaSelect(CANAL_X);
  return capteurX.getCumulativePosition();
}

long lireAngleY() {
  tcaSelect(CANAL_Y);
  return capteurY.getCumulativePosition();
}

// ==========================================
// HOMING — PRISE D'ORIGINE
// ==========================================
void priseOrigine() {
  // Homing X : avance jusqu'au fin de course
  digitalWrite(BRAKE_B, LOW);
  digitalWrite(DIR_B, LOW);
  analogWrite(PWM_B, 200);
  while (digitalRead(SWITCH_X) == 0);
  digitalWrite(BRAKE_B, HIGH);
  analogWrite(PWM_B, 0);
  tcaSelect(CANAL_X);
  capteurX.resetCumulativePosition(0);
  Serial.println("Origine X etablie.");

  // Homing Y : avance jusqu'au fin de course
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

// ==========================================
// CONVERSION CASE → CONSIGNE EN TICKS
// ==========================================
void caseEnConsigne(int x, int y) {
  obj_aX = ORIGINE_X - (long)(x * PAS_X * RAP_X);
  obj_aY = ORIGINE_Y + (long)(y * PAS_Y * RAP_Y);
}

// ==========================================
// SÉCURITÉ FINS DE COURSE
// ==========================================
void verifierFinDeCourse() {
  if (digitalRead(SWITCH_X) == 1) {
    digitalWrite(BRAKE_B, HIGH);
    analogWrite(PWM_B, 0);
    tcaSelect(CANAL_X);
    capteurX.resetCumulativePosition(0);
  }
  if (digitalRead(SWITCH_Y) == 1) {
    digitalWrite(BRAKE_A, HIGH);
    analogWrite(PWM_A, 0);
    tcaSelect(CANAL_Y);
    capteurY.resetCumulativePosition(0);
  }
}

// ==========================================
// JEU DE LA VIE — CALCUL CONWAY
// ==========================================
int compterVoisins(int x, int y) {
  int voisins = 0;
  for (int dy = -1; dy <= 1; dy++) {
    for (int dx = -1; dx <= 1; dx++) {
      if (dx == 0 && dy == 0) continue;
      int nx = x + dx;
      int ny = y + dy;
      if (nx >= 0 && nx < LARGEUR && ny >= 0 && ny < HAUTEUR) {
        voisins += grille[ny * LARGEUR + nx];
      }
    }
  }
  return voisins;
}

void calculerNouvelleGeneration() {
  nb_changements = 0;
  for (int y = 0; y < HAUTEUR; y++) {
    for (int x = 0; x < LARGEUR; x++) {
      int idx = y * LARGEUR + x;
      uint8_t etat = grille[idx];
      int voisins = compterVoisins(x, y);
      uint8_t nouvel_etat = etat;

      if (etat == 1 && (voisins < 2 || voisins > 3)) nouvel_etat = 0;
      else if (etat == 0 && voisins == 3)             nouvel_etat = 1;

      if (nouvel_etat != etat) {
        liste_changements[nb_changements] = { (int8_t)x, (int8_t)y, nouvel_etat };
        nb_changements++;
      }
    }
  }

  for (int i = 0; i < nb_changements; i++) {
    grille[liste_changements[i].y * LARGEUR + liste_changements[i].x]
      = liste_changements[i].nouvel_etat;
  }
}

// ==========================================
// RÉCEPTION DE LA GRILLE
// ==========================================
void recevoirGrille() {
  Serial.println("Pret. En attente de la grille...");

  uint8_t packed[N_BYTES];
  Serial.setTimeout(5000);

  while (true) {
    if (Serial.available() < N_BYTES) continue;

    size_t lus = Serial.readBytes((char*)packed, N_BYTES);

    if ((int)lus < N_BYTES) {
      Serial.println("Erreur: timeout reception.");
      while (Serial.available()) Serial.read();
      continue;
    }

    for (int i = 0; i < TAILLE; i++) {
      grille[i] = (packed[i / 8] >> (7 - (i % 8))) & 1;
    }

    memset(grille_N_minus_1, 0, TAILLE);
    memset(grille_N_minus_2, 0, TAILLE);

    Serial.write(ACK);
    Serial.println("Grille recue.");
    return;
  }
}

// ==========================================
// SETUP
// ==========================================
void setup() {
  Serial.begin(BAUDRATE);
  Wire.begin();

  monServo.attach(PIN_SERVO);
  anglePousser = constrain((int)((DIST_POUSSER * 180.0) / (PI * RAYON_PIGNON)), 0, 180);
  angleTirer   = constrain((int)((DIST_TIRER   * 180.0) / (PI * RAYON_PIGNON)), 0, 180);
  monServo.write(0);

  initCapteur(capteurX, CANAL_X);
  initCapteur(capteurY, CANAL_Y);

  pinMode(SWITCH_X, INPUT); pinMode(SWITCH_Y, INPUT);
  pinMode(DIR_A, OUTPUT);   pinMode(PWM_A, OUTPUT);   pinMode(BRAKE_A, OUTPUT);
  pinMode(DIR_B, OUTPUT);   pinMode(PWM_B, OUTPUT);   pinMode(BRAKE_B, OUTPUT);

  recevoirGrille();
  priseOrigine();

  nv_tps = millis();
}

// ==========================================
// LOOP — MACHINE À ÉTATS
// ==========================================
void loop() {
  verifierFinDeCourse();

  switch (etatCourant) {

    // --------------------------------------------------
    case CALCUL_GENERATION:
      memcpy(grille_N_minus_2, grille_N_minus_1, TAILLE);
      memcpy(grille_N_minus_1, grille,           TAILLE);

      calculerNouvelleGeneration();

      if (nb_changements == 0) {
        Serial.println("Jeu termine : etat stable.");
        etatCourant = FIN_JEU;
      } else if (memcmp(grille, grille_N_minus_2, TAILLE) == 0) {
        Serial.println("Jeu termine : oscillateur detecte.");
        etatCourant = FIN_JEU;
      } else {
        index_changement_actuel = 0;
        etatCourant = INIT_DEPLACEMENT;
      }
      break;

    // --------------------------------------------------
    case INIT_DEPLACEMENT:
      caseEnConsigne(
        liste_changements[index_changement_actuel].x,
        liste_changements[index_changement_actuel].y
      );
      piX = 0; piY = 0;
      nv_tps = millis();
      etatCourant = MOUVEMENT_X;
      break;

    // --------------------------------------------------
    case MOUVEMENT_X:
      anc_tps = nv_tps;
      nv_tps  = millis();
      dt      = max(nv_tps - anc_tps, 1UL);

      angleX = lireAngleX();
      errX   = obj_aX - angleX;

      if (abs(errX) < 20) {
        digitalWrite(BRAKE_B, HIGH);
        analogWrite(PWM_B, 0);
        piX = 0;
        etatCourant = MOUVEMENT_Y;
      } else {
        float pX = kpX * errX + piX + kdX * errX / dt;
        piX += kiX * errX * dt;
        digitalWrite(BRAKE_B, LOW);
        digitalWrite(DIR_B, pX >= 0 ? LOW : HIGH);
        analogWrite(PWM_B, constrain((int)abs(pX), 0, 255));
      }
      break;

    // --------------------------------------------------
    case MOUVEMENT_Y:
      anc_tps = nv_tps;
      nv_tps  = millis();
      dt      = max(nv_tps - anc_tps, 1UL);

      angleY = lireAngleY();
      errY   = obj_aY - angleY;

      if (abs(errY) < 20) {
        digitalWrite(BRAKE_A, HIGH);
        analogWrite(PWM_A, 0);
        piY = 0;
        etatCourant = SERVO_ALLER;
      } else {
        float pY = kpY * errY + piY + kdY * errY / dt;
        piY += kiY * errY * dt;
        digitalWrite(BRAKE_A, LOW);
        digitalWrite(DIR_A, pY >= 0 ? LOW : HIGH);
        analogWrite(PWM_A, constrain((int)abs(pY), 0, 255));
      }
      break;

    // --------------------------------------------------
    case SERVO_ALLER:
      monServo.write(
        liste_changements[index_changement_actuel].nouvel_etat == 1
          ? anglePousser
          : angleTirer
      );
      chronoServo = millis();
      etatCourant = ATTENTE_SERVO_ALLER;
      break;

    // --------------------------------------------------
    case ATTENTE_SERVO_ALLER:
      if (millis() - chronoServo >= DELAI_SERVO) {
        monServo.write(0);
        chronoServo = millis();
        etatCourant = ATTENTE_SERVO_RETOUR;
      }
      break;

    // --------------------------------------------------
    case ATTENTE_SERVO_RETOUR:
      if (millis() - chronoServo >= DELAI_SERVO) {
        index_changement_actuel++;
        if (index_changement_actuel < nb_changements) {
          etatCourant = INIT_DEPLACEMENT;
        } else {
          Serial.print("Generation terminee. Changements : ");
          Serial.println(nb_changements);
          chronoGeneration = millis();
          etatCourant = ATTENTE_GENERATION;
        }
      }
      break;

    // --------------------------------------------------
    case ATTENTE_GENERATION:
      if (millis() - chronoGeneration >= DELAI_GENERATION) {
        etatCourant = CALCUL_GENERATION;
      }
      break;

    // --------------------------------------------------
    case FIN_JEU:
      // Arrêt total — les fins de course restent actives
      break;
  }
}
