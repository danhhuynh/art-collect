"""Card art: pre-generated files dropped into gen-art/.

No local model, no image API. You generate the illustration wherever you like
(Gemini, Midjourney, whatever) and drop the file in gen-art/. This module only
resolves which file belongs to which card.
"""

from pathlib import Path

from .card import Card

ART_DIR = Path("gen-art")
EXTS = (".png", ".jpg", ".jpeg", ".webp")


def find(card: Card) -> Path:
    """The card's illustration, or None if it hasn't been dropped in yet.

    Either name the file after the card id (gen-art/ksitigarbha.png) or point
    at it explicitly with `art_file:` in the YAML.
    """
    if card.art_file:
        path = ART_DIR / card.art_file
        if not path.exists():
            raise FileNotFoundError(f"{card.id}: art_file {path} not found")
        return path

    for ext in EXTS:
        path = ART_DIR / f"{card.id}{ext}"
        if path.exists():
            return path
    return None


def size_hint(card: Card) -> tuple:
    """What to ask your image generator for, so the art fills the frame
    without being cropped. Measured from the rendered card."""
    from . import render as render_mod

    return render_mod.art_size(card)
