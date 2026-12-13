# Transformaciones en sms-tools

Funciones de `smstools/transformations/` (sms-tools 1.2).

## Tabla resumen

| Transformación | Función | Modelo | Frecuencia | Magnitud | Fase | Estocástico | Duración | Variable en el tiempo |
|---|---|---|---|---|---|---|---|---|
| **Filtrado STFT** | `stftFiltering` | STFT | — | ✔ (suma un filtro en dB a cada bin) | Se conserva la original | — | — | No (filtro fijo) |
| **Morph STFT** | `stftMorph` | STFT | — | ✔ (mezcla la magnitud de x1 con la de x2 suavizada) | Se conserva la de x1 | — | — | No (`balancef` y `smoothf` fijos) |
| **Escalado de frecuencia de sinusoides** | `sineFreqScaling` | Sinusoidal | ✔ (× factor) | — (los formantes se mueven con el pitch) | Se regenera | — | — | Sí (pares tiempo-valor) |
| **Escalado temporal de sinusoides** | `sineTimeScaling` | Sinusoidal | Se repiten o saltan frames | Igual | Se regenera | — | ✔ | Sí |
| **Escalado/estiramiento de armónicos** | `harmonicFreqScaling` | Armónico | ✔ (`freqScaling`, `freqStretching` → inarmonicidad) | Solo si `timbrePreservation = 1` (re-muestrea la envolvente) | Se regenera | — | — | Sí (escala y estiramiento) |
| **Escalado temporal estocástico** | `stochasticTimeScale` | Estocástico | — | — | — | ✔ (estira la envolvente) | ✔ | Sí |
| **Escalado temporal HPS** | `hpsTimeScale` | HPS | Se repiten o saltan frames | Igual | Se regenera | ✔ (mismos frames) | ✔ | Sí |
| **Morph HPS** | `hpsMorph` | HPS (2 sonidos) | ✔ (interpola f entre los dos sonidos) | ✔ (interpola magnitudes) | Se regenera | ✔ (interpola envolventes) | — (duración del sonido 1) | Sí (tres factores independientes) |

"Se regenera" significa que las transformaciones basadas en modelos descartan la fase original y se sintetiza con `phase = np.array([])`: la síntesis reconstruye la fase integrando la frecuencia. Por eso no hay incoherencias de fase al cambiar f o el tiempo.

## Formato de los parámetros variables en el tiempo

Los arrays son pares `(tiempo, valor)` y el tiempo es **relativo**: se normaliza por el último tiempo.

| Array | Significado | ¿Variante? |
|---|---|---|
| `freqScaling = [0, 1.6, 1, 1.6]` | ×1.6 de principio a fin | No |
| `freqScaling = [0, 1.0, 1, 1.3]` | Rampa desde el original hasta ×1.3 | Sí |
| `timeScaling = [0, 0, 1, 2]` | Duración ×2 a velocidad constante | No |
| `timeScaling = [0, 0, 0.5, 0.5, 1, 1.5]` | Primera mitad normal y segunda mitad ×2 más lenta | Sí |

En `timeScaling` lo que cuenta es la **pendiente** entre puntos: si es constante, el estiramiento es uniforme.

## Notas

- **`timbrePreservation`:** con 1 se conservan los formantes y suena a la misma persona con otro tono. Con 0 los formantes se mueven con el pitch y suena "encogida" o como una ardilla.
- **`stocf`** solo afecta a la parte estocástica. La parte armónica sale idéntica con cualquier `stocf`.
- **Fallo en sms-tools ≥ 1.2:** `harmonicModelAnal` pone `hmag = 0` (dB) en los armónicos inactivos, y `harmonicFreqScaling` con `timbrePreservation = 1` usa `hmag[:, -1]` como valor de la envolvente en fs/2. Al transponer hacia arriba aparecen armónicos agudos a casi 0 dB, que se oyen como un siseo o silbido. Se introdujo en el commit `2ffabcd` (18-03-2026). Arreglo, justo después del análisis:

  ```python
  hmag = np.where(hfreq > 0, hmag, -100.0)
  ```

- **Escalado temporal:** `sineTimeScaling` y `hpsTimeScale` usan el frame más cercano (`round`), sin interpolar. Puede causar clics o tartamudeo con factores grandes.

## Columnas que se podrían añadir a la tabla

1. **Parámetros de control** y sus valores típicos, por ejemplo `freqScaling = [t, v, …]`, `balancef ∈ [0, 1]`.
2. **¿Necesita 2 sonidos?** Solo los morph.
3. **Artefactos típicos:** clics por frames repetidos en el time-scaling, efecto ardilla con `timbrePreservation = 0`, siseo agudo por el fallo de `hmag = 0`, emborronado en el morph STFT.
4. **¿Conserva formantes o timbre?** `sineFreqScaling` y `harmonicFreqScaling` con timbre 0 (no) frente a `harmonicFreqScaling` con timbre 1 (sí).
5. **Dominio de operación:** espectro bin a bin (STFT) o parámetros de pistas o armónicos (modelos). Explica por qué los modelos permiten cambiar el pitch sin cambiar la duración y la STFT no.
6. **Interpolación entre frames:** las funciones de escalado temporal no interpolan.
7. **Uso musical típico:** ecualización, hibridación de timbres, cambio de tono o de género vocal, time-stretch, efectos de inarmonicidad (campanas, metales).
