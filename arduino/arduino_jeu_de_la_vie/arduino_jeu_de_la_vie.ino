#include <Arduino.h>
#include <Wire.h>
#include <Servo.h>
#include "AS5600.h"

// ██████████████████████████████████████████████████████████████
// ██                  CONFIGURATION PRINCIPALE                ██
// ██████████████████████████████████████████████████████████████

// Mettre à true  → attend une grille envoyée depuis l'ordinateur
// Mettre à false → utilise la grille codée en dur ci-dessous
#define ATTENDRE_GRILLE_PC  false

// Grille de départ codée en dur (utilisée si ATTENDRE_GRILLE_PC == false)
// Dimensions : LARGEUR × HAUTEUR = 14 × 14 — modifier les 0/1 ci-dessous
// Motif : Alea2
const uint8_t GRILLE_INITIALE[196] = {
  0,1,0,0,1,1,0,0,0,1,1,0,1,1,
  1,1,0,0,0,0,0,0,0,1,0,0,1,1,
  1,0,1,0,0,1,1,1,1,1,1,0,0,0,
  0,0,1,0,1,1,0,0,1,0,1,0,0,0,
  0,0,1,0,0,1,0,1,0,1,1,1,1,0,
  1,1,0,1,0,0,1,0,1,0,1,1,1,1,
  0,0,0,0,0,1,0,1,1,0,1,0,0,1,
  1,0,0,1,0,0,0,0,1,0,1,0,0,1,
  1,1,0,1,1,1,0,1,0,0,0,0,0,1,
  1,1,1,1,0,0,0,1,0,0,1,0,0,1,
  1,0,0,1,1,0,1,0,1,0,0,1,0,0,
  1,1,0,0,0,0,0,0,0,0,1,0,0,0,
  1,1,1,1,1,1,0,0,1,0,0,0,0,1,
  0,1,1,1,1,1,1,0,0,1,1,0,1,0,
};

// ██████████████████████████████████████████████████████████████

// ══════════════════════════════════════════════════════════════
// CONSTANTES SYSTÈME
// ══════════════════════════════════════════════════════════════
#define BAUDRATE  115200
#define LARGEUR   14
#define HAUTEUR   14
#define TAILLE    (LARGEUR * HAUTEUR)
#define N_BYTES   ((TAILLE + 7) / 8)
#define ACK       0x06

// ══════════════════════════════════════════════════════════════
// TYPE DE BORDS — CHOISIR UNE OPTION
// ══════════════════════════════════════════════════════════════
enum TypeBord { BORD_FIXE, BORD_TORIQUE, BORD_CYLINDRIQUE };
const TypeBord TYPE_BORD = BORD_TORIQUE;  // ← modifier ici

// ══════════════════════════════════════════════════════════════
// RÉGLAGES MÉCANIQUES — À AJUSTER
// ══════════════════════════════════════════════════════════════
const float CORR_X   = 0.985;
const float CORR_Y   = 1.0;
const long  ORIGINE_X = -150;
const long  ORIGINE_Y = 2100;
const float PAS_X    = 14.0;  // mm entre deux cases
const float PAS_Y    = 14.0;

// ══════════════════════════════════════════════════════════════
// RÉGLAGES MOTEURS — À AJUSTER
// ══════════════════════════════════════════════════════════════
const int PWM_MIN      = 80;
const int PWM_LENT     = 100;
const int ZONE_LENTE   = 200;
const int SEUIL_ARRET  = 15;
const int SEUIL_SETTLE = 10;
const int DELAI_SETTLE = 200;

// ══════════════════════════════════════════════════════════════
// RÉGLAGES SERVO PINCE — À AJUSTER
// ══════════════════════════════════════════════════════════════
const int   PIN_SERVO    = 6;
const float RAYON_PIGNON = 21.0;
const float DIST_POUSSER = 53.0;
const float DIST_TIRER   = 60.0;
const int   MS_PAR_DEGRE = 10;
const int   DELAI_SERVO  = 300;
const float REMONTEE_TIRER_MM   = 3.0;  // remontée Y pendant tirer
const float REMONTEE_POUSSER_MM = 5.0;  // remontée Y pendant pousser (1 mm de plus)
const unsigned long DELAI_GENERATION = 3000;  // ms de pause entre deux générations

