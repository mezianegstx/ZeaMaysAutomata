#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import customtkinter as ctk

from ui.grid_canvas import GridCanvas
from ui.toolbar import DimPanel, DrawPanel
from ui.file_panel import FilePanel
from ui.send_panel import SendPanel
from ui.sim_panel import SimPanel
from ui.bord_panel import BordPanel


class GrilleState:
    """État partagé de la grille entre tous les composants."""

    def __init__(self, largeur: int = 14, hauteur: int = 14):
        self.largeur = largeur
        self.hauteur = hauteur
        self.cellules: list[int] = [0] * (largeur * hauteur)
        self.pattern_selectionne: str | None = None
        self.type_bord: str = "torique"  # "fixe" | "torique" | "cylindrique"


class App(ctk.CTk):
    """Fenêtre principale — assemble les panneaux."""

    def __init__(self):
        super().__init__()
        self.title("Zéa Mays Automata")
        self.resizable(False, False)

        self.grille = GrilleState()

        self._construire_layout()

    def _construire_layout(self):
        # Panneau de simulation — toute la largeur en bas
        self.sim_panel = SimPanel(
            self, self.grille,
            canvas=None,  # assigné après création du canvas
            on_verrouiller=self._verrouiller,
        )
        self.sim_panel.pack(side="bottom", fill="x", padx=10, pady=10)

        # Zone à trois colonnes
        self.frame_principal = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_principal.pack(fill="both", expand=True, padx=10, pady=(10, 0))

        # Colonne gauche : fichier + arduino
        self.frame_gauche = ctk.CTkFrame(self.frame_principal, fg_color="transparent")
        self.frame_gauche.pack(side="left", fill="y", padx=(0, 10))

        self.file_panel = FilePanel(self.frame_gauche, self.grille, on_grille_change=self._on_resize)
        self.file_panel.pack(fill="x", pady=(0, 10))

        self.dim_panel = DimPanel(self.frame_gauche, self.grille, on_resize=self._on_resize)
        self.dim_panel.pack(fill="x", pady=(0, 10))

        self.send_panel = SendPanel(self.frame_gauche, self.grille)
        self.send_panel.pack(fill="x")

        # Colonne centrale : canvas
        self.canvas = GridCanvas(self.frame_principal, self.grille)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.sim_panel.canvas = self.canvas

        # Colonne droite : bords + dessin
        self.frame_droite = ctk.CTkFrame(self.frame_principal, fg_color="transparent")
        self.frame_droite.pack(side="left", fill="y", padx=(10, 0))

        self.bord_panel = BordPanel(self.frame_droite, self.grille)
        self.bord_panel.pack(fill="x", pady=(0, 10))

        self.draw_panel = DrawPanel(
            self.frame_droite, self.grille, on_grille_change=self._on_grille_change
        )
        self.draw_panel.pack(fill="x")

    def _on_grille_change(self):
        """Redessine le canvas et réinitialise l'historique de simulation."""
        self.canvas.redessiner()
        self.sim_panel.reinitialiser()

    def _verrouiller(self, actif: bool):
        """Active ou désactive toutes les zones d'interaction hors simulation."""
        self.canvas.verrouiller(actif)
        self.dim_panel.verrouiller(actif)
        self.draw_panel.verrouiller(actif)
        self.file_panel.verrouiller(actif)
        self.bord_panel.verrouiller(actif)
        self.send_panel.verrouiller(actif)

    def _on_resize(self):
        """Redimensionne le canvas après changement des dimensions de la grille."""
        self.canvas.redimensionner(self.grille.largeur, self.grille.hauteur)
        self.canvas.redessiner()
        self.sim_panel.reinitialiser()
        self.send_panel.label_dimensions.configure(
            text=f"Grille : {self.grille.largeur} × {self.grille.hauteur}"
        )
