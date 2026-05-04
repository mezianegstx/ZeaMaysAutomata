#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import customtkinter as ctk


class SendPanel(ctk.CTkFrame):
    """Zone Envoyer — port série détecté et envoi à l'Arduino."""

    def __init__(self, parent, grille_state):
        super().__init__(parent)
        self.grille = grille_state
        self.port_detecte: str | None = None

        self._construire()
        self.detecter_port()

    def _construire(self):
        # Ligne d'infos : port + dimensions
        self.frame_infos = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_infos.pack(side="left", fill="y", padx=(12, 0), pady=8)

        self.label_port = ctk.CTkLabel(
            self.frame_infos, text="Port : —", font=ctk.CTkFont(size=12)
        )
        self.label_port.pack(anchor="w")

        self.label_dimensions = ctk.CTkLabel(
            self.frame_infos,
            text=f"Grille : {self.grille.largeur} × {self.grille.hauteur}",
            font=ctk.CTkFont(size=12),
        )
        self.label_dimensions.pack(anchor="w")

        # Bouton d'envoi à droite
        self.btn_envoyer = ctk.CTkButton(
            self,
            text="Envoyer à l'Arduino",
            width=200,
            command=self.envoyer,
        )
        self.btn_envoyer.pack(side="right", padx=12, pady=8)

        # Label de statut centré
        self.label_statut = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=11), text_color="gray"
        )
        self.label_statut.pack(side="left", padx=16)

    def envoyer(self):
        """Envoie le paquet série à l'Arduino et attend l'ACK."""
        pass

    def detecter_port(self):
        """Détecte automatiquement le port série de l'Arduino."""
        pass
