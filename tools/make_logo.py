"""Genera el icono, el retrato de la ventana y el logotipo a partir del dibujo original (tools/arte/iconos/BestIcon.jpeg de Uniframe).

Uso: python tools/make_logo.py <carpeta del repositorio Uniframe>
Escribe Media/Icon.tga (128x128, transparente), Media/Portrait.tga (128x128, con fondo: el marco redondo del juego recorta
las esquinas y por un hueco transparente se vería el mundo) y docs/img/logo.png (400x400).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

UNIFRAME = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(UNIFRAME / "tools"))
import arte_iconos as arte  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]


def fondo(lado):
    """Marrón oscuro con el resplandor cálido en el centro."""
    y, x = np.mgrid[0:lado, 0:lado]
    d = np.hypot(x - lado / 2, y - lado / 2) / (lado / 2)
    luz = np.clip(1 - d, 0, 1)[..., None] ** 1.2
    color = np.array([30, 21, 13]) + luz * np.array([120, 76, 26])
    return Image.fromarray(np.clip(color, 0, 255).astype(np.uint8)).convert("RGBA")


def con_fondo(datos, lado, dibujo):
    salida = fondo(lado)
    hueco = (lado - dibujo) // 2
    salida.alpha_composite(arte.reducir(datos, dibujo, 1), (hueco, hueco))
    return salida


def main():
    datos = arte.recortar(arte.ORIGEN / "BestIcon.jpeg")
    arte.guardar_tga(arte.reducir(datos, *arte.GRANDE), RAIZ / "Media" / "Icon.tga")
    arte.guardar_tga(con_fondo(datos, 128, 100), RAIZ / "Media" / "Portrait.tga")
    logo = con_fondo(datos, 400, 376)
    ImageDraw.Draw(logo).rectangle((0, 0, 399, 399), outline=(201, 148, 62), width=6)
    logo.convert("RGB").save(RAIZ / "docs" / "img" / "logo.png", optimize=True)


if __name__ == "__main__":
    main()
