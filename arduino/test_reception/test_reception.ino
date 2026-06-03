#include <Arduino.h>

// ==========================================
// TEST DE RÉCEPTION DE LA GRILLE
// Lecture des 25 bytes, décompression bit à bit,
// puis affichage cellule par cellule sur la LED :
//   - cellule = 1 : LED allumée  500 ms
//   - cellule = 0 : LED éteinte  500 ms
// Une pause de 200 ms marque la fin de chaque ligne.
// Une pause de 1 s marque la fin de la grille.
// ==========================================

#define BAUDRATE  115200
#define LARGEUR   14
#define HAUTEUR   14
#define TAILLE    (LARGEUR * HAUTEUR)   // 196
#define N_BYTES   ((TAILLE + 7) / 8)   // 25
#define ACK       0x06

uint8_t grille[TAILLE];

void setup() {
  Serial.begin(BAUDRATE);
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, LOW);

  // Signal de démarrage : 3 clignotements rapides
  for (int i = 0; i < 3; i++) {
    digitalWrite(LED_BUILTIN, HIGH); delay(100);
    digitalWrite(LED_BUILTIN, LOW);  delay(100);
  }

  Serial.println("Pret. En attente de la grille...");

  // Réception
  uint8_t packed[N_BYTES];
  Serial.setTimeout(10000);

  while (true) {
    if (Serial.available() < N_BYTES) continue;

    size_t lus = Serial.readBytes((char*)packed, N_BYTES);
    if ((int)lus < N_BYTES) {
      Serial.println("Erreur: timeout.");
      while (Serial.available()) Serial.read();
      continue;
    }

    for (int i = 0; i < TAILLE; i++) {
      grille[i] = (packed[i / 8] >> (7 - (i % 8))) & 1;
    }

    Serial.write(ACK);
    Serial.println("Grille recue. Affichage en cours...");
    break;
  }
}

void loop() {
  // Affichage cellule par cellule
  for (int y = 0; y < HAUTEUR; y++) {
    for (int x = 0; x < LARGEUR; x++) {
      uint8_t val = grille[y * LARGEUR + x];
      digitalWrite(LED_BUILTIN, val ? HIGH : LOW);
      delay(500);
      digitalWrite(LED_BUILTIN, LOW);
      delay(100);  // micro-pause entre chaque cellule
    }

    // Pause fin de ligne : 3 clignotements rapides
    for (int i = 0; i < 3; i++) {
      digitalWrite(LED_BUILTIN, HIGH); delay(80);
      digitalWrite(LED_BUILTIN, LOW);  delay(80);
    }
    delay(200);
  }

  // Pause fin de grille : LED allumée 1 s
  digitalWrite(LED_BUILTIN, HIGH);
  delay(1000);
  digitalWrite(LED_BUILTIN, LOW);
  delay(1000);

  // Recommence depuis le début
}
