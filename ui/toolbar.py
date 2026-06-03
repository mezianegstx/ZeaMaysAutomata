#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import customtkinter as ctk
from patterns.patterns import PATTERNS

DIM_MIN = 1
DIM_MAX = 32


class DimPanel(ctk.CTkFrame):
    """Menu Dimensions — sliders largeur/hauteur et bouton Appliquer."""

    def __init__(self, parent, grille_state, on_resize=None):
        super().__init__(parent)
        self.grille = grille_state
        self.on_resize = on_resize

        self._construire()

    def _construire(self):
        ctk.CTkLabel(self, text="Dimensions", font=ctk.CTkFont(size=14, weight="bold")).pack(
            pady=(10, 6), padx=12
        )

        self._construire_slider("Largeur", self.grille.largeur, "_slider_l", "_label_l")
        self._construire_slider("Hauteur", self.grille.hauteur, "_slider_h", "_label_h")

        self.btn_appliquer = ctk.CTkButton(self, text="Appliquer", command=self._appliquer,
                                           state="disabled")
        self.btn_appliquer.pack(fill="x", padx=12, pady=(4, 10))

        self._slider_l.configure(state="disabled")
        self._slider_h.configure(state="disabled")

    def _construire_slider(self, label: str, valeur_init: int, attr_slider: str, attr_label: str):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(fill="x", padx=12, pady=(0, 4))

        ctk.CTkLabel(frame, text=label, width=60, anchor="w").pack(side="left")

        lbl_val = ctk.CTkLabel(frame, text=str(valeur_init), width=28, anchor="e")
        lbl_val.pack(side="right")

        slider = ctk.CTkSlider(
            frame,
            from_=DIM_MIN,
            to=DIM_MAX,
            number_of_steps=DIM_MAX - DIM_MIN,
            command=lambda v, l=lbl_val: l.configure(text=str(int(v))),
        )
        slider.set(valeur_init)
        slider.pack(side="left", fill="x", expand=True, padx=(6, 6))

        setattr(self, attr_slider, slider)
        setattr(self, attr_label, lbl_val)

    def _appliquer(self):
        nouvelle_largeur = int(self._slider_l.get())
        nouvelle_hauteur = int(self._slider_h.get())

        if nouvelle_largeur == self.grille.largeur and nouvelle_hauteur == self.grille.hauteur:
            return

        self.grille.largeur = nouvelle_largeur
        self.grille.hauteur = nouvelle_hauteur
        self.grille.cellules = [0] * (nouvelle_largeur * nouvelle_hauteur)
        self.grille.pattern_selectionne = None

        if self.on_resize:
            self.on_resize()

    def verrouiller(self, actif: bool):
        pass  # dimensions fixes — toujours désactivé


class DrawPanel(ctk.CTkFrame):
    """Menu Dessin — patterns, effacer et aléatoire."""

    def __init__(self, parent, grille_state, on_grille_change=None):
        super().__init__(parent)
        self.grille = grille_state
        self.on_grille_change = on_grille_change

        self._construire()

    def _construire(self):
        ctk.CTkLabel(self, text="Dessin", font=ctk.CTkFont(size=14, weight="bold")).pack(
            pady=(10, 6), padx=12
        )

        self.listbox = ctk.CTkScrollableFrame(self, height=140)
        self.listbox.pack(fill="x", padx=12, pady=(0, 8))

        self.boutons_pattern: list[ctk.CTkButton] = []
        for nom in PATTERNS:
            btn = ctk.CTkButton(
                self.listbox,
                text=nom,
                anchor="w",
                fg_color="transparent",
                hover_color="#2a2a2a",
                command=lambda n=nom: self._selectionner_pattern(n),
            )
            btn.pack(fill="x", pady=2)
            self.boutons_pattern.append(btn)

        ctk.CTkFrame(self, height=1, fg_color="#444444").pack(fill="x", padx=12, pady=4)

        self.btn_effacer = ctk.CTkButton(self, text="Effacer", command=self._effacer)
        self.btn_effacer.pack(fill="x", padx=12, pady=(4, 4))

        self.btn_aleatoire = ctk.CTkButton(self, text="Aléatoire", command=self._aleatoire)
        self.btn_aleatoire.pack(fill="x", padx=12, pady=(0, 10))

    def _selectionner_pattern(self, nom: str):
        self.grille.pattern_selectionne = nom

    def _effacer(self):
        self.grille.cellules = [0] * (self.grille.largeur * self.grille.hauteur)
        self.grille.pattern_selectionne = None
        if self.on_grille_change:
            self.on_grille_change()

    def _aleatoire(self):
        import random
        self.grille.cellules = [
            random.randint(0, 1)
            for _ in range(self.grille.largeur * self.grille.hauteur)
        ]
        if self.on_grille_change:
            self.on_grille_change()

    def verrouiller(self, actif: bool):
        state = "disabled" if actif else "normal"
        for btn in self.boutons_pattern:
            btn.configure(state=state)
        self.btn_effacer.configure(state=state)
        self.btn_aleatoire.configure(state=state)
