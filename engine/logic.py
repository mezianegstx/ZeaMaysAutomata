#!/usr/bin/env python3
# -*- coding: utf-8 -*-


def _voisin(cellules, nx, ny, l, h, type_bord: str) -> int:
    """Retourne la valeur d'une cellule voisine selon le type de bord."""
    if type_bord == "torique":
        return cellules[(ny % h) * l + (nx % l)]
    if type_bord == "cylindrique":
        # Axe horizontal torique, axe vertical fixe
        if ny < 0 or ny >= h:
            return 0
        return cellules[ny * l + (nx % l)]
    # fixe : hors grille = mort
    if 0 <= nx < l and 0 <= ny < h:
        return cellules[ny * l + nx]
    return 0


def next_generation(grille_state) -> None:
    """Calcule la génération suivante et met à jour grille_state.cellules en place."""
    l = grille_state.largeur
    h = grille_state.hauteur
    cellules = grille_state.cellules
    type_bord = grille_state.type_bord
    nouvelles = [0] * (l * h)

    for y in range(h):
        for x in range(l):
            voisins = sum(
                _voisin(cellules, x + dx, y + dy, l, h, type_bord)
                for dy in (-1, 0, 1)
                for dx in (-1, 0, 1)
                if not (dx == 0 and dy == 0)
            )
            vivante = cellules[y * l + x]
            if vivante:
                nouvelles[y * l + x] = 1 if voisins in (2, 3) else 0
            else:
                nouvelles[y * l + x] = 1 if voisins == 3 else 0

    grille_state.cellules = nouvelles
