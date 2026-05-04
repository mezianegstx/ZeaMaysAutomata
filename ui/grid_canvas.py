#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
import customtkinter as ctk


TAILLE_CELLULE = 32   # pixels par cellule
COULEUR_VIVANTE = "#4CAF50"
COULEUR_MORTE   = "#1e1e1e"
COULEUR_GRILLE  = "#333333"
COULEUR_PREVIEW = "#4CAF5088"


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
        self.canvas.pack(padx=8, pady=8)

        # Liaison des événements souris
        self.canvas.bind("<Button-1>",        self.on_click)
        self.canvas.bind("<B1-Motion>",       self.on_drag)
        self.canvas.bind("<Motion>",          self.on_mouse_move)
        self.canvas.bind("<Leave>",           self._effacer_preview)

    # ------------------------------------------------------------------
    # Méthodes à implémenter

    def on_click(self, event):
        """Bascule la cellule cliquée ou place le pattern sélectionné."""
        pass

    def on_drag(self, event):
        """Active les cellules survolées lors d'un cliquer-glisser."""
        pass

    def on_mouse_move(self, event):
        """Affiche un aperçu semi-transparent du pattern au survol."""
        pass

    def redessiner(self):
        """Redessine toutes les cellules et le quadrillage."""
        pass

    def placer_pattern(self, x: int, y: int):
        """Stamp le pattern sélectionné avec son coin haut-gauche en (x, y)."""
        pass

    def redimensionner(self, largeur: int, hauteur: int):
        """Redimensionne le widget canvas selon les nouvelles dimensions de la grille."""
        self.canvas.config(
            width=largeur * TAILLE_CELLULE,
            height=hauteur * TAILLE_CELLULE,
        )
        self.canvas.delete("all")

    # ------------------------------------------------------------------
    # Méthodes utilitaires internes

    def _effacer_preview(self, event=None):
        """Supprime les éléments de preview du canvas."""
        self.canvas.delete("preview")

    def _coords_cellule(self, cx: int, cy: int) -> tuple[int, int, int, int]:
        """Retourne les coordonnées pixel (x0, y0, x1, y1) d'une cellule."""
        x0 = cx * TAILLE_CELLULE
        y0 = cy * TAILLE_CELLULE
        return x0, y0, x0 + TAILLE_CELLULE, y0 + TAILLE_CELLULE
