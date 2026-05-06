# Zéa Mays Automata

Application Python desktop pour dessiner une grille du **Jeu de la Vie** et l'envoyer à un **Arduino** via port série. Une fois la grille envoyée, l'Arduino fait tourner le jeu de façon autonome.

---

## Fonctionnalités

- Grille dessinable au clic et au cliquer-glisser, de taille variable (1×1 à 32×32)
- Placement de patterns classiques : Glider, Block, Blinker, Pulsar
- Remplissage aléatoire de la grille
- Simulation locale (Play/Pause) avec historique des 200 dernières générations navigables via un slider
- Import/export de grilles au format CSV
- Envoi de la grille à un Arduino via port série USB (détection automatique du port)

---

## Prérequis

- Python 3.10+
- Un environnement virtuel (recommandé)

---

## Installation

**Linux / macOS**

```bash
bash install.sh
```

**Windows**

```bat
install.bat
```

Les scripts créent le venv, l'activent et installent les dépendances automatiquement.

---

## Lancement

**Linux / macOS**

```bash
source .venv/bin/activate
python main.py
```

**Windows**

```bat
.venv\Scripts\activate
python main.py
```

---

## Structure du projet

```
zeamaysautomatagui/
├── main.py                  # Point d'entrée
├── ui/
│   ├── app.py               # Fenêtre principale — assemble les panneaux
│   ├── grid_canvas.py       # Grille interactive (clic, glisser, preview)
│   ├── toolbar.py           # Panneau Dimensions + panneau Dessin (patterns)
│   ├── file_panel.py        # Import / Export CSV
│   ├── send_panel.py        # Sélection du port série et envoi à l'Arduino
│   └── sim_panel.py         # Simulation locale (Play/Pause + historique)
├── engine/
│   └── logic.py             # Calcul de la génération suivante (règles de Conway)
├── bridge/
│   └── sender.py            # Envoi du paquet série (pyserial)
├── patterns/
│   └── patterns.py          # Définition des patterns classiques
└── requirements.txt
```

---

## Interface

L'interface est organisée en trois colonnes entourant le canvas central, avec un panneau de simulation en bas.

| Zone | Contenu |
|---|---|
| **Gauche** | Import/Export CSV, sélection du port série et envoi à l'Arduino |
| **Centre** | Canvas — grille cliquable et dessinable |
| **Droite** | Réglage des dimensions (sliders Largeur/Hauteur), placement de patterns, Effacer, Aléatoire |
| **Bas** | Play/Pause, slider de navigation dans l'historique, compteur de génération |

### Canvas

- **Clic gauche** : bascule l'état d'une cellule (morte ↔ vivante)
- **Cliquer-glisser** : active les cellules survolées
- **Mode stamp** (après sélection d'un pattern) : un survol affiche l'aperçu semi-transparent du pattern ; un clic le place

### Simulation locale

- **Play** : calcule et affiche une génération toutes les 300 ms ; verrouille le dessin et l'édition pendant la lecture
- **Pause** : arrête la simulation et déverrouille l'interface
- **Slider Historique** : navigue librement entre les générations calculées (max 200) ; la simulation s'arrête automatiquement à la limite

---

## Format des fichiers CSV

Chaque ligne du fichier correspond à une ligne de la grille. Chaque valeur est `0` (morte) ou `1` (vivante).

```
0,1,0,0,1
1,0,0,1,0
...
```

Les dimensions de la grille sont déduites du contenu du fichier à l'import.

---

## Protocole série Arduino

Le paquet envoyé à l'Arduino suit ce format :

```
[ largeur : uint16 big-endian (2 octets)
| hauteur : uint16 big-endian (2 octets)
| cellules : N octets — 0 (morte) ou 1 (vivante), ligne par ligne ]
```

Après réception complète, l'Arduino répond avec un ACK (`0x06`).

---

## Règles du Jeu de la Vie (Conway)

- Une cellule **vivante** avec 2 ou 3 voisins vivants **survit**.
- Une cellule **morte** avec exactement 3 voisins vivants **naît**.
- Toute autre cellule **meurt** ou reste morte.

La grille utilise des **bords fixes** (les cellules hors grille sont considérées mortes).

---

## Dépendances

| Bibliothèque | Usage |
|---|---|
| `customtkinter` | Interface graphique |
| `pyserial` | Communication série avec l'Arduino |