// ══════════════════════════════════════════════════════════════
// MACHINE À ÉTATS
// ══════════════════════════════════════════════════════════════
enum EtatSysteme {
  INIT_PLACEMENT,
  MOUVEMENT_X,
  MOUVEMENT_Y,
  SERVO_ACTION,
  FIN_PLACEMENT,
  RETOUR_ORIGINE,
  PAUSE_GENERATION,
  CALCUL_GENERATION
};

EtatSysteme etatCourant = INIT_PLACEMENT;

// ══════════════════════════════════════════════════════════════
// VARIABLES GRILLE
// ══════════════════════════════════════════════════════════════
uint8_t grille[TAILLE];       // état courant du jeu de la vie
uint8_t grille_next[TAILLE];  // prochaine génération calculée
uint8_t grille_diff[TAILLE];  // différence : 0=rien, 1=pousser, 2=tirer

// Parcours en serpentin
int case_courante = 0;  // index de 0 à TAILLE-1
unsigned long tps_pause_debut = 0;

// Convertit l'index serpentin en (x, y)
void indexVersXY(int idx, int &x, int &y) {
  y = idx / LARGEUR;
  int col = idx % LARGEUR;
  x = (y % 2 == 0) ? col : (LARGEUR - 1 - col);  // sens alterné ligne par ligne
}

// ══════════════════════════════════════════════════════════════
// VARIABLES MOTEURS & CAPTEURS
// ══════════════════════════════════════════════════════════════
#define TCA_ADDR  0x70
#define CANAL_X   0
#define CANAL_Y   1

AS5600 capteurX;
AS5600 capteurY;

const float RAP_X = 4096.0 * 1219.0 / (202.0 * 360.0) * CORR_X;
const float RAP_Y = 4096.0 * 1600.0 / (266.0 * 360.0) * CORR_Y;

const int DIR_A = 12, PWM_A = 3,  BRAKE_A = 9;
const int DIR_B = 13, PWM_B = 11, BRAKE_B = 8;
const int SWITCH_X = 2, SWITCH_Y = 4;

long  angleX = 0,   angleY = 0;
float errX   = 0,   errY   = 0;
long  obj_aX = 0,   obj_aY = 0;
long  last_obj_aY = -99999;

// ══════════════════════════════════════════════════════════════
// VARIABLES SERVO
// ══════════════════════════════════════════════════════════════
Servo monServo;
int anglePousser;
int angleTirer;

// ══════════════════════════════════════════════════════════════
// CAPTEURS
// ══════════════════════════════════════════════════════════════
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

long lireAngleX() { tcaSelect(CANAL_X); return capteurX.getCumulativePosition(); }
long lireAngleY() { tcaSelect(CANAL_Y); return capteurY.getCumulativePosition(); }

// ══════════════════════════════════════════════════════════════
// SERVO
// ══════════════════════════════════════════════════════════════
void servoLent(int angleCible) {
  int actuel = monServo.read();
  int pas = (angleCible > actuel) ? 1 : -1;
  while (actuel != angleCible) {
    actuel += pas;
    monServo.write(actuel);
    delay(MS_PAR_DEGRE);
  }
}

// Déplace le servo tout en maintenant Y à posY_cible
void servoAvecRemontee(int angleCible, long posY_cible) {
  int actuel = monServo.read();
  int pas = (angleCible > actuel) ? 1 : -1;
  while (actuel != angleCible) {
    actuel += pas;
    monServo.write(actuel);
    long posY = lireAngleY();
    long eY   = posY_cible - posY;
    if (abs(eY) > SEUIL_SETTLE) {
      digitalWrite(BRAKE_A, LOW);
      digitalWrite(DIR_A, eY >= 0 ? LOW : HIGH);
      analogWrite(PWM_A, PWM_LENT);
    } else {
      digitalWrite(BRAKE_A, HIGH);
      analogWrite(PWM_A, 0);
    }
    delay(MS_PAR_DEGRE);
  }
  digitalWrite(BRAKE_A, HIGH);
  analogWrite(PWM_A, 0);
}

// Retourne Y à posY_depart après l'action servo
void retournerY(long posY_depart) {
  long posY = lireAngleY();
  long eY   = posY_depart - posY;
  while (abs(eY) > SEUIL_SETTLE) {
    posY = lireAngleY();
    eY   = posY_depart - posY;
    digitalWrite(BRAKE_A, LOW);
    digitalWrite(DIR_A, eY >= 0 ? LOW : HIGH);
    analogWrite(PWM_A, PWM_LENT);
    delay(5);
  }
  digitalWrite(BRAKE_A, HIGH);
  analogWrite(PWM_A, 0);
}

