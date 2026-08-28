"""HTML/CSS -> PNG. The frame is CSS, so redesigning it never touches Python."""

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.sync_api import sync_playwright

from .card import Card, OUT

TPL = Path(__file__).parent / "templates"
_env = Environment(loader=FileSystemLoader(TPL), autoescape=select_autoescape(["html", "j2"]))

CARD_W, CARD_H = 750, 1050
SCALE = 2  # -> 1500x2100, over 300dpi at 63x88mm


def html_for(card: Card, art: Path = None) -> str:
    return _env.get_template("card.html.j2").render(
        c=card,
        css=(TPL / "card.css").read_text(),
        art=art.resolve().as_uri() if art and art.exists() else None,
    )


def _page_file(card: Card, art: Path = None) -> Path:
    tmp = OUT / ".html"
    tmp.mkdir(parents=True, exist_ok=True)
    f = tmp / f"{card.id}.html"
    f.write_text(html_for(card, art))
    return f


def art_size(card: Card) -> tuple:
    """Measure where the illustration will actually sit, then pick generation
    dimensions with that exact aspect.

    The window is not a constant: a card with one attack leaves a taller hole
    than a card with two. Measuring beats guessing, and keeps working when the
    CSS changes.
    """
    sel = ".card" if card.rarity_def.full_art else ".gate"
    page_file = _page_file(card)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": CARD_W + 48, "height": CARD_H + 48})
        page.goto(page_file.resolve().as_uri())
        box = page.locator(sel).bounding_box()
        browser.close()

    long_edge = card.rarity_def.art_px
    w, h = box["width"], box["height"]
    if w >= h:
        w, h = long_edge, long_edge * h / w
    else:
        w, h = long_edge * w / h, long_edge
    snap = lambda v: max(256, int(round(v / 16)) * 16)   # noqa: E731 — mflux wants /16
    return snap(w), snap(h)


def render(card: Card, art: Path = None) -> Path:
    out = card.png_path
    out.parent.mkdir(parents=True, exist_ok=True)
    page_file = _page_file(card, art)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(
            viewport={"width": CARD_W + 48, "height": CARD_H + 48},
            device_scale_factor=SCALE,
        )
        page.goto(page_file.resolve().as_uri())
        page.wait_for_timeout(120)  # let fonts settle
        page.locator(".card").screenshot(path=str(out))
        browser.close()
    return out
