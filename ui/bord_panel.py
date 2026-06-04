#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
import customtkinter as ctk

TYPES_BORD = [
    ("Fixe",         "fixe"),
    ("Torique",      "torique"),
    ("Cylindrique",  "cylindrique"),
]


class BordPanel(ctk.CTkFrame):
    """Sélecteur du type de bords de la grille."""

    def __init__(self, parent, grille_state):
        super().__init__(parent)
        self.grille = grille_state

        ctk.CTkLabel(self, text="Bords", font=ctk.CTkFont(size=14, weight="bold")).pack(
            pady=(10, 6), padx=12
        )

        self._var = tk.StringVar(value=self.grille.type_bord)
        self._boutons = []

        for label, valeur in TYPES_BORD:
            btn = ctk.CTkRadioButton(
                self,
                text=label,
                variable=self._var,
                value=valeur,
                command=self._on_change,
            )
            btn.pack(anchor="w", padx=16, pady=2)
            self._boutons.append(btn)

        ctk.CTkFrame(self, height=1, fg_color="transparent").pack(pady=(4, 6))

    def _on_change(self):
        self.grille.type_bord = self._var.get()

    def verrouiller(self, actif: bool):
        etat = "disabled" if actif else "normal"
        for btn in self._boutons:
            btn.configure(state=etat)
