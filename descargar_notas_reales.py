"""Descarga grabaciones REALES de notas musicales y las prepara para la práctica.

Fuente: University of Iowa Electronic Music Studios — Musical Instrument Samples (MIS)
        https://theremin.music.uiowa.edu/MIS.html
        Las muestras son de uso libre ("may be downloaded and used for any projects,
        without restrictions").

Para cada muestra:
  1. se descarga el .aif original (en una carpeta temporal, no se guarda),
  2. se pasa a mono, se remuestrea a 44,1 kHz si hace falta,
  3. se recorta desde el inicio de la nota (máx. 3 s) con un pequeño fundido final,
  4. se guarda como WAV de 16 bits en notas_reales/<instrumento>/<NOTA>_<instrumento>.wav

Las grabaciones de guitarra de Iowa contienen varias notas seguidas (una escala cromática
por archivo), así que se filtran con un paso-alto (quitar golpes y zumbido) y se segmentan
automáticamente por sus ataques; el archivo solo se usa si se encuentran tantas notas como
se esperan y a ritmo regular (así la etiqueta de cada nota sale del nombre del archivo y no
del propio detector).

Uso:  uv run python descargar_notas_reales.py
"""
import tempfile
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.io import wavfile
from scipy.signal import butter, resample_poly, sosfiltfilt

BASE = 'https://theremin.music.uiowa.edu/'
DESTINO = Path(__file__).parent / 'notas_reales'
FS_SALIDA = 44100
DURACION_MAX = 3.0

NOTAS = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
BEMOL_A_SOSTENIDO = {'Db': 'C#', 'Eb': 'D#', 'Gb': 'F#', 'Ab': 'G#', 'Bb': 'A#'}


def a_sostenido(nota):
    """'Bb3' -> 'A#3' (Iowa usa bemoles; la práctica usa sostenidos)."""
    for b, s in BEMOL_A_SOSTENIDO.items():
        if nota.startswith(b):
            return s + nota[len(b):]
    return nota


def midi(nota):
    nota = a_sostenido(nota)
    return NOTAS.index(nota[:-1]) + 12 * (int(nota[-1]) + 1)


def nombre(m):
    return f'{NOTAS[m % 12]}{m // 12 - 1}'


def cromatica(desde, hasta):
    return [nombre(m) for m in range(midi(desde), midi(hasta) + 1)]


def a_bemol(nota):
    inv = {s: b for b, s in BEMOL_A_SOSTENIDO.items()}
    return inv.get(nota[:-1], nota[:-1]) + nota[-1]


# ----------------------------------------------------------------------------- catálogo
PIANO = 'sound files/MIS/Piano_Other/piano/Piano.mf.{}.aiff'
TROMPETA = 'sound files/MIS Pitches - 2014/Brass/BbTrumpet/Trumpet.novib.ff.{}.stereo.aif'
FLAUTA = 'sound files/MIS Pitches - 2014/Woodwinds/Flute/Flute.nonvib.ff.{}.stereo.aif'
VIOLIN = 'sound files/MIS Pitches - 2014/Strings/Violin/Violin.arco.ff.{}.{}.stereo.aif'
CELLO = 'sound files/MIS Pitches - 2014/Strings/Cello/Cello.arco.ff.{}.{}.stereo.aif'
GUITARRA = 'sound files/MIS/Piano_Other/guitar/Guitar.mf.{}.mono.aif'

MUESTRAS = []   # (instrumento, nota, ruta relativa en el servidor)
for n in ['B0', 'E1', 'A1', 'D2', 'G2'] + cromatica('C3', 'C6') + ['E6', 'A6', 'C7', 'F7', 'C8']:
    MUESTRAS.append(('piano', n, PIANO.format(a_bemol(n))))
for n in ['E3', 'G3', 'A#3', 'C4', 'E4', 'G4', 'A4', 'C5', 'E5', 'G5', 'C6']:
    MUESTRAS.append(('trompeta', n, TROMPETA.format(a_bemol(n))))
for n in ['C4', 'E4', 'G4', 'A4', 'C5', 'E5', 'A5', 'C6', 'E6', 'A6', 'C7']:
    MUESTRAS.append(('flauta', n, FLAUTA.format(a_bemol(n))))
for cuerda, n in [('sulG', 'G3'), ('sulG', 'C4'), ('sulD', 'D4'), ('sulA', 'A4'), ('sulE', 'E5'),
                  ('sulA', 'A5'), ('sulE', 'C6'), ('sulE', 'E6'), ('sulA', 'G6')]:
    MUESTRAS.append(('violin', n, VIOLIN.format(cuerda, a_bemol(n))))
for cuerda, n in [('sulC', 'C2'), ('sulC', 'E2'), ('sulC', 'G2'), ('sulG', 'A2'), ('sulG', 'C3'),
                  ('sulD', 'D3'), ('sulD', 'G3'), ('sulA', 'A3'), ('sulA', 'C4'), ('sulA', 'E4')]:
    MUESTRAS.append(('cello', n, CELLO.format(cuerda, a_bemol(n))))

# Guitarra: (sufijo del archivo, notas que contiene en orden)
GUITARRA_ESCALAS = [
    ('sulE.E2B2', cromatica('E2', 'B2')),
    ('sulA.A2B2', cromatica('A2', 'B2')),
    ('sulG.G3B3', cromatica('G3', 'B3')),
    ('sulB.C4B4', cromatica('C4', 'B4')),
    ('sul_E.C5B5', cromatica('C5', 'B5')),
]


