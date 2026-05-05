#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import customtkinter as ctk
from serial.tools import list_ports

MOTS_CLES_ARDUINO = ("arduino", "ch340", "ch341", "cp210", "ftdi", "acm", "usbserial")


class SendPanel(ctk.CTkFrame):
    """Zone Envoyer — port série détecté et envoi à l'Arduino."""

    def __init__(self, parent, grille_state):
        super().__init__(parent)
        self.grille = grille_state

        self._construire()
        self.rafraichir_ports()

    def _construire(self):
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
        self.label_statut.pack(side="right", padx=(0, 16))

        # Sélecteur de port à gauche
        frame_port = ctk.CTkFrame(self, fg_color="transparent")
        frame_port.pack(side="left", padx=(12, 0), pady=8)

        ctk.CTkLabel(frame_port, text="Port série", font=ctk.CTkFont(size=12)).pack(anchor="w")

        frame_combo = ctk.CTkFrame(frame_port, fg_color="transparent")
        frame_combo.pack(anchor="w")

        self.combo_port = ctk.CTkComboBox(frame_combo, width=220, values=["—"], state="readonly")
        self.combo_port.pack(side="left")

        self.btn_rafraichir = ctk.CTkButton(
            frame_combo, text="↻", width=32, command=self.rafraichir_ports
        )
        self.btn_rafraichir.pack(side="left", padx=(6, 0))

        # Dimensions
        self.label_dimensions = ctk.CTkLabel(
            frame_port,
            text=f"Grille : {self.grille.largeur} × {self.grille.hauteur}",
            font=ctk.CTkFont(size=12),
        )
        self.label_dimensions.pack(anchor="w", pady=(2, 0))

    def rafraichir_ports(self):
        """Liste les ports disponibles et pré-sélectionne un Arduino si trouvé."""
        ports = list_ports.comports()
        noms = [p.device for p in ports]

        if not noms:
            self.combo_port.configure(values=["—"])
            self.combo_port.set("—")
            return

        self.combo_port.configure(values=noms)

        # Pré-sélection : premier port dont la description évoque un Arduino
        for port in ports:
            desc = (port.description or "").lower()
            if any(mot in desc for mot in MOTS_CLES_ARDUINO):
                self.combo_port.set(port.device)
                return

        self.combo_port.set(noms[0])

    def port_selectionne(self) -> str | None:
        """Retourne le port actuellement sélectionné, ou None si aucun."""
        valeur = self.combo_port.get()
        return None if valeur == "—" else valeur

    def verrouiller(self, actif: bool):
        state = "disabled" if actif else "normal"
        self.btn_envoyer.configure(state=state)
        self.btn_rafraichir.configure(state=state)
        self.combo_port.configure(state="disabled" if actif else "readonly")

    def envoyer(self):
        """Envoie le paquet série à l'Arduino et attend l'ACK."""
        pass
