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
        ctk.CTkLabel(self, text="Arduino", font=ctk.CTkFont(size=14, weight="bold")).pack(
            pady=(10, 6), padx=12
        )

        # Sélecteur de port
        ctk.CTkLabel(self, text="Port série", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=12)

        frame_combo = ctk.CTkFrame(self, fg_color="transparent")
        frame_combo.pack(fill="x", padx=12, pady=(2, 6))

        self.combo_port = ctk.CTkComboBox(frame_combo, values=["—"], state="readonly")
        self.combo_port.pack(side="left", fill="x", expand=True)

        self.btn_rafraichir = ctk.CTkButton(
            frame_combo, text="↻", width=32, command=self.rafraichir_ports
        )
        self.btn_rafraichir.pack(side="left", padx=(6, 0))

        # Dimensions
        self.label_dimensions = ctk.CTkLabel(
            self,
            text=f"Grille : {self.grille.largeur} × {self.grille.hauteur}",
            font=ctk.CTkFont(size=12),
        )
        self.label_dimensions.pack(anchor="w", padx=12, pady=(0, 6))

        # Statut
        self.label_statut = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=11), text_color="gray"
        )
        self.label_statut.pack(padx=12)

        # Bouton d'envoi en bas
        self.btn_envoyer = ctk.CTkButton(
            self,
            text="Envoyer à l'Arduino  →",
            height=40,
            font=ctk.CTkFont(size=13),
            command=self.envoyer,
        )
        self.btn_envoyer.pack(fill="x", padx=12, pady=(6, 10))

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
