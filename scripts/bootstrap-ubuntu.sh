#!/usr/bin/env bash
set -euo pipefail

sudo apt update
sudo apt install -y git docker.io docker-compose-v2
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"

echo "Docker installed. Log out and back in, then run: docker compose up --build"
