#!/usr/bin/env bash
# -*- coding: utf-8 -*-
# Installation des dépendances directement dans l'environnement Python système (sans venv)

set -e

pip install --upgrade pip
pip install customtkinter pyserial

echo "Installation terminée. Lancez : python3 main.py"
