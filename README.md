# Práctica 5 — Procesamiento de audio (PIAV)

La entrega son **dos notebooks ya ejecutados**: se pueden leer con todas las gráficas, tablas y reproductores de audio sin necesidad de volver a ejecutarlos.

| Archivo | Contenido |
|---|---|
| `Ejercicio1_identificador_notas.ipynb` | **Ejercicio 1**: identificador de notas musicales |
| `Ejercicio2_filtros.ipynb` | **Ejercicio 2**: aplicación de filtrado de audio |
| `descargar_notas_reales.py` | Ejercicio 1: descarga y prepara las grabaciones reales de `notas_reales/` |
| `notas_reales/` | 125 grabaciones reales de 6 instrumentos (University of Iowa MIS, uso libre) |
| `notas_prueba/`, `notas_dificiles/`, `notas_realistas/` | Notas sintéticas de prueba (las genera el notebook 1) |
| `audios_filtrados/` | WAV filtrados de las demostraciones (los genera el notebook 2) |
| `Ejemplos Práctica 5/` | Audios del enunciado (`senalruidosa.wav`, `un_archivo_audio.wav`) |

Cada notebook empieza con un **mapa del código** y termina con unas **conclusiones** y un **resumen para la defensa**.

## Ejercicio 1 — Identificador de notas

**Mínimo:** dado un audio con una sola nota, devuelve la nota, la octava y la desviación en *cents*: `identificar_nota('archivo.wav')`.

**Aportes adicionales:**

- **(a) Varios instrumentos:** evaluado con **125 grabaciones reales** de cello, flauta, guitarra, piano, trompeta y violín.
- **(b) Octavas:** identifica la nota **y la octava** (p. ej. `C#3`) con su desviación en *cents*.
- **(d) Otros aportes:**
  - Comparación de cuatro estimadores de la frecuencia fundamental: pico máximo de la FFT, Harmonic Product Spectrum (HPS), autocorrelación y un **método combinado** (el elegido).
  - Ventana de Hann, zero-padding e interpolación parabólica.
  - Corrección de octava y refinado del HPS, justificados con experimentos.
  - Conjuntos de prueba sintéticos con fundamental ausente, armónicos dominantes, inarmonicidad y ruido.

| Método | Sintéticas (difíciles) | Sintéticas (realistas) | **Grabaciones reales** |
|---|---|---|---|
| Pico máximo de la FFT | 13 % | 13 % | 60 % |
| HPS | 100 % | 100 % | 86 % |
| Autocorrelación | 100 % | 100 % | 98 % |
| **Combinado (elegido)** | **100 %** | **100 % (1,2 cents)** | **98 %** |

## Ejercicio 2 — Filtrado de audio

**Mínimo:**

- **Selector** de filtro: pasa-bajo, pasa-alto, pasa-banda y rechaza-banda.
- **Un umbral** para pasa-bajo y pasa-alto, y **dos** para pasa-banda y rechaza-banda.
- Demostración con **señales ruidosas**: ruido blanco, zumbido de red, retumbe, pitido y `senalruidosa.wav`.
- Señal **original y filtrada en el tiempo y en la frecuencia**, con la respuesta del filtro.

**Aportes adicionales:**

- **(a) Reproducir y comparar:** reproductores de la señal original y la filtrada en todas las demostraciones. La **aplicación interactiva** (sección 9) recalcula el filtrado, las gráficas y los reproductores en cuanto se cambia un parámetro.
- **(b) Micrófono:** grabación desde el notebook (sección 8) y botón *Grabar micrófono* en la aplicación interactiva.
- **(b) Otras implementaciones de filtros:**
  - Cinco diseños: Butterworth, Chebyshev I, elíptico, FIR e ideal por FFT.
  - Fase cero frente a filtrado causal, y coeficientes `b, a` frente a SOS.
  - Medida objetiva de la mejora con la **SNR** y barrido para elegir el umbral.

## Cómo ejecutarlo

Con [uv](https://docs.astral.sh/uv/) (usa las versiones exactas de `uv.lock`):

```bash
uv sync
uv run --with jupyterlab jupyter lab     # abrir los notebooks (o abrirlos en VS Code)
```

Sin uv: `pip install numpy scipy matplotlib ipywidgets soundfile jupyterlab` y abrir los notebooks.

Notas:

- La aplicación interactiva del notebook 2 (sección 9) necesita un kernel en marcha, en Jupyter o en VS Code.
- Para grabar del micrófono en **Windows o macOS** hay que instalar `sounddevice` (`uv pip install sounddevice` o `pip install sounddevice`). En Linux también funciona sin él, usando `arecord`.
