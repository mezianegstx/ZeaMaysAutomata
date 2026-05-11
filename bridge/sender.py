#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import serial
import struct
import time


def envoyer_grille(grille_state, port, baudrate=9600):
    """Envoie la grille à l'Arduino via port série et attend l'ACK (0x06).

    Format du paquet :
        [ largeur : uint16 (2 bytes, little-endian)
        | hauteur : uint16 (2 bytes, little-endian)
        | cellules : N bytes (0 ou 1, ligne par ligne) ]
    """
    arduino = serial.Serial(port, baudrate)
    time.sleep(2)

    hauteur = grille_state.hauteur
    largeur = grille_state.largeur
    taille = hauteur * largeur
    cellules_bytes = bytes(grille_state.cellules)

    format_pack = f'<hh{taille}s'
    paquet = struct.pack(format_pack, hauteur, largeur, cellules_bytes)
    arduino.write(paquet)
    time.sleep(0.1)

    while arduino.in_waiting > 0:
        ligne = arduino.readline().decode('utf-8').strip()
        if ligne:
            print(f"Arduino dit : {ligne}")

    arduino.close()
