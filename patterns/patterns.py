#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Chaque pattern est une liste de tuples (dx, dy) relatifs au coin haut-gauche

GLIDER = [
    (1, 0),
    (2, 1),
    (0, 2), (1, 2), (2, 2),
]

BLOCK = [
    (0, 0), (1, 0),
    (0, 1), (1, 1),
]

BLINKER = [
    (0, 0), (1, 0), (2, 0),
]

# Pulsar — oscillateur de période 3
PULSAR = [
    (2, 0),  (3, 0),  (4, 0),  (8, 0),  (9, 0),  (10, 0),
    (0, 2),  (5, 2),  (7, 2),  (12, 2),
    (0, 3),  (5, 3),  (7, 3),  (12, 3),
    (0, 4),  (5, 4),  (7, 4),  (12, 4),
    (2, 5),  (3, 5),  (4, 5),  (8, 5),  (9, 5),  (10, 5),
    (2, 7),  (3, 7),  (4, 7),  (8, 7),  (9, 7),  (10, 7),
    (0, 8),  (5, 8),  (7, 8),  (12, 8),
    (0, 9),  (5, 9),  (7, 9),  (12, 9),
    (0, 10), (5, 10), (7, 10), (12, 10),
    (2, 12), (3, 12), (4, 12), (8, 12), (9, 12), (10, 12),
]

# Dictionnaire nom → liste de cellules
PATTERNS = {
    "Glider":           GLIDER,
    "Block":            BLOCK,
    "Blinker":          BLINKER,
    "Pulsar":           PULSAR,
}
