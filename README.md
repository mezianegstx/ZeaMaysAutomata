# Zéa Mays Automata

Application Python desktop pour dessiner une grille du **Jeu de la Vie** et l'envoyer à un **Arduino** via port série. Une fois la grille envoyée, l'Arduino fait tourner le jeu de façon autonome.

---

## Fonctionnalités

- Grille dessinable au clic et au cliquer-glisser, de taille variable (1×1 à 32×32)
- Placement de patterns classiques : Glider, Block, Blinker, Pulsar, et plus
- Remplissage aléatoire de la grille
- Choix du type de bords : fixe, torique ou cylindrique
- Simulation locale (Play/Pause) avec historique des 200 dernières générations navigables via un slider
- Import/export de grilles au format CSV
- Envoi de la grille à un Arduino via port série USB (détection automatique du port)

---

## Prérequis

- Python 3.10+
- `customtkinter` et `pyserial` (installés par les scripts ci-dessous)

---

## Installation

Deux options : **avec venv** (isolé, recommandé) ou **sans venv** (plus simple, installe dans Python système).

### Avec venv

**Linux / macOS**

```bash
bash install.sh
```

**Windows**

```bat
install.bat
```

### Sans venv

**Linux / macOS**

```bash
bash install-system.sh
```

**Windows** — double-cliquez sur `install-system.bat`

Le script Windows vérifie que Python est installé, installe les dépendances, et crée un fichier `lancer.bat` sur lequel vous pouvez double-cliquer pour démarrer l'application.

---

## Lancement

**Avec venv — Linux / macOS**

```bash
source .venv/bin/activate
python main.py
```

**Avec venv — Windows**

```bat
.venv\Scripts\activate
python main.py
```

**Sans venv — Linux / macOS**

```bash
python3 main.py
```

Ou si vous avez sourcé le `.bashrc` après l'installation :

```bash
zeamays
```

**Sans venv — Windows** — double-cliquez sur `lancer.bat`

---

## Structure du projet

```
zeamaysautomatagui/
├── main.py                  # Point d'entrée
├── ui/
│   ├── app.py               # Fenêtre principale — assemble les panneaux
│   ├── grid_canvas.py       # Grille interactive (clic, glisser, preview)
│   ├── toolbar.py           # Panneau Dimensions + panneau Dessin (patterns)
│   ├── bord_panel.py        # Sélecteur du type de bords
│   ├── file_panel.py        # Import / Export CSV
│   ├── send_panel.py        # Sélection du port série et envoi à l'Arduino
│   └── sim_panel.py         # Simulation locale (Play/Pause + historique)
├── engine/
│   └── logic.py             # Calcul de la génération suivante (règles de Conway)
├── bridge/
│   └── sender.py            # Envoi du paquet série (pyserial)
├── patterns/
│   └── patterns.py          # Définition des patterns classiques
├── arduino/
│   ├── PROTOCOL.md          # Documentation du protocole série
│   └── arduino_jeu_de_la_vie/
│       └── arduino_jeu_de_la_vie.ino  # Code principal Arduino
├── grilles/
│   ├── Alea1.csv            # Grille aléatoire exemple
│   ├── Alea2.csv            # Grille aléatoire exemple
│   └── DieHard.csv          # Méthuselah DieHard
├── install.sh               # Installation avec venv (Linux/macOS)
├── install.bat              # Installation avec venv (Windows)
├── install-system.sh        # Installation sans venv (Linux/macOS)
├── install-system.bat       # Installation sans venv (Windows)
└── requirements.txt
```

---

## Interface

L'interface est organisée en trois colonnes entourant le canvas central, avec un panneau de simulation en bas.

| Zone | Contenu |
|---|---|
| **Gauche** | Import/Export CSV, dimensions de la grille, sélection du port série et envoi à l'Arduino |
| **Centre** | Canvas — grille cliquable et dessinable |
| **Droite** | Type de bords, placement de patterns, Effacer, Aléatoire |
| **Bas** | Play/Pause, slider de navigation dans l'historique, compteur de génération |

### Canvas

