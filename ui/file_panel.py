#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import customtkinter as ctk


class FilePanel(ctk.CTkFrame):
    """Zone Import/Export — chargement et sauvegarde de grilles JSON."""

    def __init__(self, parent, grille_state):
        super().__init__(parent)
        self.grille = grille_state

        self._construire()

    def _construire(self):
        ctk.CTkLabel(self, text="Fichier", font=ctk.CTkFont(size=14, weight="bold")).pack(
            pady=(10, 6), padx=12
        )

        ctk.CTkButton(self, text="Importer", command=self.importer).pack(
            fill="x", padx=12, pady=(0, 6)
        )
        ctk.CTkButton(self, text="Exporter", command=self.exporter).pack(
            fill="x", padx=12, pady=(0, 10)
        )

        # Label de statut (chemin du dernier fichier utilisé)
        self.label_statut = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=11), text_color="gray"
        )
        self.label_statut.pack(pady=(0, 8), padx=12)

    def importer(self):
        """Ouvre un fichier JSON et charge la grille."""
        pass

    def exporter(self):
        """Sauvegarde la grille actuelle dans un fichier JSON."""
        pass