void pousser() {
  long posY_depart = lireAngleY();
  long posY_cible  = posY_depart - (long)(REMONTEE_POUSSER_MM * RAP_Y);
  servoAvecRemontee(anglePousser, posY_cible);
  delay(DELAI_SERVO);
  servoLent(0);
  retournerY(posY_depart);
  settleY();
}

void tirer() {
  long posY_depart = lireAngleY();
  long posY_cible  = posY_depart - (long)(REMONTEE_TIRER_MM * RAP_Y);
  servoAvecRemontee(angleTirer, posY_cible);
  delay(DELAI_SERVO);
  servoLent(0);
  retournerY(posY_depart);
  settleY();
}

// ══════════════════════════════════════════════════════════════
// HOMING
// ══════════════════════════════════════════════════════════════
void priseOrigine() {
  Serial.println("Homing X...");
  digitalWrite(BRAKE_B, LOW);
  digitalWrite(DIR_B, LOW);
  analogWrite(PWM_B, 200);
  while (digitalRead(SWITCH_X) == 0);
  digitalWrite(BRAKE_B, HIGH);
  analogWrite(PWM_B, 0);
  tcaSelect(CANAL_X); capteurX.resetCumulativePosition(0);
  Serial.println("Origine X etablie.");

  Serial.println("Homing Y...");
  digitalWrite(BRAKE_A, LOW);
  digitalWrite(DIR_A, HIGH);
  analogWrite(PWM_A, 250);
  while (digitalRead(SWITCH_Y) == 0);
  digitalWrite(BRAKE_A, HIGH);
  analogWrite(PWM_A, 0);
  tcaSelect(CANAL_Y); capteurY.resetCumulativePosition(0);
  Serial.println("Origine Y etablie.");
}

// ══════════════════════════════════════════════════════════════
// CONVERSION CASE → TICKS
// ══════════════════════════════════════════════════════════════
void caseEnConsigne(int x, int y) {
  obj_aX = ORIGINE_X - (long)(x * PAS_X * RAP_X);
  obj_aY = ORIGINE_Y + (long)(y * PAS_Y * RAP_Y);
}

// ══════════════════════════════════════════════════════════════
// DÉPLACEMENT MOTEURS
// ══════════════════════════════════════════════════════════════
void deplacerX() {
  angleX = lireAngleX();
  errX   = obj_aX - angleX;
  int pwm = (abs(errX) < ZONE_LENTE) ? PWM_LENT : 255;
  digitalWrite(BRAKE_B, LOW);
  digitalWrite(DIR_B, errX >= 0 ? LOW : HIGH);
  analogWrite(PWM_B, pwm);
}

void settleX() {
  digitalWrite(BRAKE_B, HIGH); analogWrite(PWM_B, 0);
  delay(DELAI_SETTLE);
  angleX = lireAngleX(); errX = obj_aX - angleX;
  if (abs(errX) > SEUIL_SETTLE) {
    while (abs(errX) > SEUIL_SETTLE) {
      angleX = lireAngleX(); errX = obj_aX - angleX;
      digitalWrite(BRAKE_B, LOW);
      digitalWrite(DIR_B, errX >= 0 ? LOW : HIGH);
      analogWrite(PWM_B, PWM_MIN);
    }
    digitalWrite(BRAKE_B, HIGH); analogWrite(PWM_B, 0);
  }
}

void deplacerY() {
  angleY = lireAngleY();
  errY   = obj_aY - angleY;
  int pwm = (abs(errY) < ZONE_LENTE) ? PWM_LENT : 255;
  digitalWrite(BRAKE_A, LOW);
  digitalWrite(DIR_A, errY >= 0 ? LOW : HIGH);
  analogWrite(PWM_A, pwm);
}

