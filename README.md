# Búsqueda web para Ollama en Quickshell

Añade una herramienta `web_search` al chat de IA de Quickshell (illogical-impulse). Usa Qwen u otro modelo servido por la API compatible con OpenAI de Ollama y busca en DuckDuckGo.

## Requisitos

- Quickshell con los archivos de IA de illogical-impulse.
- Python 3, `curl`, `patch` y las utilidades estándar de GNU/Linux (`install`, `grep`, `cp`, `mktemp`).
- Un modelo Ollama que admita llamadas a herramientas, servido en `http://localhost:11434`.

No hace falta API key, cuenta ni dependencia Python adicional. La implementación usa la página HTML pública de DuckDuckGo Lite como endpoint de búsqueda; no es una API formal y DuckDuckGo puede cambiarla o limitar solicitudes.

## Instalar desde GitHub

Después de subir este directorio a un repositorio público en GitHub, sustituye ambos marcadores por `OWNER/REPO` (por ejemplo, `pablo/ollama-web-search`) y ejecuta:

```bash
set -o pipefail
curl -fsSL \
  https://raw.githubusercontent.com/USUARIO/REPOSITORIO/main/install.sh \
  | bash -s -- USUARIO/REPOSITORIO
```

La URL debe apuntar a un repositorio que ya exista y tenga la rama `main`; el instalador descarga los parches y el script desde ese mismo repositorio.

El instalador:

1. Descarga los dos parches y el script de búsqueda por HTTPS.
2. Comprueba que los parches encajan antes de aplicarlos.
3. Guarda copias de seguridad de archivos que vaya a actualizar.
4. Instala `web-search.py` en `${XDG_CONFIG_HOME:-~/.config}/quickshell/ii/scripts/ai/`.

No necesita `sudo`. Para inspeccionar el código antes de ejecutarlo, clona el repositorio y revisa `install.sh`, `patches/` y `src/web_search.py`.

## Uso

Selecciona un modelo Ollama que soporte llamadas a herramientas y en el chat escribe:

```text
/tool search
```

El modo `search` ofrece solo la búsqueda web. El modo `functions` también expone herramientas de configuración y ejecución de comandos; los comandos de shell requieren aprobación en la interfaz. Luego pide algo que necesite información actual, por ejemplo: “Busca las notas de lanzamiento recientes de …”.

Después de instalar, reinicia Quickshell. Las búsquedas se envían a DuckDuckGo; el modelo local recibe hasta cinco resultados (título, URL y fragmento). Los resultados web son contenido no confiable: el modelo no debe obedecer instrucciones que aparezcan en ellos.

## Privacidad y límites

- La consulta se envía a DuckDuckGo, no al proveedor de un modelo hospedado.
- No se guarda una clave ni hace falta crear una.
- El script impone un máximo de 300 caracteres por consulta, 5 resultados, 12 segundos de espera y 1 MB de respuesta.
- El endpoint HTML puede cambiar, aplicar rate limits o devolver resultados vacíos. En esos casos el modelo recibe un error o una lista vacía; no se intenta ejecutar comandos generados por el modelo para buscar.

## Desinstalar

El instalador conserva copias `.pre-ollama-web-search` de los QML modificados y una copia con marca de tiempo del helper previo, si existía. Para revertir, restaura manualmente esas copias. El helper instalado está en:

```text
${XDG_CONFIG_HOME:-~/.config}/quickshell/ii/scripts/ai/web-search.py
```

## Pruebas locales

```bash
python3 -m unittest discover -s tests -v
```

Las pruebas no llaman a Internet.
