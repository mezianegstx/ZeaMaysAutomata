#!/usr/bin/env bash
# -*- coding: utf-8 -*-
# Installation de l'environnement virtuel et des dépendances (Linux/macOS)

set -e

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Installation terminée. Lancez : source .venv/bin/activate && python main.py"