void settleY() {
  digitalWrite(BRAKE_A, HIGH); analogWrite(PWM_A, 0);
  delay(DELAI_SETTLE);
  angleY = lireAngleY(); errY = obj_aY - angleY;
  if (abs(errY) > SEUIL_SETTLE) {
    while (abs(errY) > SEUIL_SETTLE) {
      angleY = lireAngleY(); errY = obj_aY - angleY;
      digitalWrite(BRAKE_A, LOW);
      digitalWrite(DIR_A, errY >= 0 ? LOW : HIGH);
      analogWrite(PWM_A, PWM_MIN);
    }
    digitalWrite(BRAKE_A, HIGH); analogWrite(PWM_A, 0);
  }
}

// ══════════════════════════════════════════════════════════════
// JEU DE LA VIE
// ══════════════════════════════════════════════════════════════
int compterVoisins(int x, int y) {
  int count = 0;
  for (int dy = -1; dy <= 1; dy++) {
    for (int dx = -1; dx <= 1; dx++) {
      if (dx == 0 && dy == 0) continue;
      int nx = x + dx, ny = y + dy;
      if (TYPE_BORD == BORD_TORIQUE) {
        nx = (nx + LARGEUR) % LARGEUR;
        ny = (ny + HAUTEUR) % HAUTEUR;
        count += grille[ny * LARGEUR + nx];
      } else if (TYPE_BORD == BORD_CYLINDRIQUE) {
        // axe X torique, axe Y fixe
        nx = (nx + LARGEUR) % LARGEUR;
        if (ny >= 0 && ny < HAUTEUR)
          count += grille[ny * LARGEUR + nx];
      } else {
        if (nx >= 0 && nx < LARGEUR && ny >= 0 && ny < HAUTEUR)
          count += grille[ny * LARGEUR + nx];
      }
    }
  }
  return count;
}

void calculerGenerationSuivante() {
  for (int y = 0; y < HAUTEUR; y++) {
    for (int x = 0; x < LARGEUR; x++) {
      int voisins = compterVoisins(x, y);
      uint8_t cellule = grille[y * LARGEUR + x];
      if (cellule == 1)
        grille_next[y * LARGEUR + x] = (voisins == 2 || voisins == 3) ? 1 : 0;
      else
        grille_next[y * LARGEUR + x] = (voisins == 3) ? 1 : 0;
    }
  }
}

// Calcule grille_diff depuis grille_next vs grille, puis avance grille = grille_next
void appliquerGenerationSuivante() {
  for (int i = 0; i < TAILLE; i++) {
    if      (grille_next[i] == 1 && grille[i] == 0) grille_diff[i] = 1;  // 0→1 : pousser
    else if (grille_next[i] == 0 && grille[i] == 1) grille_diff[i] = 2;  // 1→0 : tirer
    else                                             grille_diff[i] = 0;
    grille[i] = grille_next[i];
  }
}

// ══════════════════════════════════════════════════════════════
// RÉCEPTION DE LA GRILLE
// ══════════════════════════════════════════════════════════════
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
    for (int i = 0; i < TAILLE; i++)
      grille[i] = (packed[i / 8] >> (7 - (i % 8))) & 1;
    Serial.write(ACK);
    Serial.println("Grille recue.");
    return;
  }
}

// Inverse la grille gauche-droite (miroir selon l'axe vertical central)
void inverserMiroirVertical() {
  for (int y = 0; y < HAUTEUR; y++) {
    for (int x = 0; x < LARGEUR / 2; x++) {
      int idx1 = y * LARGEUR + x;
      int idx2 = y * LARGEUR + (LARGEUR - 1 - x);
      uint8_t tmp = grille[idx1];
      grille[idx1] = grille[idx2];
      grille[idx2] = tmp;
    }
  }
}

