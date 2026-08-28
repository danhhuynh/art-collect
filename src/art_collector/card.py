"""Card model: load, derive, validate."""

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .taxonomy import (
    ELEMENTS,
    LABELS,
    LANGS,
    RARITIES,
    REALMS,
    expected_damage,
    expected_hp,
    resistance,
    symbol,
    weakness,
)

CARDS_DIR = Path("cards")
OUT = Path("out")


def _pick(field, lang: str) -> str:
    """Bilingual field: {en: ..., zh: ...}. Falls back to the other language,
    so a half-translated card still renders."""
    if isinstance(field, str):
        return field
    field = field or {}
    return field.get(lang) or next((field[k] for k in LANGS if field.get(k)), "")


@dataclass
class Attack:
    name: dict
    cost: list
    damage: int
    text: dict = field(default_factory=dict)


@dataclass
class Card:
    id: str
    name: dict                      # {en: ..., zh: ...}
    realm: str
    element: str
    rarity: str
    art_prompt: str
    lang: str = "en"                # which language is printed large
    art_file: str = ""              # file in gen-art/, defaults to <id>.<ext>
    subtitle: dict = field(default_factory=dict)
    level: int = 1
    hp: int = 100
    stage: int = 1
    retreat: int = 1
    traits: list = field(default_factory=list)   # [{glyph, label}]
    attacks: list = field(default_factory=list)

    # --- language ---
    @property
    def alt(self) -> str:
        return next(k for k in LANGS if k != self.lang)

    @property
    def L(self) -> dict:
        return LABELS[self.lang]

    @property
    def title(self) -> str:
        return _pick(self.name, self.lang)

    @property
    def alt_title(self) -> str:
        return _pick(self.name, self.alt)

    @property
    def sub(self) -> str:
        return _pick(self.subtitle, self.lang)

    def a_name(self, attack) -> str:
        return _pick(attack.name, self.lang)

    def a_text(self, attack) -> str:
        return _pick(attack.text, self.lang)

    def t_label(self, trait) -> str:
        return _pick(trait.get("label"), self.lang)

    @property
    def realm_name(self) -> str:
        return getattr(self.realm_def, self.lang)

    @property
    def element_name(self) -> str:
        return getattr(self.element_def, self.lang)

    def sym_name(self, sym) -> str:
        return getattr(sym, self.lang)

    # --- derived ---
    @property
    def realm_def(self):
        return REALMS[self.realm]

    @property
    def element_def(self):
        return ELEMENTS[self.element]

    @property
    def rarity_def(self):
        return RARITIES[self.rarity]

    @property
    def weakness(self):
        return ELEMENTS[weakness(self.element)]

    @property
    def resistance(self):
        return ELEMENTS[resistance(self.element)]

    @property
    def type_line(self):
        sep = "・" if self.lang == "zh" else " / "
        return f"{self.realm_name}{sep}{self.element_name}"

    def cost_symbols(self, attack):
        return [symbol(c) for c in attack.cost]

    @property
    def png_path(self):
        return OUT / "cards" / f"{self.id}.png"


def load(card_id: str) -> Card:
    path = CARDS_DIR / f"{card_id}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"no such card: {path}")
    data = yaml.safe_load(path.read_text())
    data["attacks"] = [Attack(**a) for a in data.get("attacks", [])]
    card = Card(**data)
    for w in validate(card):
        print(f"  warn [{card.id}] {w}")
    return card


def load_all() -> list:
    return [load(p.stem) for p in sorted(CARDS_DIR.glob("*.yaml"))]


def validate(card: Card) -> list:
    """Warnings only — a deliberately off-budget card is a design choice,
    not an error. Hard errors are the ones that break rendering."""
    out = []
    if card.lang not in LANGS:
        raise ValueError(f"{card.id}: lang must be one of {', '.join(LANGS)}")

    for name, table in (("realm", REALMS), ("element", ELEMENTS), ("rarity", RARITIES)):
        if getattr(card, name) not in table:
            raise ValueError(f"{card.id}: unknown {name} {getattr(card, name)!r}")

    exp_hp = expected_hp(card.realm, card.rarity, card.level)
    if abs(card.hp - exp_hp) > exp_hp * 0.25:
        out.append(f"HP {card.hp} off budget (expected ~{exp_hp})")

    exp_dmg = expected_damage(card.realm, card.rarity, card.level)
    for a in card.attacks:
        ceiling = exp_dmg * (1 + 0.6 * (len(a.cost) - 1))
        if a.damage > ceiling * 1.25:
            out.append(f"attack {card.a_name(a)!r} {a.damage} dmg over budget "
                       f"(~{round(ceiling)})")

    for a in card.attacks:
        for c in a.cost:
            if c != "star" and c not in ELEMENTS:
                raise ValueError(
                    f"{card.id}: attack {card.a_name(a)!r} cost {c!r} "
                    f"is not an element or 'star'"
                )

    limit = card.rarity_def.max_attacks
    if len(card.attacks) > limit:
        out.append(f"{len(card.attacks)} attacks, {card.rarity} allows {limit}")
    return out
