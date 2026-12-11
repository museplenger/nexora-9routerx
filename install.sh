#!/bin/sh
set -e
docker run -d --name nexora-9routerx --network host -v "$PWD/data:/data" --restart unless-stopped ghcr.io/museplenger/9routerx:latest
echo "Dashboard: http://127.0.0.1:20128"
