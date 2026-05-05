#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import customtkinter as ctk

from ui.grid_canvas import GridCanvas
from ui.toolbar import Toolbar
from ui.file_panel import FilePanel
from ui.send_panel import SendPanel


class GrilleState:
    """État partagé de la grille entre tous les composants."""

    def __init__(self, largeur: int = 20, hauteur: int = 20):
        self.largeur = largeur
        self.hauteur = hauteur
        self.cellules: list[int] = [0] * (largeur * hauteur)
        self.pattern_selectionne: str | None = None


class App(ctk.CTk):
    """Fenêtre principale — assemble les panneaux."""

    def __init__(self):
        super().__init__()
        self.title("Zéa Mays Automata")
        self.resizable(False, False)

        self.grille = GrilleState()

        self._construire_layout()

    def _construire_layout(self):
        # Zone principale : canvas à gauche, panneau droit à droite
        self.frame_principal = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_principal.pack(fill="both", expand=True, padx=10, pady=(10, 0))

        # Canvas — zone de dessin (occupe toute la hauteur à gauche)
        self.canvas = GridCanvas(self.frame_principal, self.grille)
        self.canvas.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Panneau droit : file_panel en haut, toolbar en bas
        self.frame_droit = ctk.CTkFrame(self.frame_principal, fg_color="transparent")
        self.frame_droit.pack(side="left", fill="y")

        self.file_panel = FilePanel(self.frame_droit, self.grille, on_grille_change=self._on_resize)
        self.file_panel.pack(fill="x", pady=(0, 10))

        self.toolbar = Toolbar(
            self.frame_droit, self.grille,
            on_resize=self._on_resize,
            on_grille_change=self.canvas.redessiner,
        )
        self.toolbar.pack(fill="x")

        # Panneau d'envoi — toute la largeur en bas
        self.send_panel = SendPanel(self, self.grille)
        self.send_panel.pack(fill="x", padx=10, pady=10)

    def _on_resize(self):
        """Redimensionne le canvas après changement des dimensions de la grille."""
        self.canvas.redimensionner(self.grille.largeur, self.grille.hauteur)
        self.canvas.redessiner()
        self.send_panel.label_dimensions.configure(
            text=f"Grille : {self.grille.largeur} × {self.grille.hauteur}"
        )
