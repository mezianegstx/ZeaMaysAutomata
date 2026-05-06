#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
import customtkinter as ctk

from patterns.patterns import PATTERNS


TAILLE_CELLULE = 32
COULEUR_VIVANTE = "#4CAF50"
COULEUR_MORTE   = "#1e1e1e"
COULEUR_GRILLE  = "#333333"
COULEUR_PREVIEW = "#4CAF50"


class GridCanvas(ctk.CTkFrame):
    """Zone de dessin : grille cliquable et draggable."""

    def __init__(self, parent, grille_state):
        super().__init__(parent)
        self.grille = grille_state

        largeur_px = grille_state.largeur * TAILLE_CELLULE
        hauteur_px = grille_state.hauteur * TAILLE_CELLULE

        self.canvas = tk.Canvas(
            self,
            width=largeur_px,
            height=hauteur_px,
            bg=COULEUR_MORTE,
            highlightthickness=0,
        )

        self.label_vivantes = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=11), text_color="gray")
        self.label_vivantes.pack(side="bottom", pady=(0, 6))

        self.canvas.pack(expand=True, padx=8, pady=8)

        self._verrouillee = False
        self.redessiner()

        # Liaison des événements souris
        self.canvas.bind("<Button-1>",  self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<Motion>",    self.on_mouse_move)
        self.canvas.bind("<Leave>",     self._effacer_preview)

    # ------------------------------------------------------------------

    def verrouiller(self, actif: bool):
        self._verrouillee = actif

    def on_click(self, event):
        """Bascule la cellule cliquée ou place le pattern sélectionné."""
        if self._verrouillee:
            return
        pos = self._pixel_vers_cellule(event.x, event.y)
        if pos is None:
            return
        cx, cy = pos

        if self.grille.pattern_selectionne:
            self.placer_pattern(cx, cy)
            self.grille.pattern_selectionne = None
            self._effacer_preview()
        else:
            idx = cy * self.grille.largeur + cx
            self.grille.cellules[idx] ^= 1
            self.redessiner()

    def on_drag(self, event):
        """Active les cellules survolées lors d'un cliquer-glisser."""
        if self._verrouillee:
            return
        pos = self._pixel_vers_cellule(event.x, event.y)
        if pos is None:
            return
        cx, cy = pos
        idx = cy * self.grille.largeur + cx
        if self.grille.cellules[idx] == 0:
            self.grille.cellules[idx] = 1
            self.redessiner()

    def on_mouse_move(self, event):
        """Affiche un aperçu semi-transparent du pattern au survol."""
        self._effacer_preview()
        if not self.grille.pattern_selectionne:
            return
        pos = self._pixel_vers_cellule(event.x, event.y)
        if pos is None:
            return
        cx, cy = pos
        cellules_pattern = PATTERNS[self.grille.pattern_selectionne]
        for dx, dy in cellules_pattern:
            px, py = cx + dx, cy + dy
            if 0 <= px < self.grille.largeur and 0 <= py < self.grille.hauteur:
                x0, y0, x1, y1 = self._coords_cellule(px, py)
                self.canvas.create_rectangle(
                    x0, y0, x1, y1,
                    fill=COULEUR_PREVIEW,
                    stipple="gray50",
                    outline="",
                    tags="preview",
                )

    def redessiner(self):
        """Redessine toutes les cellules et le quadrillage."""
        self.canvas.delete("all")
        for cy in range(self.grille.hauteur):
            for cx in range(self.grille.largeur):
                idx = cy * self.grille.largeur + cx
                couleur = COULEUR_VIVANTE if self.grille.cellules[idx] else COULEUR_MORTE
                x0, y0, x1, y1 = self._coords_cellule(cx, cy)
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=couleur, outline=COULEUR_GRILLE)
        vivantes = sum(self.grille.cellules)
        self.label_vivantes.configure(text=f"{vivantes} cellule{'s' if vivantes > 1 else ''} vivante{'s' if vivantes > 1 else ''}")

    def placer_pattern(self, x: int, y: int):
        """Stamp le pattern sélectionné avec son coin haut-gauche en (x, y)."""
        cellules_pattern = PATTERNS[self.grille.pattern_selectionne]
        for dx, dy in cellules_pattern:
            px, py = x + dx, y + dy
            if 0 <= px < self.grille.largeur and 0 <= py < self.grille.hauteur:
                self.grille.cellules[py * self.grille.largeur + px] = 1
        self.redessiner()

    def redimensionner(self, largeur: int, hauteur: int):
        """Redimensionne le widget canvas selon les nouvelles dimensions de la grille."""
        self.canvas.config(
            width=largeur * TAILLE_CELLULE,
            height=hauteur * TAILLE_CELLULE,
        )
        self.canvas.delete("all")

    # ------------------------------------------------------------------

    def _effacer_preview(self, event=None):
        """Supprime les éléments de preview du canvas."""
        self.canvas.delete("preview")

    def _coords_cellule(self, cx: int, cy: int) -> tuple[int, int, int, int]:
        """Retourne les coordonnées pixel (x0, y0, x1, y1) d'une cellule."""
        x0 = cx * TAILLE_CELLULE
        y0 = cy * TAILLE_CELLULE
        return x0, y0, x0 + TAILLE_CELLULE, y0 + TAILLE_CELLULE

    def _pixel_vers_cellule(self, px: int, py: int) -> tuple[int, int] | None:
        """Convertit des coordonnées pixel en coordonnées grille, ou None si hors bornes."""
        cx = px // TAILLE_CELLULE
        cy = py // TAILLE_CELLULE
        if 0 <= cx < self.grille.largeur and 0 <= cy < self.grille.hauteur:
            return cx, cy
        return None
