---
name: estudiar-unidad
description: Preparar el estudio de una unidad del curso sms-tools (Audio Signal Processing for Music Applications) — mover las últimas fotos de apuntes de Downloads a class_notes y transcribirlas, buscar los vídeos de Xavier Serra de esa unidad, leer el PDF de lectures y explicar las diapositivas una a una. Usar cuando el usuario diga "estudiar la unidad N", "prepara el tema X", "explícame las diapos de ...", o pida pasar sus apuntes de clase de una unidad.
---

# Estudiar una unidad del curso

Flujo de 4 fases para una unidad (tema) del curso. Repo: `sms-tools-materials`.
Hazlas en orden y **confirma con el usuario al acabar cada fase** antes de pasar a la siguiente.

## 0. Identificar la unidad

Si el usuario no la dice, pregúntala. Mapea número ↔ PDF ↔ slug:

| Nº | PDF en `lectures/` | slug |
|---|---|---|
| 1 | `01-Introduction.pdf` | `introduction` |
| 2 | `02-DTF.pdf` | `dft` |
| 3 | `03-Fourier-properties.pdf` | `fourier_properties` |
| 4 | `04-STFT.pdf` | `stft` |
| 5 | `05-Sinusoidal-model.pdf` | `sinusoidal` |
| 6 | `06-Harmonic-model.pdf` | `harmonic` |
| 7 | `07-Sinusoidal-plus-residual-model.pdf` | `sprmodel` |
| 8 | `08-Sound-transformations.pdf` | `transformations` |
| 9 | `09-Sound-and-music-description.pdf` | `description` |
| 10 | `10-Course-conclusion.pdf` | `conclusion` |

Mira qué existe ya (`class_notes/<slug>_notes.md`, `youtube_videos/<slug>_videos.md`,
`lectures/explanations/NN-<slug>.md`) y **no rehagas** lo que esté hecho: compleméntalo.

## 1. Fotos de apuntes → `class_notes/`

1. Lista las imágenes más recientes de `~/Downloads` (`*.jpg *.jpeg *.png *.heic`, ordenadas por fecha,
   p. ej. `ls -t ~/Downloads/*.{jpg,jpeg,png} | head -20`). Suelen ser fotos del móvil
   (`1000xxxxxx.jpg`) o `WhatsApp Image ....jpeg`.
2. **Ábrelas con Read** y quédate solo con las que sean apuntes de esta unidad (contenido coherente con
   las diapos). Ignora las que no lo sean.
3. Enseña al usuario la lista propuesta (archivo → por qué es de la unidad) y **espera su confirmación**.
4. Mueve las confirmadas a `class_notes/` con `mv` (no copia). Conserva el nombre original salvo que
   tenga espacios: en ese caso renómbralo a `<slug>_<n>.jpeg`.
5. Transcribe a `class_notes/<slug>_notes.md` siguiendo el formato de `class_notes/stft_notes.md`:
   - Cabecera con enlace al PDF de la unidad y lista de imágenes transcritas.
   - Una sección `## Page N (\`archivo.jpg\`)` por foto.
   - Subsecciones con `*(slide: Título de la diapo)*` enlazando cada nota con su diapositiva.
   - Fórmulas en LaTeX (`$$ ... $$`), `[?]` para palabras ilegibles, nada inventado.
   - Texto tachado o ajeno a la unidad: menciónalo en una cita `>` como "unrelated".

## 2. Vídeos de Xavier Serra → `youtube_videos/`

Canal: https://www.youtube.com/@XavierSerraC (curso *Audio Signal Processing for Music Applications*).
Los vídeos siguen el código `<semana><tipo><n>`: `T` = teoría, `P` = programación, `D` = demo
(p. ej. 4T1, 4P2, 4D1). La semana coincide con el número de unidad.

