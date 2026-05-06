#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import customtkinter as ctk
from tkinter import filedialog, messagebox


class FilePanel(ctk.CTkFrame):
    """Zone Import/Export — chargement et sauvegarde de grilles JSON."""

    def __init__(self, parent, grille_state, on_grille_change=None):
        super().__init__(parent)
        self.grille = grille_state
        self.on_grille_change = on_grille_change

        self._construire()

    def _construire(self):
        ctk.CTkLabel(self, text="Fichier", font=ctk.CTkFont(size=14, weight="bold")).pack(
            pady=(10, 6), padx=12
        )

        self.btn_importer = ctk.CTkButton(self, text="Importer", command=self.importer)
        self.btn_importer.pack(fill="x", padx=12, pady=(0, 6))

        self.btn_exporter = ctk.CTkButton(self, text="Exporter", command=self.exporter)
        self.btn_exporter.pack(fill="x", padx=12, pady=(0, 10))

        # Label de statut (chemin du dernier fichier utilisé)
        self.label_statut = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=11), text_color="gray"
        )
        self.label_statut.pack(pady=(0, 8), padx=12)

    def verrouiller(self, actif: bool):
        state = "disabled" if actif else "normal"
        self.btn_importer.configure(state=state)
        self.btn_exporter.configure(state=state)

    def importer(self):
        """Charge une grille depuis un fichier CSV."""
        chemin = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if not chemin:
            return

        with open(chemin, newline="") as f:
            lignes = [row for row in csv.reader(f) if row]

        # Vérification : fichier non vide
        if not lignes:
            messagebox.showerror("Format invalide", "Le fichier est vide.")
            return

        largeur = len(lignes[0])

        # Vérification : toutes les lignes ont la même longueur et ne contiennent que 0 ou 1
        for i, ligne in enumerate(lignes):
            if len(ligne) != largeur:
                messagebox.showerror(
                    "Format invalide",
                    f"La ligne {i + 1} a {len(ligne)} colonne(s) au lieu de {largeur}.\n"
                    "La grille doit être un rectangle."
                )
                return
            if any(v not in ("0", "1") for v in ligne):
                messagebox.showerror(
                    "Format invalide",
                    f"La ligne {i + 1} contient des valeurs autres que 0 et 1."
                )
                return

        hauteur = len(lignes)

        # Vérification : dimensions dans les limites
        if largeur > 32 or hauteur > 32:
            messagebox.showerror(
                "Grille trop grande",
                f"La grille fait {largeur} × {hauteur}.\n"
                "La taille maximale autorisée est 32 × 32."
            )
            return

        self.grille.hauteur = hauteur
        self.grille.largeur = largeur
        self.grille.cellules = [int(v) for ligne in lignes for v in ligne]
        self.grille.pattern_selectionne = None

        if self.on_grille_change:
            self.on_grille_change()

        self.label_statut.configure(text=chemin.split("/")[-1])

    def exporter(self):
        """Sauvegarde la grille actuelle dans un fichier CSV."""
        chemin = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
        )
        if not chemin:
            return

        with open(chemin, "w", newline="") as f:
            writer = csv.writer(f)
            for y in range(self.grille.hauteur):
                debut = y * self.grille.largeur
                writer.writerow(self.grille.cellules[debut : debut + self.grille.largeur])

        self.label_statut.configure(text=chemin.split("/")[-1])
