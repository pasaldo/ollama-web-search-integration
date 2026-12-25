#!/usr/bin/env bash
set -euo pipefail

REPOSITORY="${1:-}"
if [[ ! "$REPOSITORY" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]]; then
    cat >&2 <<'USAGE'
Uso:
  curl -fsSL https://raw.githubusercontent.com/USUARIO/REPOSITORIO/main/install.sh \
    | bash -s -- USUARIO/REPOSITORIO
USAGE
    exit 2
fi

for dependency in curl patch python3 install; do
    if ! command -v "$dependency" >/dev/null 2>&1; then
        echo "Falta la dependencia requerida: $dependency" >&2
        exit 1
    fi
done

BASE_URL="https://raw.githubusercontent.com/${REPOSITORY}/main"
CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
CONFIG_ROOT="$CONFIG_HOME/quickshell/ii"
SERVICE_FILE="$CONFIG_ROOT/services/Ai.qml"
STRATEGY_FILE="$CONFIG_ROOT/services/ai/OpenAiApiStrategy.qml"
SCRIPT_FILE="$CONFIG_ROOT/scripts/ai/web-search.py"

if [[ ! -f "$SERVICE_FILE" || ! -f "$STRATEGY_FILE" ]]; then
    echo "No encuentro los archivos de Quickshell en: $CONFIG_ROOT" >&2
    exit 1
fi

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

fetch() {
    curl --fail --silent --show-error --location \
        "${BASE_URL}/$1" --output "$TMP_DIR/$2"
}

fetch "patches/ai-service.patch" "ai-service.patch"
fetch "patches/openai-strategy.patch" "openai-strategy.patch"
fetch "src/web_search.py" "web-search.py"

if grep -q '"name": "web_search"' "$SERVICE_FILE" \
    && grep -q 'pendingToolCalls' "$STRATEGY_FILE"; then
    echo "La integración ya está aplicada; actualizaré el script de búsqueda."
else
    if grep -q '"name": "web_search"' "$SERVICE_FILE" \
        || grep -q 'pendingToolCalls' "$STRATEGY_FILE"; then
        echo "Detecté una instalación parcial. No cambiaré archivos; revisa las copias y vuelve a intentarlo." >&2
        exit 1
    fi
    patch --dry-run --forward -p3 -d "$CONFIG_HOME" < "$TMP_DIR/ai-service.patch" >/dev/null
    patch --dry-run --forward -p3 -d "$CONFIG_HOME" < "$TMP_DIR/openai-strategy.patch" >/dev/null
fi

mkdir -p "$(dirname "$SCRIPT_FILE")"
if [[ -e "$SCRIPT_FILE" ]]; then
    BACKUP="${SCRIPT_FILE}.backup.$(date +%Y%m%d%H%M%S)"
    cp -p "$SCRIPT_FILE" "$BACKUP"
    echo "Copia de seguridad: $BACKUP"
fi
install -m 0755 "$TMP_DIR/web-search.py" "$SCRIPT_FILE"

if ! grep -q '"name": "web_search"' "$SERVICE_FILE"; then
    patch --backup --suffix=.pre-ollama-web-search -p3 -d "$CONFIG_HOME" < "$TMP_DIR/ai-service.patch"
    patch --backup --suffix=.pre-ollama-web-search -p3 -d "$CONFIG_HOME" < "$TMP_DIR/openai-strategy.patch"
fi

echo
echo "Instalación lista."
echo "En el chat de Quickshell usa /tool search (o /tool functions)."
echo "Reinicia Quickshell para cargar los cambios."