- **Clic gauche** : bascule l'état d'une cellule (morte ↔ vivante)
- **Cliquer-glisser** : active les cellules survolées
- **Mode stamp** (après sélection d'un pattern) : un survol affiche l'aperçu semi-transparent du pattern ; un clic le place

### Simulation locale

- **Play** : calcule et affiche une génération toutes les 300 ms ; verrouille le dessin et l'édition pendant la lecture
- **Pause** : arrête la simulation et déverrouille l'interface
- **Slider Historique** : navigue librement entre les générations calculées (max 200) ; la simulation s'arrête automatiquement à la limite ou quand la grille atteint un point fixe

---

## Format des fichiers CSV

Chaque ligne du fichier correspond à une ligne de la grille. Chaque valeur est `0` (morte) ou `1` (vivante).

```
0,1,0,0,1
1,0,0,1,0
...
```

Les dimensions de la grille sont déduites du contenu du fichier à l'import. Taille maximale : 32×32.

---

## Protocole série Arduino

| Paramètre | Valeur |
|---|---|
| Grille | 14 × 14 (196 cellules) |
| Baudrate | 115200 |

La grille est envoyée en **bit-packing** : 1 bit par cellule, 8 cellules par octet.

```
[ cellules : 25 bytes ]
```

- Bit à `1` = cellule vivante, bit à `0` = cellule morte
- Ordre : ligne par ligne, de gauche à droite
- Le bit de poids fort (MSB) de chaque octet correspond à la cellule la plus à gauche
- Les 4 bits restants du dernier octet (196 = 24×8 + 4) sont mis à `0`

Après réception et décompression, l'Arduino répond avec un ACK (`0x06`). Python ferme la connexion dès réception de cet octet.

Le détail complet du protocole (avec exemples de code) est dans `./arduino/PROTOCOL.md`.

---

## Règles du Jeu de la Vie (Conway)

- Une cellule **vivante** avec 2 ou 3 voisins vivants **survit**.
- Une cellule **morte** avec exactement 3 voisins vivants **naît**.
- Toute autre cellule **meurt** ou reste morte.

Le comportement aux bords dépend du mode sélectionné dans l'interface :

| Mode | Comportement |
|---|---|
| **Fixe** | Les cellules hors grille sont considérées mortes |
| **Torique** | Les bords gauche/droit et haut/bas se rejoignent |
| **Cylindrique** | Seuls les bords gauche/droit se rejoignent |

---

## Code Arduino — configuration

Le fichier `arduino/arduino_jeu_de_la_vie/arduino_jeu_de_la_vie.ino` contient un bloc de configuration en haut du fichier, mis en évidence, qui regroupe les deux options principales à ajuster avant de flasher l'Arduino.

### Type de bords

```cpp
enum TypeBord { BORD_FIXE, BORD_TORIQUE, BORD_CYLINDRIQUE };
const TypeBord TYPE_BORD = BORD_TORIQUE;  // ← modifier ici
```

| Valeur | Comportement |
|---|---|
| `BORD_TORIQUE` | Les bords gauche/droit et haut/bas se rejoignent **(par défaut)** |
| `BORD_FIXE` | Les cellules hors grille sont considérées mortes |
| `BORD_CYLINDRIQUE` | Seuls les bords gauche/droit se rejoignent |

### Attente de la grille depuis le PC

```cpp
#define ATTENDRE_GRILLE_PC  true
```

- `true` — l'Arduino attend qu'une grille lui soit envoyée via le port série avant de démarrer. C'est le mode normal d'utilisation avec la GUI.
- `false` — l'Arduino démarre immédiatement avec la grille codée en dur dans le tableau `GRILLE_INITIALE`. Utile en cas d'erreur de communication, ou pour faire tourner l'Arduino seul sans PC connecté.

Quand `ATTENDRE_GRILLE_PC` est à `false`, modifier le tableau `GRILLE_INITIALE` directement dans le code pour choisir le motif de départ. Des fichiers CSV de grilles exemples sont disponibles dans le dossier `grilles/`.

> **Au cas où** : si l'envoi depuis la GUI échoue (Arduino bloqué en attente, pas d'ACK reçu), passer ce flag à `false` permet de faire tourner l'Arduino seul sans PC, avec la grille codée en dur. Vérifier aussi qu'aucun autre programme (moniteur série de l'IDE Arduino, etc.) n'utilise le port série en même temps.

---

## Problèmes fréquents

### `error: externally-managed-environment` lors de `pip install` (Linux)

Sur Debian/Ubuntu récents, pip refuse d'installer des packages dans le Python système (PEP 668). Utilisez le script `install-system.sh` qui inclut déjà le flag nécessaire, ou ajoutez `--break-system-packages` manuellement :

```bash
pip install customtkinter pyserial --break-system-packages
```

### `ModuleNotFoundError: No module named 'customtkinter'` avec `sudo`

Ne lancez pas l'application avec `sudo`. Les packages installés pour votre utilisateur ne sont pas visibles par root :

```bash
# Incorrect
sudo python3 main.py

# Correct
python3 main.py
```

### Permission refusée sur le port série (Arduino)

Si l'application ne peut pas accéder au port série sans `sudo`, ajoutez votre utilisateur au groupe `dialout` :

```bash
sudo usermod -aG dialout $USER
```

Déconnectez-vous puis reconnectez-vous pour que le changement prenne effet. Après ça, plus besoin de `sudo`.

---

## Dépendances

| Bibliothèque | Usage |
|---|---|
| `customtkinter` | Interface graphique |
| `pyserial` | Communication série avec l'Arduino |
