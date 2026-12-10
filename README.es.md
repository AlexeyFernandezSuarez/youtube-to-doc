# youtube-to-doc

> Convierte vídeos y playlists de YouTube en documentos de estudio pulidos en **PDF**
> (por defecto) o **DOCX** — como comando + skill reutilizable para **OpenCode**, y
> compatible con **Claude Code** y cualquier harness que entienda el formato
> *Agent Skills* (`SKILL.md`).

[English](README.md) · [Español](README.es.md) · [Licencia: MIT](LICENSE)

```text
/youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI
/youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI https://www.youtube.com/watch?v=Hme1ezxmvUY https://www.youtube.com/watch?v=VtTTsowFovk
/youtube-to-doc https://www.youtube.com/playlist?list=PLPu5qT0kkOU0
/youtube-to-doc <url> --lang=en --format=docx
/youtube-to-doc --help
```

## Qué obtienes

- **Un documento desde varias fuentes**: varias URLs de vídeo, IDs de vídeo o una playlist
  completa — analizadas juntas y unidas en un único documento coherente. Los vídeos **no**
  necesitan pertenecer a la misma playlist (p. ej. las tres clases sueltas de un curso).
- **Español por defecto**, aunque el vídeo esté en otro idioma. Opción `--lang=<code>` para
  cualquier otro idioma de salida.
- **PDF por defecto**, opción `--format=docx` (vía [pandoc]).
- **Índice con números de página reales** (construcción a dos pasadas: se renderiza, se
  miden las páginas y se rellena el índice con los números auténticos).
- **Portada con atribución**: URL(s) de origen, título, canal, fecha y duración.
- **Capturas** de los vídeos (1280×720, con enfoque) y pies de foto veraces.
- **Todos los comandos, acciones slash y atajos** explicados («para qué sirven») con un
  ejemplo, en cajas dedicadas (Courier New).
- **Sin contenido comercial**: las promociones de cursos/herramientas de pago, precios,
  fechas de matrícula, patrocinios, cupones y llamadas a la acción no llegan al documento —
  solo el tema técnico.
- **Contenido técnico fuera del tema, marcado**: observaciones técnicas valiosas fuera del
  tema principal aparecen en una caja pálida **💡 EXTRA**.
- **La salida siempre va a la carpeta de descargas** del sistema (carpeta conocida de
  Windows / `~/Downloads`), resuelta automáticamente — nunca te preguntan dónde guardar.
- **Sin basura temporal**: la carpeta de trabajo (vídeo, audio, fotogramas, transcripciones,
  HTML intermedio — varios GB con facilidad) se borra al entregar el documento, y también se
  limpian los restos de ejecuciones interrumpidas.
- **`--help`**: el comando responde con el uso completo y ejemplos, y se detiene.

## Requisitos

