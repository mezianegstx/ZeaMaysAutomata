#!/usr/bin/env bash
# -*- coding: utf-8 -*-
# Installation des dépendances directement dans l'environnement Python système (sans venv)

set -e

pip install --upgrade pip --break-system-packages
pip install customtkinter pyserial --break-system-packages

echo "Installation terminée. Lancez : python3 main.py"
