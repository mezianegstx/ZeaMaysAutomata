#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import serial
import time


def _pack_cellules(cellules):
    taille = len(cellules)
    n_bytes = (taille + 7) // 8
    packed = bytearray(n_bytes)
    for i, bit in enumerate(cellules):
        if bit:
            packed[i // 8] |= (1 << (7 - (i % 8)))
    return bytes(packed)


def envoyer_grille(grille_state, port, baudrate=115200):
    paquet = _pack_cellules(grille_state.cellules)

    arduino = serial.Serial(port, baudrate, timeout=5)
    time.sleep(2)
    arduino.reset_input_buffer()

    arduino.write(paquet)

    ack = b''
    deadline = time.time() + 5
    while time.time() < deadline:
        octet = arduino.read(1)
        if octet == b'\x06':
            ack = octet
            break

    arduino.close()

    if ack != b'\x06':
        raise RuntimeError(f"ACK non reçu (dernier octet : {ack!r})")
