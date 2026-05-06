#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Chaque pattern est une liste de tuples (dx, dy) relatifs au coin haut-gauche

# ── Still lifes ────────────────────────────────────────────────────────────────

BLOCK = [
    (0, 0), (1, 0),
    (0, 1), (1, 1),
]

# .XX.
# X..X
# .XX.
BEEHIVE = [
    (1, 0), (2, 0),
    (0, 1), (3, 1),
    (1, 2), (2, 2),
]

# .XX.
# X..X
# .X.X
# ..X.
LOAF = [
    (1, 0), (2, 0),
    (0, 1), (3, 1),
    (1, 2), (3, 2),
    (2, 3),
]

# XX.
# X.X
# .X.
BOAT = [
    (0, 0), (1, 0),
    (0, 1), (2, 1),
    (1, 2),
]

# ── Oscillateurs ───────────────────────────────────────────────────────────────

BLINKER = [
    (0, 0), (1, 0), (2, 0),
]

# .XXX
# XXX.
TOAD = [
    (1, 0), (2, 0), (3, 0),
    (0, 1), (1, 1), (2, 1),
]

# XX..
# XX..
# ..XX
# ..XX
BEACON = [
    (0, 0), (1, 0),
    (0, 1), (1, 1),
    (2, 2), (3, 2),
    (2, 3), (3, 3),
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

# Tumbler — oscillateur de période 14
# .XX.XX.
# .XX.XX.
# ..X.X..
# X.X.X.X
# X.....X
# XX...XX
TUMBLER = [
    (1, 0), (2, 0), (4, 0), (5, 0),
    (1, 1), (2, 1), (4, 1), (5, 1),
    (2, 2), (4, 2),
    (0, 3), (2, 3), (4, 3), (6, 3),
    (0, 4), (6, 4),
    (0, 5), (1, 5), (5, 5), (6, 5),
]

# ── Vaisseaux ──────────────────────────────────────────────────────────────────

GLIDER = [
    (1, 0),
    (2, 1),
    (0, 2), (1, 2), (2, 2),
]

# LWSS (Lightweight Spaceship) — vaisseau de période 4
# .X..X
# X....
# X...X
# XXXX.
LWSS = [
    (1, 0), (4, 0),
    (0, 1),
    (0, 2), (4, 2),
    (0, 3), (1, 3), (2, 3), (3, 3),
]

# ── Méthusalems ────────────────────────────────────────────────────────────────

# R-pentomino — évolue pendant 1103 générations
# .XX
# XX.
# .X.
R_PENTOMINO = [
    (1, 0), (2, 0),
    (0, 1), (1, 1),
    (1, 2),
]

# Diehard — disparaît après exactement 130 générations
# ......X.
# XX......
# .X...XXX
DIEHARD = [
    (6, 0),
    (0, 1), (1, 1),
    (1, 2), (5, 2), (6, 2), (7, 2),
]

# Acorn — évolue pendant 5206 générations
# .X.....
# ...X...
# XX..XXX
ACORN = [
    (1, 0),
    (3, 1),
    (0, 2), (1, 2), (4, 2), (5, 2), (6, 2),
]

# ── Dictionnaire nom → liste de cellules ───────────────────────────────────────

PATTERNS = {
    "Block (Still life)":           BLOCK,
    "Beehive (Still life)":         BEEHIVE,
    "Loaf (Still life)":            LOAF,
    "Boat (Still life)":            BOAT,
    "Blinker (Oscillateur)":        BLINKER,
    "Toad (Oscillateur)":           TOAD,
    "Beacon (Oscillateur)":         BEACON,
    "Pulsar (Oscillateur)":         PULSAR,
    "Tumbler (Oscillateur)":        TUMBLER,
    "Glider (Vaisseau)":            GLIDER,
    "LWSS (Vaisseau)":              LWSS,
    "R-pentomino (Méthusalem)":     R_PENTOMINO,
    "Diehard (Méthusalem)":         DIEHARD,
    "Acorn (Méthusalem)":           ACORN,
}
