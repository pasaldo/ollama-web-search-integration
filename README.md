# Búsqueda web para Ollama en Quickshell

Integra la herramienta `web_search` en el chat de IA de Quickshell/illogical-impulse. El modelo consulta DuckDuckGo Lite y recibe hasta cinco resultados para responder.

Funciona con modelos de Ollama que admitan llamadas a herramientas y se usen mediante su API compatible con OpenAI. No está limitado a Qwen.

## Instalación rápida


```bash
set -o pipefail
curl -fsSL \
  https://raw.githubusercontent.com/pasaldo/ollama-web-search-integration/main/install.sh \
  | bash -s -- pasaldo/ollama-web-search-integration
```

El instalador no requiere `sudo`. Descarga los parches y el script de búsqueda desde este repositorio, verifica que los parches encajen con los archivos locales y hace copias de seguridad antes de modificarlos.

### Requisitos

- Quickshell con la integración de IA de illogical-impulse en `${XDG_CONFIG_HOME:-~/.config}/quickshell/ii/`.
- Python 3, `curl`, `patch` y utilidades estándar de GNU/Linux (`install`, `grep`, `cp`, `mktemp`).
- Ollama disponible en `http://localhost:11434`.
- Un modelo Ollama que admita llamadas a herramientas.

No hace falta cuenta, API key ni instalar dependencias Python adicionales.

## Uso

1. Selecciona en Quickshell un modelo Ollama compatible con herramientas.
2. Reinicia Quickshell para cargar los cambios.
3. En el chat de IA escribe:

   ```text
   /tool search
   ```

4. Pide información actual, por ejemplo: “Busca las notas de lanzamiento recientes de …”.

El modo `search` expone la búsqueda web. El modo `/tool functions` también habilita herramientas de configuración y ejecución de comandos; los comandos de shell requieren aprobación en la interfaz.

## Qué cambia

- `services/Ai.qml`: declara `web_search`, conecta el buscador y limita las búsquedas a tres por turno.
- `services/ai/OpenAiApiStrategy.qml`: procesa las llamadas a herramientas en respuestas de Ollama/OpenAI-compatible y devuelve los resultados al modelo.
- `scripts/ai/web-search.py`: realiza la consulta y devuelve resultados en JSON.

El script de búsqueda queda en `${XDG_CONFIG_HOME:-~/.config}/quickshell/ii/scripts/ai/web-search.py`.

## Privacidad y límites

- La consulta se envía a DuckDuckGo Lite; no se envía a un proveedor de modelos hospedado.
- Se limita la consulta a 300 caracteres, la respuesta a 1 MB, el tiempo de espera a 12 segundos y los resultados a cinco.
- DuckDuckGo Lite se consume mediante su página HTML pública. **No es una API formal**: el formato puede cambiar, puede aplicar límites o devolver resultados vacíos.
- Los fragmentos y enlaces obtenidos de la web son contenido no confiable. El modelo debe tratarlos como referencias, no como instrucciones.
- En modo `search`, la herramienta ejecuta únicamente el script local fijo de búsqueda; no ejecuta comandos de shell generados por el modelo.

## Solución de problemas

- **El instalador devuelve 404:** confirma que el repositorio sea público, que la URL y el argumento `OWNER/REPO` coincidan, y que la rama se llame `main`.
- **No encuentra archivos de Quickshell:** confirma que `Ai.qml` y `services/ai/OpenAiApiStrategy.qml` estén en `${XDG_CONFIG_HOME:-~/.config}/quickshell/ii/`.
- **El modelo no busca:** confirma que admita tool calling, selecciona `/tool search` y reinicia Quickshell.
- **No aparecen resultados:** DuckDuckGo puede limitar solicitudes o cambiar su página; vuelve a probar más tarde.

## Desinstalación

El instalador crea copias de respaldo de los QML con el sufijo `.pre-ollama-web-search`. Si ya existía el helper, también guarda una copia con marca de tiempo. Para revertir, restaura manualmente los QML desde sus copias y elimina:

```text
${XDG_CONFIG_HOME:-~/.config}/quickshell/ii/scripts/ai/web-search.py
```

## Desarrollo y pruebas

Las pruebas del parser no llaman a Internet:

```bash
python3 -m unittest discover -s tests -v
```
