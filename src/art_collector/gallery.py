"""Static index of everything generated so far."""

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import card as card_mod
from .card import OUT
from .taxonomy import RARITIES

TPL = Path(__file__).parent / "templates"
_env = Environment(loader=FileSystemLoader(TPL), autoescape=select_autoescape(["html", "j2"]))


def build(cards: list) -> Path:
    order = list(RARITIES)
    cards = sorted(cards, key=lambda c: (-order.index(c.rarity), c.id))
    rows = [c for c in cards if c.png_path.exists()]
    out = OUT / "index.html"
    out.write_text(_env.get_template("gallery.html.j2").render(
        cards=rows,
        rarities=RARITIES,
        missing=[c.id for c in cards if not c.png_path.exists()],
    ))
    return out