// ══════════════════════════════════════════════════════════════
// SETUP
// ══════════════════════════════════════════════════════════════
void setup() {
  Serial.begin(BAUDRATE);
  Wire.begin();

  initCapteur(capteurX, CANAL_X);
  initCapteur(capteurY, CANAL_Y);

  pinMode(SWITCH_X, INPUT); pinMode(SWITCH_Y, INPUT);
  pinMode(DIR_A, OUTPUT); pinMode(PWM_A, OUTPUT); pinMode(BRAKE_A, OUTPUT);
  pinMode(DIR_B, OUTPUT); pinMode(PWM_B, OUTPUT); pinMode(BRAKE_B, OUTPUT);

  anglePousser = constrain((int)((DIST_POUSSER * 180.0) / (PI * RAYON_PIGNON)), 0, 180);
  angleTirer   = constrain((int)((DIST_TIRER   * 180.0) / (PI * RAYON_PIGNON)), 0, 180);
  Serial.print("Angle pousse="); Serial.print(anglePousser);
  Serial.print("  Angle tirer="); Serial.println(angleTirer);

  monServo.attach(PIN_SERVO);
  monServo.write(0);

  //priseOrigine();
  //pousser();
  //tirer();

#if ATTENDRE_GRILLE_PC
  recevoirGrille();
  inverserMiroirVertical();
#else
  for (int i = 0; i < TAILLE; i++) grille[i] = GRILLE_INITIALE[i];
  Serial.println("Grille codee en dur chargee.");
#endif
  // Première génération : état physique inconnu, on pousse les 1 et tire les 0
  for (int i = 0; i < TAILLE; i++)
    grille_diff[i] = (grille[i] == 1) ? 1 : 2;
  priseOrigine();

  case_courante = 0;
  etatCourant   = INIT_PLACEMENT;


}

// ══════════════════════════════════════════════════════════════
// LOOP — MISE EN PLACE DE LA GRILLE
// ══════════════════════════════════════════════════════════════
void loop() {
  switch (etatCourant) {

    case INIT_PLACEMENT: {
      int x, y;
      indexVersXY(case_courante, x, y);
      if (grille_diff[y * LARGEUR + x] == 0) {
        case_courante++;
        if (case_courante >= TAILLE) {
          Serial.println("Mise en place terminee.");
          etatCourant = FIN_PLACEMENT;
        }
        break;
      }
      caseEnConsigne(x, y);
      Serial.print("Case "); Serial.print(case_courante);
      Serial.print(" -> ("); Serial.print(x); Serial.print(","); Serial.print(y);
      Serial.print(") diff="); Serial.println(grille_diff[y * LARGEUR + x]);
      etatCourant = MOUVEMENT_X;
      break;
    }

    case MOUVEMENT_X:
      angleX = lireAngleX();
      errX   = obj_aX - angleX;
      if (abs(errX) < SEUIL_ARRET) {
        settleX();
        if (abs(obj_aY - last_obj_aY) > SEUIL_ARRET) {
          last_obj_aY = obj_aY;
          etatCourant = MOUVEMENT_Y;
        } else {
          etatCourant = SERVO_ACTION;
        }
      } else {
        deplacerX();
      }
      break;

    case MOUVEMENT_Y:
      angleY = lireAngleY();
      errY   = obj_aY - angleY;
      if (abs(errY) < SEUIL_ARRET) {
        settleY();
        etatCourant = SERVO_ACTION;
      } else {
        deplacerY();
      }
      break;

    case SERVO_ACTION: {
      int x, y;
      indexVersXY(case_courante, x, y);
      uint8_t action = grille_diff[y * LARGEUR + x];
      Serial.print("SERVO action="); Serial.print(action);
      Serial.print(" diff["); Serial.print(y * LARGEUR + x); Serial.print("]=");
      Serial.println(grille_diff[y * LARGEUR + x]);
      if (action == 1) pousser();
      else if (action == 2) tirer();

      case_courante++;
      if (case_courante < TAILLE) {
        etatCourant = INIT_PLACEMENT;
      } else {
        Serial.println("Mise en place terminee.");
        etatCourant = FIN_PLACEMENT;
      }
      break;
    }

    case FIN_PLACEMENT:
      etatCourant = RETOUR_ORIGINE;
      break;

    case RETOUR_ORIGINE:
      priseOrigine();
      last_obj_aY = -99999;
      tps_pause_debut = millis();
      etatCourant = PAUSE_GENERATION;
      break;

    case PAUSE_GENERATION:
      if (millis() - tps_pause_debut >= DELAI_GENERATION)
        etatCourant = CALCUL_GENERATION;
      break;

    case CALCUL_GENERATION: {
      calculerGenerationSuivante();
      appliquerGenerationSuivante();
      bool diff_vide = true;
      for (int i = 0; i < TAILLE; i++) {
        if (grille_diff[i] != 0) { diff_vide = false; break; }
      }
      if (diff_vide) {
        Serial.println("Grille stable — arret.");
        etatCourant = FIN_PLACEMENT;
        break;
      }
      case_courante = 0;
      Serial.println("Nouvelle generation...");
      etatCourant = INIT_PLACEMENT;
      break;
    }
  }
}