1. Busca los vídeos de la semana con WebSearch / WebFetch (canal, playlist del curso
   "Audio Signal Processing for Music Applications", o búsquedas tipo `"Xavier Serra" "5T1"`).
   Lo que funciona (probado en la unidad 6): `curl` a `https://www.youtube.com/results?search_query=Xavier+Serra+6T1+...`
   y parsear con `perl` los bloques `"videoRenderer":{"videoId":"…"…"title":{"runs":[{"text":"6T1 …"`
   (filtrando `ownerText` = Xavier Serra). La página del canal solo carga los 30 vídeos más recientes.
   Scripts con barras invertidas: escríbelos con Write en el scratchpad, no con heredoc en Bash.
2. Para cada vídeo intenta obtener los subtítulos (WebFetch de la página o de un servicio de transcripciones;
   si hay Python disponible y el usuario lo permite, `pip install youtube-transcript-api` en un venv del
   scratchpad). Si no hay subtítulos, resume a partir de la descripción y dilo explícitamente.
   Nota: desde 2026 el endpoint `api/timedtext` devuelve vacío sin token de navegador (unidades 5 y 6).
   **Fuente alternativa: Coursera.** El mismo curso, con los mismos vídeos y transcripciones, está en
   https://www.coursera.org/learn/audio-signal-processing (gratis en modo oyente). Las páginas de cada clase
   (`coursera.org/lecture/audio-signal-processing/<slug>-<id>`, p. ej. `harmonic-model-dKdt9`,
   `pitch-detection-Vr9du`) redirigen a la portada sin sesión iniciada, así que la transcripción requiere estar
   inscrito: pide al usuario que la copie (vídeo → pestaña *Transcript*) o, si hay una herramienta de navegador
   con su sesión de Coursera, léela desde ahí. Si YouTube también bloquea la búsqueda de vídeos, usa los
   nombres de clase de Coursera para la tabla.
3. Escribe `youtube_videos/<slug>_videos.md` con el formato de `youtube_videos/stft_videos.md`:
   - Cabecera con enlace al canal, al PDF y a las notas de clase.
   - Tabla `| Code | Video | Type |` con enlaces reales (nunca inventes URLs: si no encuentras un vídeo, ponlo como "not found").
   - Una sección por vídeo con los conceptos clave, fórmulas y ejemplos de código de sms-tools que se mencionen.

## 3. Leer el PDF de la unidad

- Extrae el texto por página: `pdftotext -layout lectures/NN-....pdf -` (poppler está instalado).
- Para diapos con gráficas o fórmulas que no salen bien en texto, renderízalas al scratchpad con
  `pdftoppm -png -r 80 -f P -l P lectures/NN-....pdf <scratchpad>/slide` y ábrelas con Read.
- Haz una lista numerada de diapos (página → título) para usarla en la fase 4.

## 4. Explicación diapo a diapo → `lectures/explanations/NN-<slug>.md`

Para **cada diapositiva** (en orden), una sección:

```markdown
## Slide P — <Título>

**What it says.** Resumen fiel del contenido de la diapo.

**Explanation.** Explicación clara: intuición, fórmulas paso a paso (LaTeX), por qué importa.

**From class notes.** Lo que el usuario apuntó sobre esta diapo (de `<slug>_notes.md`), si hay.
**From the videos.** Lo que Xavier Serra añade (código de vídeo, p. ej. 5T1), si hay.
**sms-tools.** Función / archivo relacionado en `software/models/` o `lectures/notebooks/`, si aplica.
```

Fuentes, por orden de prioridad: el propio PDF → apuntes de clase → vídeos → conocimiento propio → web.
Marca lo que no salga de los materiales del curso como `*(own explanation)*` o con el enlace web usado.
Diapos de portada / índice: agrúpalas en una línea, sin sección propia.

Cabecera del archivo: título de la unidad y enlaces a PDF, notas y vídeos. Al final, una sección
`## Key takeaways` con 5–8 puntos.

## Reglas generales

- Los `.md` del repo van **en inglés** (como los existentes); la conversación con el usuario, en español.
- Enlaces relativos entre archivos (`../lectures/...`, `../class_notes/...`).
- No inventes contenido de fotos, vídeos ni referencias. Si algo no se pudo verificar, dilo.
- No hagas commit salvo que el usuario lo pida. Si lo pide, un commit por fase con mensaje descriptivo
  (p. ej. "Add sinusoidal model class notes transcription").
