#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import customtkinter as ctk

from engine.logic import next_generation

HIST_MAX = 100
VITESSE_MIN = 100   # ms entre deux ticks (le plus rapide)
VITESSE_MAX = 1000  # ms entre deux ticks (le plus lent)


class SimPanel(ctk.CTkFrame):
    """Panneau de simulation — Play/Pause, navigation dans l'historique, vitesse."""

    def __init__(self, parent, grille_state, canvas, on_verrouiller):
        super().__init__(parent)
        self.grille = grille_state
        self.canvas = canvas
        self.on_verrouiller = on_verrouiller

        self._historique: list[list[int]] = []
        self._idx: int = 0          # génération affichée
        self._job = None            # identifiant du after() en cours
        self._en_lecture = False

        self._construire()

    # ------------------------------------------------------------------

    def _construire(self):
        # --- Bouton Play/Pause ---
        frame_gauche = ctk.CTkFrame(self, fg_color="transparent")
        frame_gauche.pack(side="left", padx=(12, 0), pady=8)

        self.btn_play = ctk.CTkButton(
            frame_gauche, text="▶  Play", width=110, command=self._toggle_play
        )
        self.btn_play.pack(pady=(0, 4))

        self.label_gen = ctk.CTkLabel(
            frame_gauche, text="Génération : 0", font=ctk.CTkFont(size=11)
        )
        self.label_gen.pack()

        # --- Slider générations ---
        frame_milieu = ctk.CTkFrame(self, fg_color="transparent")
        frame_milieu.pack(side="left", fill="x", expand=True, padx=16, pady=8)

        ctk.CTkLabel(frame_milieu, text="Historique", font=ctk.CTkFont(size=11)).pack(anchor="w")

        self.slider_gen = ctk.CTkSlider(
            frame_milieu,
            from_=0,
            to=0,
            number_of_steps=1,
            state="disabled",
            command=self._on_slider_gen,
        )
        self.slider_gen.pack(fill="x")

        self.label_hist = ctk.CTkLabel(
            frame_milieu, text="0 / 0", font=ctk.CTkFont(size=11), text_color="gray"
        )
        self.label_hist.pack(anchor="e")

        # --- Slider vitesse ---
        frame_droite = ctk.CTkFrame(self, fg_color="transparent")
        frame_droite.pack(side="right", padx=(0, 12), pady=8)

        ctk.CTkLabel(frame_droite, text="Vitesse", font=ctk.CTkFont(size=11)).pack(anchor="w")

        self.slider_vitesse = ctk.CTkSlider(
            frame_droite,
            from_=VITESSE_MIN,
            to=VITESSE_MAX,
            number_of_steps=18,
            command=lambda v: None,
        )
        self.slider_vitesse.set(300)
        self.slider_vitesse.pack()

        frame_labels_v = ctk.CTkFrame(frame_droite, fg_color="transparent")
        frame_labels_v.pack(fill="x")
        ctk.CTkLabel(frame_labels_v, text="Rapide", font=ctk.CTkFont(size=10), text_color="gray").pack(side="left")
        ctk.CTkLabel(frame_labels_v, text="Lent",   font=ctk.CTkFont(size=10), text_color="gray").pack(side="right")

    # ------------------------------------------------------------------

    def _toggle_play(self):
        if self._en_lecture:
            self._pause()
        else:
            self._play()

    def _play(self):
        if not self._historique:
            # Première mise en route : snapshot de l'état initial
            self._historique = [self.grille.cellules.copy()]
            self._idx = 0
            self._maj_slider()

        # Tronquer l'historique après la position courante (si on reprend en milieu)
        self._historique = self._historique[: self._idx + 1]
        # Mettre à jour l'entrée courante au cas où l'utilisateur aurait édité
        self._historique[-1] = self.grille.cellules.copy()

        self._en_lecture = True
        self.btn_play.configure(text="⏸  Pause")
        self.slider_gen.configure(state="disabled")
        self.on_verrouiller(True)
        self._tick()

    def _pause(self):
        if self._job is not None:
            self.after_cancel(self._job)
            self._job = None
        self._en_lecture = False
        self.btn_play.configure(text="▶  Play")
        self.slider_gen.configure(state="normal")
        self.on_verrouiller(False)

    def _tick(self):
        if len(self._historique) >= HIST_MAX:
            self._pause()
            self.label_gen.configure(text=f"Génération : {self._idx}  [limite]")
            return

        next_generation(self.grille)
        self._historique.append(self.grille.cellules.copy())
        self._idx = len(self._historique) - 1
        self._maj_slider()
        self.canvas.redessiner()

        delai = int(self.slider_vitesse.get())
        self._job = self.after(delai, self._tick)

    def _on_slider_gen(self, value):
        self._idx = int(value)
        self.grille.cellules = self._historique[self._idx].copy()
        self.canvas.redessiner()
        self._maj_label_gen()

    def _maj_slider(self):
        nb = len(self._historique)
        steps = max(1, nb - 1)
        self.slider_gen.configure(to=nb - 1, number_of_steps=steps)
        if nb > 1:
            self.slider_gen.set(self._idx)
        self.label_hist.configure(text=f"{self._idx} / {nb - 1}")
        self._maj_label_gen()

    def _maj_label_gen(self):
        self.label_gen.configure(text=f"Génération : {self._idx}")
        self.label_hist.configure(text=f"{self._idx} / {len(self._historique) - 1}")

    def reinitialiser(self):
        """Réinitialise l'historique (appelé lors d'un redimensionnement ou effacement)."""
        if self._en_lecture:
            self._pause()
        self._historique = []
        self._idx = 0
        self.slider_gen.configure(to=0, number_of_steps=1, state="disabled")
        self.slider_gen.set(0)
        self.label_gen.configure(text="Génération : 0")
        self.label_hist.configure(text="0 / 0")