# ----------------------------------------------------------------------------- utilidades
def descargar(ruta_relativa, carpeta):
    url = BASE + urllib.parse.quote(ruta_relativa)
    destino = Path(carpeta) / Path(ruta_relativa).name
    if not destino.exists():
        urllib.request.urlretrieve(url, destino)
    return destino


def leer_mono_44k(ruta):
    x, fs = sf.read(ruta, dtype='float64', always_2d=True)
    x = x.mean(axis=1)
    if fs != FS_SALIDA:
        g = np.gcd(int(fs), FS_SALIDA)
        x = resample_poly(x, FS_SALIDA // g, int(fs) // g)
    return x - np.mean(x)


def envolvente(x, ventana=0.02):
    n = int(ventana * FS_SALIDA)
    return np.sqrt(np.convolve(x ** 2, np.ones(n) / n, mode='same'))


def guardar(x, instrumento, nota):
    carpeta = DESTINO / instrumento
    carpeta.mkdir(parents=True, exist_ok=True)
    n_fade = int(0.05 * FS_SALIDA)
    x = x.copy()
    x[-n_fade:] *= np.linspace(1, 0, n_fade)
    x = 0.9 * x / np.max(np.abs(x))
    ruta = carpeta / f'{nota}_{instrumento}.wav'
    wavfile.write(ruta, FS_SALIDA, (x * 32767).astype(np.int16))
    return ruta


def recortar_nota(x):
    env = envolvente(x)
    inicio = max(0, int(np.argmax(env > 0.05 * env.max())) - int(0.05 * FS_SALIDA))
    return x[inicio:inicio + int(DURACION_MAX * FS_SALIDA)]


def segmentar_escala(x, n_esperadas, cv_max=0.2):
    """Localiza las n_esperadas pulsaciones de una escala grabada nota a nota.

    Entre nota y nota hay ruidos de manipulación (no silencio limpio), así que en lugar de
    buscar silencios se eligen los n picos de energía más altos separados al menos un 55 %
    del espaciado medio esperado. Como el intérprete toca a ritmo aproximadamente regular,
    se exige que los intervalos entre ataques sean regulares (coeficiente de variación
    < cv_max); si no, el archivo se descarta en lugar de arriesgar etiquetas erróneas.
    """
    from scipy.signal import find_peaks
    env = envolvente(x, 0.05)
    env = env / env.max()
    distancia = 0.55 * len(x) / n_esperadas
    picos, _ = find_peaks(env, height=0.05, distance=int(0.3 * FS_SALIDA))
    elegidos = []
    for p in picos[np.argsort(env[picos])[::-1]]:          # de más fuerte a más débil
        if all(abs(p - q) >= distancia for q in elegidos):
            elegidos.append(p)
        if len(elegidos) == n_esperadas:
            break
    elegidos = np.sort(elegidos)
    if len(elegidos) != n_esperadas:
        return None
    intervalos = np.diff(elegidos)
    if len(intervalos) > 1 and intervalos.std() / intervalos.mean() > cv_max:
        return None
    segmentos = []
    for k, pico in enumerate(elegidos):
        fin = elegidos[k + 1] if k + 1 < len(elegidos) else len(x)
        ini = max(0, pico - int(0.1 * FS_SALIDA))
        segmentos.append(x[ini:min(fin - int(0.1 * FS_SALIDA), ini + int(DURACION_MAX * FS_SALIDA))])
    return segmentos


def procesar_simple(args):
    instrumento, nota, ruta_rel, tmp = args
    try:
        x = leer_mono_44k(descargar(ruta_rel, tmp))
        return guardar(recortar_nota(x), instrumento, nota)
    except Exception as e:  # noqa: BLE001 — informar y seguir con el resto
        print(f'  ! {instrumento} {nota}: {e}')
        return None


def main():
    with tempfile.TemporaryDirectory() as tmp:
        with ThreadPoolExecutor(8) as pool:
            hechos = list(pool.map(procesar_simple, [(i, n, r, tmp) for i, n, r in MUESTRAS]))
        print(f'Notas sueltas: {sum(h is not None for h in hechos)}/{len(MUESTRAS)}')

        def bajar_guitarra(item):
            sufijo, notas = item
            return item, descargar(GUITARRA.format(sufijo), tmp)

        with ThreadPoolExecutor(5) as pool:
            descargas = list(pool.map(bajar_guitarra, GUITARRA_ESCALAS))
        for (sufijo, notas), ruta in descargas:
            # Las tomas de guitarra tienen golpes de manipulación y zumbido por debajo de
            # ~60 Hz. La nota más grave es E2 (82 Hz): un paso-alto Butterworth de 70 Hz
            # (orden 4, fase cero) los elimina y a 82 Hz solo atenúa ~2 dB.
            x = sosfiltfilt(butter(4, 70, 'highpass', fs=FS_SALIDA, output='sos'), leer_mono_44k(ruta))
            segmentos = segmentar_escala(x, len(notas))
            if segmentos is None:
                print(f'  guitarra {sufijo}: no se pudo segmentar con fiabilidad (ritmo irregular) -> se descarta')
                continue
            for nota, seg in zip(notas, segmentos):
                guardar(seg, 'guitarra', nota)
            print(f'  guitarra {sufijo}: {len(notas)} notas')

    for carpeta in sorted(DESTINO.iterdir()):
        print(f'{carpeta.name:10s} {len(list(carpeta.glob("*.wav")))} archivos')


if __name__ == '__main__':
    main()
