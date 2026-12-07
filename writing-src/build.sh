#!/usr/bin/env bash
# Builds an article from writing-src/<slug>/ into writing/<slug>/, the folder GitHub Pages serves.
#
#   writing-src/build.sh asking-around
#
# The page is the book's style (tools/preview.py). Graphics marked as momoProto components are
# drawn by momoProto's own Ask Product components (tools/islands), built from the private repo
# momoGoodhq/momoProto at a pinned commit. Set MOMOPROTO to an existing clone to skip the clone;
# it must have its packages installed (pnpm install).
set -euo pipefail
slug="${1:?usage: writing-src/build.sh <slug>}"
here="$(cd "$(dirname "$0")" && pwd)"
repo="$(dirname "$here")"
pin=0af9520
islands="$here/tools/islands"
mp="${MOMOPROTO:-$islands/.momoproto}"
if [ ! -d "$mp/.git" ]; then
  git clone -q git@github.com:momoGoodhq/momoProto.git "$mp"
  git -C "$mp" checkout -q "$pin"
  (cd "$mp" && npx --yes pnpm@9.15.9 install --frozen-lockfile)
fi
ln -sfn "$mp" "$islands/.mp"
ln -sfn "$mp/node_modules" "$islands/node_modules"

out="$repo/writing/$slug"
mkdir -p "$out"
python3 "$here/tools/preview.py" "$here/$slug/index.mdx" "$out/index.html" --publish="https://jgranger.github.io/writing/$slug/"
if grep -q 'data-island=' "$out/index.html"; then
  ISLANDS_OUT="$out/islands" "$mp/node_modules/.bin/vite" build --config "$islands/vite.config.mjs"
  cp "$islands/ask-product-avatar.png" "$out/islands/"
fi
echo "Built writing/$slug"
