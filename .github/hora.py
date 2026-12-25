"""Pone la Alhambra y la sierra a la hora que es en Granada: amanecer, día, atardecer o noche."""
import math
import re
import sys
from datetime import datetime, timedelta, timezone

LAT, LON = 37.18, -3.60  # la ciudad de Granada
IMAGENES = {
    "granada-1-alhambra": {
        "amanecer": "La Alhambra al amanecer en pixel art, desde el mirador de San Nicolás.",
        "dia": "La Alhambra de día en pixel art, desde el mirador de San Nicolás.",
        "atardecer": "La Alhambra al atardecer en pixel art, desde el mirador de San Nicolás.",
        "noche": "La Alhambra iluminada de noche en pixel art, desde el mirador de San Nicolás.",
    },
    "granada-5-sierra": {
        "amanecer": "Sierra Nevada al amanecer en pixel art, con sus cumbres reflejadas en una laguna.",
        "dia": "Sierra Nevada en pixel art, con sus cumbres reflejadas en una laguna.",
        "atardecer": "Sierra Nevada al atardecer en pixel art, con la nieve rosada reflejada en una laguna.",
        "noche": "Sierra Nevada de noche en pixel art, con la luna reflejada en una laguna.",
    },
}


def sol(dia):
    """Salida y puesta del sol en Granada, en UTC, con un error de un par de minutos."""
    n = dia.timetuple().tm_yday
    g = 2 * math.pi / 365 * (n - 0.5)
    ecuacion = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                         - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    d = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
         + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    la = math.radians(LAT)
    ha = math.degrees(math.acos(math.cos(math.radians(90.833)) / (math.cos(la) * math.cos(d)) - math.tan(la) * math.tan(d)))
    medianoche = datetime(dia.year, dia.month, dia.day, tzinfo=timezone.utc)
    return tuple(medianoche + timedelta(minutes=720 - 4 * (LON + s * ha) - ecuacion) for s in (1, -1))


def momento(ahora):
    sale, pone = sol(ahora)
    m = lambda n: timedelta(minutes=n)
    if sale - m(35) <= ahora < sale + m(75):
        return "amanecer"
    if sale + m(75) <= ahora < pone - m(75):
        return "dia"
    if pone - m(75) <= ahora < pone + m(35):
        return "atardecer"
    return "noche"


def cambia(texto, cual):
    for nombre, textos in IMAGENES.items():
        texto, n = re.subn(rf"img/{nombre}(?:-(?:amanecer|dia|atardecer|noche))?(-movil)?\.gif",
                           lambda q: f"img/{nombre}-{cual}{q[1] or ''}.gif", texto)
        texto, k = re.subn(rf'(<img src="img/{nombre}-{cual}\.gif"[^>]*alt=")[^"]*"', lambda q: q[1] + textos[cual] + '"', texto)
        if (n, k) != (2, 1):
            raise SystemExit(f"El README ha cambiado y no encuentro {nombre}")
    return texto


if __name__ == "__main__":
    cual = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else momento(datetime.now(timezone.utc))
    with open("README.md", encoding="utf-8", newline="") as f:
        antes = f.read()
    despues = cambia(antes, cual)
    if despues != antes:
        with open("README.md", "w", encoding="utf-8", newline="") as f:
            f.write(despues)
    print(cual)
