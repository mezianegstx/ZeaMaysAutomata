#!/usr/bin/env python3
# -*- coding: utf-8 -*-


def next_generation(grille_state) -> None:
    """Calcule la génération suivante et met à jour grille_state.cellules en place."""
    l = grille_state.largeur
    h = grille_state.hauteur
    cellules = grille_state.cellules
    nouvelles = [0] * (l * h)

    for y in range(h):
        for x in range(l):
            voisins = 0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < l and 0 <= ny < h:
                        voisins += cellules[ny * l + nx]

            vivante = cellules[y * l + x]
            if vivante:
                nouvelles[y * l + x] = 1 if voisins in (2, 3) else 0
            else:
                nouvelles[y * l + x] = 1 if voisins == 3 else 0

    grille_state.cellules = nouvelles
