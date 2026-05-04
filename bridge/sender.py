#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import serial


def envoyer_grille(grille_state, port, baudrate=9600):
    """Envoie la grille à l'Arduino via port série et attend l'ACK (0x06).

    Format du paquet :
        [ largeur : uint16 (2 bytes, big-endian)
        | hauteur : uint16 (2 bytes, big-endian)
        | cellules : N bytes (0 ou 1, ligne par ligne) ]
    """
    pass
