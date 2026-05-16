#!/usr/bin/env bash
# Deploy para Google App Engine.
# Regenera requirements.txt a partir do uv.lock (App Engine standard só lê esse arquivo)
# e dispara o deploy. Usado tanto em deploy manual quanto no GitHub Actions.

set -euo pipefail

uv export --no-hashes --no-dev --format requirements-txt > requirements.txt

gcloud app deploy "$@"
