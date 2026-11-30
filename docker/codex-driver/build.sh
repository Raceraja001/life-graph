#!/usr/bin/env bash
# Build the codex driver's sandbox image from the machine's own `codex`
# install -- see Dockerfile for why the binary isn't vendored in git.
#
# Only the binaries are copied. Nothing from ~/.codex (auth.json, config,
# sessions) goes into the image: the task runtime mounts the account's own
# dedicated CODEX_HOME at run time.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

# The npm package's codex.js is a launcher; the real CLI is the static musl
# binary in its platform package (vendor/<triple>/bin/codex).
bin="${CODEX_DRIVER_BIN:-}"
rg="${CODEX_DRIVER_RG:-}"
if [ -z "$bin" ]; then
    launcher="$(command -v codex || true)"
    # The worker's PATH may not carry npm's user prefix (drivers/cli_run.py
    # WELL_KNOWN_BIN_DIRS has the same fallback).
    if [ -z "$launcher" ] && [ -x "$HOME/.local/node/bin/codex" ]; then
        launcher="$HOME/.local/node/bin/codex"
    fi
    if [ -z "$launcher" ]; then
        echo "codex CLI not found on PATH -- install it first (npm i -g @openai/codex)" >&2
        exit 1
    fi
    launcher="$(readlink -f "$launcher")"
    case "$(uname -m)" in
        x86_64) triple="x86_64-unknown-linux-musl"; pkg="codex-linux-x64" ;;
        aarch64) triple="aarch64-unknown-linux-musl"; pkg="codex-linux-arm64" ;;
        *) echo "unsupported arch $(uname -m)" >&2; exit 1 ;;
    esac
    if file -b "$launcher" | grep -q ELF; then
        bin="$launcher"
    else
        root="$(dirname "$(dirname "$launcher")")"
        bin="$root/node_modules/@openai/$pkg/vendor/$triple/bin/codex"
        [ -z "$rg" ] && rg="$root/node_modules/@openai/$pkg/vendor/$triple/codex-path/rg"
    fi
fi
if [ ! -x "$bin" ]; then
    echo "codex binary not found at $bin (set CODEX_DRIVER_BIN)" >&2
    exit 1
fi
if [ -z "$rg" ] || [ ! -x "$rg" ]; then
    rg="$(command -v rg || true)"
fi
if [ -z "$rg" ]; then
    echo "rg not found (set CODEX_DRIVER_RG)" >&2
    exit 1
fi

# Codex spawns its code-mode host from next to its own binary; without it
# every run reports "Code Mode is unavailable" (checked 2026-11-30, 0.172.0).
host="$(dirname "$(readlink -f "$bin")")/codex-code-mode-host"
if [ ! -x "$host" ]; then
    echo "codex-code-mode-host not found next to $bin" >&2
    exit 1
fi

trap 'rm -f codex-bin rg-bin codex-code-mode-host-bin' EXIT
cp "$(readlink -f "$bin")" codex-bin
cp "$(readlink -f "$rg")" rg-bin
cp "$host" codex-code-mode-host-bin

image="${1:-life-graph-codex-driver:latest}"
docker build --label life-graph.keep=true -t "$image" .
echo "built $image from $bin"
