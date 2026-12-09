# Práctica 5 — Procesamiento de audio (PIAV)

La entrega son **dos notebooks ya ejecutados**: se pueden leer con todas las gráficas, tablas y reproductores de audio sin volver a ejecutarlos.

| Archivo | Contenido |
|---|---|
| `Ejercicio1_identificador_notas.ipynb` | **Ejercicio 1**: identificador de notas musicales y de acordes |
| `Ejercicio2_filtros.ipynb` | **Ejercicio 2**: aplicación de filtrado de audio |
| `descargar_notas_reales.py` | Descarga y prepara las grabaciones de `notas_reales/` |
| `notas_reales/` | 125 grabaciones reales de 6 instrumentos (University of Iowa MIS, uso libre) |
| `Ejemplos Práctica 5/` | Audios del enunciado (`senalruidosa.wav`, `un_archivo_audio.wav`) |

Cada notebook termina con unas **conclusiones** y un **resumen para la defensa**.

## Ejercicio 1 — Identificador de notas

**Mínimo:** `identificar_nota('archivo.wav')` devuelve la nota con su octava, la desviación en *cents* y la $f_0$.

Se comparan dos métodos para estimar la frecuencia fundamental:

| Método | Aciertos en 125 grabaciones reales |
|---|---|
| Pico máximo de la FFT (Hann + zero-padding) | 60 % |
| **Autocorrelación** (el método final) | **99 %** |

**Aportes adicionales:**

- **(a) Varios instrumentos:** cello, flauta, guitarra, piano, trompeta y violín.
- **(b) Octavas:** salen directamente del número MIDI.
- **(c) Acordes:** cromagrama y plantillas de los 24 acordes mayores y menores. Acierta los 12 acordes de prueba, hechos sumando grabaciones reales de piano.

## Ejercicio 2 — Filtrado de audio

**Mínimo:**

- **Selector** de pasa-bajo, pasa-alto, pasa-banda y rechaza-banda.
- **Un umbral** para pasa-bajo y pasa-alto, y **dos** para pasa-banda y rechaza-banda.
- Una demostración con ruido para cada tipo de filtro, incluida `senalruidosa.wav`.
- Original y filtrada en el tiempo y en la frecuencia, con la SNR antes y después.

**Aportes adicionales:**

- **(a)** Reproductores de la original y la filtrada, y una **aplicación interactiva** (`ipywidgets`) que recalcula todo al cambiar un parámetro.
- **(b)** **Micrófono**, y tres diseños de filtro: Butterworth, Chebyshev y elíptico.

## Cómo ejecutarlo

Con [uv](https://docs.astral.sh/uv/):

```bash
uv sync
uv run --with jupyterlab jupyter lab     # o abrir los notebooks en VS Code
```

Sin uv: `pip install numpy scipy matplotlib ipywidgets jupyterlab`.

Notas:

- La aplicación interactiva necesita un kernel en marcha.
- Para el micrófono en Windows o macOS hay que instalar `sounddevice`. En Linux funciona sin él, con `arecord`.
