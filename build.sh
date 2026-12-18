#!/usr/bin/env bash
# Cloudflare Pages build command: bash build.sh   (build output directory: public)
# The production branch (PRODUCTION_BRANCH, default main) builds production, which stops with an error while any owner placeholder is left on a page,
# so an unfinished site can never go live by accident. Every other branch builds the staging version:
# same pages, every one marked noindex, with placeholders highlighted for review.
set -euo pipefail
python3 -m pip install --quiet --disable-pip-version-check -r requirements.txt
TARGET=staging
case "${CF_PAGES_BRANCH:-}" in "${PRODUCTION_BRANCH:-lifespace-v2}"|main) TARGET=production ;; esac
python3 sitegen/sg_main.py --target "$TARGET" --out public