| Herramienta | Para qué | Instalación |
| --- | --- | --- |
| [yt-dlp] | metadatos, subtítulos, descarga de vídeo | `pip install -U yt-dlp` · `brew install yt-dlp` |
| [ffmpeg] | extracción de capturas | `winget install Gyan.FFmpeg` · `brew install ffmpeg` · `sudo apt install ffmpeg` |
| Python 3.10+ | script de construcción | [python.org](https://www.python.org/downloads/) |
| `pypdf` | medición de páginas/índice del PDF | `pip install pypdf` |
| Chrome / Chromium / Edge | impresión HTML → PDF | instalado en la mayoría de sistemas (o define `YTD_CHROME`) |
| [pandoc] *(opcional)* | **solo** para `--format=docx` | `winget install JohnMacFarlane.Pandoc` · `brew install pandoc` |

## Instalación

El repositorio contiene un skill (`skills/youtube-to-doc/`) y un comando slash
(`commands/opencode.md` para OpenCode, `commands/claude.md` para Claude Code). Instala ambos.

```bash
git clone https://github.com/AlexeyFernandezSuarez/youtube-to-doc.git
```

### OpenCode (V2)

Especificaciones: [Commands](https://opencode.ai/v2/docs/commands) · [Skills](https://opencode.ai/v2/docs/skills)

**1. Skill** — elige una opción:

```bash
# a) Global (todos los proyectos)
cp -r youtube-to-doc/skills/youtube-to-doc ~/.config/opencode/skills/

# b) Solo para un proyecto
cp -r youtube-to-doc/skills/youtube-to-doc .opencode/skills/

# c) Referenciar el clone desde opencode.json — sin copiar:
```

```jsonc
// opencode.json(c)
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["C:/ruta/a/youtube-to-doc/skills"]
}
```

```jsonc
// …o cargarlo como catálogo HTTP directamente desde GitHub (sin clonar):
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["https://raw.githubusercontent.com/AlexeyFernandezSuarez/youtube-to-doc/main/skills/"]
}
```

**2. Comando** — copia el fichero del comando:

```bash
# Global
cp youtube-to-doc/commands/opencode.md ~/.config/opencode/commands/youtube-to-doc.md
# o a nivel de proyecto
cp youtube-to-doc/commands/opencode.md .opencode/commands/youtube-to-doc.md
```

Ambas ubicaciones están documentadas en la especificación de comandos de OpenCode; los
ficheros de proyecto anulan a los globales y OpenCode los recarga en caliente (sin
reiniciar).

### Claude Code

```bash
cp -r youtube-to-doc/skills/youtube-to-doc .claude/skills/     # o ~/.claude/skills/
cp youtube-to-doc/commands/claude.md .claude/commands/youtube-to-doc.md   # o ~/.claude/commands/
```

### Otros harnesses (Cursor, Codex, agents CLI…)

Cualquier harness que descubra ficheros `SKILL.md` sirve: coloca
`skills/youtube-to-doc/` donde ese harness busque skills — habitualmente
`.agents/skills/`, `~/.agents/skills/` o el equivalente del proveedor — e invócalo con los
mismos argumentos de abajo. OpenCode también escanea `.claude/skills` y `.agents/skills`,
asi que esas rutas también funcionan allí.

## Uso

```text
/youtube-to-doc <fuente...> [--lang=<code>] [--format=<pdf|docx>] [--help]
```

| Argumento | Requerido | Descripción |
| --- | --- | --- |
| `<fuente...>` | ✅ | Una o más URLs de vídeo/playlist o IDs de vídeo de 11 caracteres, separadas por espacios o comas. Sirve cualquier URL compatible con yt-dlp. |
| `--lang=<code>` | ❌ | Idioma de salida. **Por defecto `es` (español)**, sea cual sea el idioma del vídeo. |
| `--format=<pdf\|docx>` | ❌ | Formato de salida. **Por defecto `pdf`.** `docx` requiere pandoc. |
| `--help`, `-h` | — | Muestra la ayuda completa y sale sin ejecutar nada. |

Ejemplos:

```text
# Un solo vídeo
/youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI
# Tres vídeos sueltos de un curso (sin playlist) — se analizan juntos
/youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI https://www.youtube.com/watch?v=Hme1ezxmvUY https://www.youtube.com/watch?v=VtTTsowFovk
# Una playlist completa
/youtube-to-doc https://www.youtube.com/playlist?list=PLPu5qT0kkOU0
# Otro idioma o formato de salida (también vale un ID de vídeo de 11 caracteres)
/youtube-to-doc JYEOL63z2uI --lang=en
/youtube-to-doc https://www.youtube.com/watch?v=JYEOL63z2uI --format=docx
/youtube-to-doc --help
```

La respuesta final es un resumen de 3–5 líneas: ruta completa en Descargas, formato,
idioma y número de páginas.

### Salida

El documento se escribe siempre en la carpeta de **Descargas** por defecto del sistema
operativo:

- Windows: la carpeta conocida de Descargas registrada (también en configuraciones con
  OneDrive)
- macOS / Linux: `~/Downloads` (o `XDG_DOWNLOAD_DIR`)

El nombre del fichero sale de los campos `output`/`title` del manifiesto
(p. ej. `Curso_X_2026_Junio.pdf`).

## Política de contenido

Las charlas gratuitas de YouTube mezclan enseñanza y venta. El pipeline se queda con la
enseñanza:

- **Se excluye**: promoción de cursos/másteres de pago, precios, fechas de matrícula,
  descuentos y códigos cupón, menciones de patrocinio, enlaces de afiliado, llamadas a la
  acción (suscríbete/like), anécdotas no técnicas. Antes de renderizar se hace un barrido
  buscando restos promocionales.
- **Se incluye**: todo lo técnico del tema del vídeo — conceptos, demos, comandos,
  comparativas, decisiones, resultados.
- **Se incluye pero se marca**: observaciones técnicas valiosas *fuera* del tema principal
  van a cajas pálidas **💡 EXTRA** (`[[EXTRA:título§cuerpo]]`), escasas y autónomas — nunca
  promocionales.

Detalles: [`skills/youtube-to-doc/references/content-rules.md`](skills/youtube-to-doc/references/content-rules.md).

## Cómo funciona

El skill dirige un pipeline de 8 fases (`references/workflow.md`):

1. **Resolver fuentes** — entradas de playlist + metadatos por vídeo con `yt-dlp`.
2. **Transcripciones** — subtítulos (`--write-subs --write-auto-subs`) limpiados a líneas
   con marca de tiempo por `build.py transcript`.
3. **Analizar** — esquema por vídeo: secciones, marcas de tiempo, segmentos de anuncio a
   omitir, candidatos a EXTRA y momentos para capturas (transcripciones largas se trocean;
   subagentes opcionales).
4. **Capturas** — fotogramas con `ffmpeg` a 1280×720, verificados visualmente y con pies
   veraces.
5. **Escribir partes** — fragmentos HTML compactos con una mini-sintaxis
   (`{{IMG:}}`, `[[C:]]`, `[[S:]]`, `[[K:]]`, `[[EXTRA:]]`).
6. **Construir** — `scripts/build.py` genera portada e índice automáticamente e imprime
   estadísticas.
7. **Verificar** — índice 100 % resuelto, ningún marcador sin expandir, cifras de páginas e
   imágenes verosímiles.
8. **Limpiar** — se borra la carpeta de trabajo (`build.py cleanup`) y se barren los restos
   `ytd_*` de ejecuciones anteriores (`cleanup --stale --days 1`).

`scripts/build.py` es autónomo (solo stdlib + pypdf):

```bash
python scripts/build.py build --manifest manifest.json [--format pdf|docx] [--lang es]
python scripts/build.py transcript captions.vtt          # .vtt/.srt → texto [MM:SS]
python scripts/build.py verify documento.pdf             # páginas · imágenes · tamaño
python scripts/build.py cleanup <carpeta-de-trabajo>     # borra los temporales de la sesión
python scripts/build.py cleanup --stale --days 1         # barre restos antiguos
python scripts/build.py --help
```

`cleanup` solo actúa dentro de la carpeta temporal del sistema e imprime el espacio liberado;
`--dry-run` lista sin borrar y `--force` salta las comprobaciones de seguridad.

Variables de entorno (avanzado/pruebas): `YTD_CHROME` (ruta del navegador), `YTD_PANDOC`
(ruta de pandoc), `YTD_OUT_DIR` (carpeta de salida — **por defecto es Descargas; no la
cambies en uso normal**).

## Optimización de tokens

Diseñado para minimizar el uso del modelo sin perder rigor:

- El skill trae un **renderizador ya escrito** — el modelo nunca redacta boilerplate HTML,
  CSS, portada ni índice, solo partes de contenido compactas.
- **Primero subtítulos**: la transcripción se obtiene sin descargar el vídeo; los fotogramas
  solo se extraen para las capturas que se usan (y `--download-sections` para sueltas).
- **Notas de esquema compactas** en lugar de releer transcripciones crudas; las largas se
  analizan por trozos (opcionalmente con subagentes).
- El builder devuelve **estadísticas pequeñas** (páginas, imágenes, índice sin resolver) en
  lugar de que el modelo relea el HTML/PDF generado.
- Los skills se cargan perezosamente: OpenCode solo anuncia la descripción corta e inyecta
  las instrucciones al invocar el skill.

## Estructura del repositorio

```text
youtube-to-doc/
├── README.md                     # este archivo (inglés)
├── README.es.md                  # español
├── LICENSE                       # MIT
├── commands/
│   ├── opencode.md               # /youtube-to-doc para OpenCode V2
│   └── claude.md                 # /youtube-to-doc para Claude Code
├── skills/
│   ├── index.json                # catálogo HTTP (URL de skills de OpenCode)
│   └── youtube-to-doc/
│       ├── SKILL.md              # punto de entrada del skill (inglés)
│       ├── references/
│       │   ├── help.md           # texto de --help
│       │   ├── workflow.md       # pipeline paso a paso
│       │   ├── content-rules.md  # política de inclusión/exclusión + EXTRA
│       │   └── markup.md         # sintaxis compacta + HTML permitido
│       └── scripts/
│           └── build.py          # partes + manifest → HTML → PDF/DOCX
└── examples/                     # documento de prueba (ejercita toda la sintaxis)
    ├── manifest.json
    ├── p1.html · p2.html
    ├── captions.vtt
    └── shots/sample.jpg
```

### Probarlo sin YouTube

```bash
python skills/youtube-to-doc/scripts/build.py build --manifest examples/manifest.json
# → <Downloads>/YTD_Example.pdf
```

## Compatibilidad

| Harness | Comando | Skill | Notas |
| --- | --- | --- | --- |
| OpenCode V2 | ✅ `commands/opencode.md` | ✅ ruta, array de config o catálogo HTTP | specs: [commands](https://opencode.ai/v2/docs/commands) · [skills](https://opencode.ai/v2/docs/skills) |
| Claude Code | ✅ `commands/claude.md` | ✅ `.claude/skills/` | también lo lee OpenCode |
| Otros harnesses con `SKILL.md` | ⚙️ según el harness | ✅ misma carpeta | convención `.agents/skills/` |

## Legal y ética

Esta herramienta está pensada para **apuntes personales** de vídeos públicos. El documento
generado credita al creador y enlaza la fuente. Sé un buen ciudadano:

- Respeta los Términos de Servicio de YouTube y la ley de copyright de tu jurisdicción.
- No republicues documentos generados (ni sus capturas) como producto propio; no los uses
  como material de formación comercial sin permiso.
- Las descargas con yt-dlp se rigen por las mismas reglas: prefiere subtítulos y extrae
  solo los fotogramas que necesites.

## Licencia

[MIT](LICENSE) © 2026 the youtube-to-doc contributors.

[pandoc]: https://pandoc.org
[yt-dlp]: https://github.com/yt-dlp/yt-dlp
[ffmpeg]: https://ffmpeg.org
