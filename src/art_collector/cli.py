import random
from pathlib import Path

import typer
import yaml

from . import art as art_mod
from . import card as card_mod
from . import deepseek
from . import gallery as gallery_mod
from . import pack as pack_mod
from . import prompt as prompt_mod
from . import render as render_mod
from .taxonomy import ELEMENTS, RARITIES, REALMS, expected_damage, expected_hp

app = typer.Typer(add_completion=False, help="Generate Lục Đạo × Ngũ Hành art cards.")


def _build(card, no_art: bool):
    art = None if no_art else art_mod.find(card)
    if art is None and not no_art:
        w, h = art_mod.size_hint(card)
        typer.echo(f"  no art yet — drop {w}x{h} into {art_mod.ART_DIR}/{card.id}.png")
    out = render_mod.render(card, art)
    typer.echo(f"  -> {out}")
    return out


@app.command()
def gen(
    card_id: str = typer.Argument(None, help="card id, or omit for every card"),
    no_art: bool = typer.Option(False, "--no-art", help="frame only, ignore gen-art/"),
):
    """Compose the card PNG from gen-art/ plus the frame."""
    cards = [card_mod.load(card_id)] if card_id else card_mod.load_all()
    for c in cards:
        typer.echo(f"{c.id} [{c.rarity_def.label}] {c.type_line}")
        _build(c, no_art)


@app.command()
def prompt(
    card_id: str = typer.Argument(None, help="card id, or omit for every card"),
    model: str = typer.Option("plain", "--for",
                              help="plain | gemini | midjourney | flux"),
):
    """Print the image prompt and the size the frame wants, to paste into
    whatever image generator you use."""
    cards = [card_mod.load(card_id)] if card_id else card_mod.load_all()
    for i, c in enumerate(cards):
        if i:
            typer.echo("\n" + "─" * 70 + "\n")
        size = art_mod.size_hint(c)
        typer.echo(f"### {c.id} — {c.title} [{c.rarity_def.label}]\n")
        typer.echo(prompt_mod.for_model(c, model, size))
        typer.echo(f"\n{size[0]}x{size[1]}  ->  {art_mod.ART_DIR}/{c.id}.png")


@app.command()
def brief(
    out: str = typer.Option("gen-art/BRIEF.md", "-o", help="where to write it"),
):
    """Write ONE prompt covering every card, to paste into an image-capable
    chat model in a single go."""
    cards = card_mod.load_all()
    sizes = {c.id: art_mod.size_hint(c) for c in cards}
    text = prompt_mod.brief(cards, sizes)
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    typer.echo(f"-> {path}  ({len(cards)} cards, {len(text.split())} words)")


@app.command()
def describe(
    card_id: str,
    idea: str = typer.Option("", help="one-line idea; defaults to the card's art_prompt"),
    write: bool = typer.Option(False, "--write", help="save it back into the YAML"),
):
    """Have DeepSeek write the art_prompt for a card."""
    c = card_mod.load(card_id)
    text = deepseek.expand(c, idea)
    typer.echo(text)
    if write:
        path = card_mod.CARDS_DIR / f"{card_id}.yaml"
        data = yaml.safe_load(path.read_text())
        data["art_prompt"] = text
        path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False))
        typer.echo(f"-> {path}")


@app.command("pack")
def pack_open(
    size: int = typer.Option(pack_mod.PACK_SIZE, help="cards per pack"),
    seed: int = typer.Option(None, help="reproducible pack"),
    no_art: bool = typer.Option(False, "--no-art"),
):
    """Open a booster pack: roll rarities, generate what you pulled."""
    rng = random.Random(seed)
    pulls = pack_mod.open_pack(card_mod.load_all(), size, rng)
    if not pulls:
        typer.echo("no cards in cards/ — run `collect new <id>` first")
        raise typer.Exit(1)
    for rolled, c in pulls:
        hit = "" if rolled == c.rarity else f"  (rolled {rolled}, pool had none)"
        typer.echo(f"★ {c.rarity_def.label:<11} {c.title}{hit}")
    typer.echo("")
    for c in {c.id: c for _, c in pulls}.values():
        typer.echo(f"{c.id} [{c.rarity_def.label}]")
        _build(c, no_art)


@app.command()
def gallery():
    """Build out/index.html."""
    typer.echo(f"-> {gallery_mod.build(card_mod.load_all())}")


@app.command()
def new(
    card_id: str,
    name: str = typer.Option(None, help="display name, defaults to the id"),
    realm: str = typer.Option(None, help=f"one of {', '.join(REALMS)}"),
    element: str = typer.Option(None, help=f"one of {', '.join(ELEMENTS)}"),
    rarity: str = typer.Option(None, help=f"one of {', '.join(RARITIES)}"),
    lang: str = typer.Option("en", help="which language is printed large: en or zh"),
    level: int = typer.Option(5),
):
    """Scaffold a card YAML with budget-correct stats. Unset axes are rolled."""
    rng = random.Random()
    realm = realm or rng.choice(list(REALMS))
    element = element or rng.choice(REALMS[realm].elements)
    rarity = rarity or pack_mod.roll(rng)
    r = RARITIES[rarity]
    dmg = expected_damage(realm, rarity, level)

    label = (name or card_id.replace("_", " ")).upper()
    data = {
        "id": card_id,
        "lang": lang,
        "name": {"en": label, "zh": ""},
        "subtitle": {"en": f"{REALMS[realm].en} OF {ELEMENTS[element].en}",
                     "zh": f"{ELEMENTS[element].zh}{REALMS[realm].zh}"},
        "realm": realm,
        "element": element,
        "rarity": rarity,
        "level": level,
        "hp": expected_hp(realm, rarity, level),
        "stage": 1,
        "retreat": 2,
        "art_prompt": "TODO describe the subject",
        "traits": [{"glyph": ELEMENTS[element].glyph,
                    "label": {"en": ELEMENTS[element].en, "zh": ELEMENTS[element].zh}}],
        "attacks": [
            {"name": {"en": "Strike", "zh": "擊"}, "cost": [element],
             "damage": dmg, "text": {"en": "", "zh": ""}}
        ][: r.max_attacks],
    }
    path = card_mod.CARDS_DIR / f"{card_id}.yaml"
    path.parent.mkdir(exist_ok=True)
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False))
    typer.echo(f"-> {path}  [{r.label}] {REALMS[realm].en}/{ELEMENTS[element].en}")


if __name__ == "__main__":
    app()
