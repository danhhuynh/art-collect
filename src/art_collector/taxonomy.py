"""Lục Đạo (six realms) × Ngũ Hành (five elements) × rarity.

The three axes are independent: any realm may pair with any element at any
rarity. Weakness/resistance are *derived* from the ngũ hành cycle, never
authored by hand.
"""

from dataclasses import dataclass, field


# --- Ngũ Hành ---------------------------------------------------------------

# khắc = "overcomes". Kim → Mộc → Thổ → Thủy → Hỏa → Kim
KHAC = {"kim": "moc", "moc": "tho", "tho": "thuy", "thuy": "hoa", "hoa": "kim"}


@dataclass(frozen=True)
class Element:
    key: str
    vi: str          # internal only — never rendered
    en: str
    zh: str
    glyph: str
    color: str       # badge fill
    ink: str         # badge glyph colour
    palette: str     # prompt fragment


ELEMENTS = {
    e.key: e
    for e in [
        Element("kim", "Kim", "METAL", "金", "金", "#c9ced6", "#3a4048",
                "silver and pearl white palette, polished metal highlights"),
        Element("moc", "Mộc", "WOOD", "木", "木", "#4e9e5f", "#eafff0",
                "jade green palette, living wood and leaves"),
        Element("thuy", "Thủy", "WATER", "水", "水", "#2f7fd1", "#eaf4ff",
                "deep blue palette, flowing water and mist"),
        Element("hoa", "Hỏa", "FIRE", "火", "火", "#d4462f", "#fff0ea",
                "crimson and ember orange palette, firelight"),
        Element("tho", "Thổ", "EARTH", "土", "土", "#b3822f", "#fff6e2",
                "ochre and gold palette, warm earth tones"),
    ]
}

# A neutral cost symbol, like the colourless energy on the reference card.
STAR = Element("star", "Vô", "VOID", "無", "★", "#e6e6e6", "#4a4a4a", "")


def symbol(key: str) -> Element:
    """Cost symbols may be an element or the neutral star."""
    return STAR if key == "star" else ELEMENTS[key]


def weakness(element: str) -> str:
    """The element that overcomes me (×2 damage)."""
    return next(k for k, v in KHAC.items() if v == element)


def resistance(element: str) -> str:
    """The element I overcome (-30 damage)."""
    return KHAC[element]


# --- Lục Đạo ----------------------------------------------------------------


@dataclass(frozen=True)
class Realm:
    key: str
    vi: str          # internal only — never rendered
    en: str
    zh: str
    glyph: str
    hp_bias: float
    dmg_bias: float
    elements: tuple  # ngũ hành that fit this realm — used when rolling a new card
    style: str       # prompt fragment


REALMS = {
    r.key: r
    for r in [
        Realm("thien", "Tiên", "CELESTIAL", "天人", "☸", 1.20, 0.90,
              ("kim", "tho", "thuy"),
              "radiant halo, flowing silk robes, floating lotus, serene divine light"),
        Realm("a_tu_la", "A-tu-la", "ASURA", "阿修羅", "⚔", 0.90, 1.30,
              ("kim", "hoa"),
              "armored warlord, multiple arms, storm clouds, furious battle aura"),
        Realm("nhan", "Người", "MORTAL", "人間", "人", 1.00, 1.00,
              ("tho", "moc", "thuy"),
              "grounded human figure, period clothing, grounded realistic lighting"),
        Realm("suc_sinh", "Yêu", "BEAST", "畜生", "狐", 1.00, 1.10,
              ("moc", "tho", "thuy"),
              "animal-spirit hybrid, fur and scales, wild untamed nature"),
        Realm("nga_quy", "Ma", "WRAITH", "餓鬼", "鬼", 0.80, 1.20,
              ("thuy", "hoa", "moc"),
              "gaunt starving spectre, drifting smoke and ash, pale cold glow"),
        Realm("dia_nguc", "Quỷ", "INFERNAL", "地獄", "焱", 1.10, 1.15,
              ("hoa", "kim", "tho"),
              "horned demon, hellfire and chains, cracked obsidian ground"),
    ]
}


# --- Rarity -----------------------------------------------------------------


@dataclass(frozen=True)
class Rarity:
    key: str
    label: str
    drop: float          # pack drop rate, must sum to 1.0
    budget: float        # stat multiplier
    tier: str            # "fast" or "best" — provider maps this to a model
    steps: int
    art_px: int          # long edge in px; the other edge follows the measured window
    full_art: bool       # art bleeds behind the whole card
    max_attacks: int
    quality: str         # prompt fragment


# Rarity ladder. "fast" is a cheap distilled model, "best" a full one —
# see PROVIDERS in image.py for what each maps to.
RARITIES = {
    r.key: r
    for r in [
        Rarity("normal", "NORMAL", 0.70, 1.00, "fast", 4, 1024,
               False, 1, "clean illustration, simple background"),
        Rarity("rare", "RARE", 0.22, 1.15, "fast", 8, 1152,
               False, 2, "detailed illustration, atmospheric background, rim light"),
        Rarity("super_rare", "SUPER RARE", 0.07, 1.35, "best", 20, 1440,
               True, 2, "highly detailed key art, dramatic cinematic lighting, "
                        "intricate ornament, volumetric god rays"),
        Rarity("ultra_rare", "ULTRA RARE", 0.01, 1.60, "best", 28, 1600,
               True, 2, "masterpiece key art, breathtaking cinematic composition, "
                        "intricate gold filigree, volumetric light, glowing particles, "
                        "extreme detail"),
    ]
}

RARITY_ORDER = list(RARITIES)

BASE_HP = 100
BASE_DMG = 40


def expected_hp(realm: str, rarity: str, level: int) -> int:
    hp = BASE_HP * REALMS[realm].hp_bias * RARITIES[rarity].budget * (1 + level / 20)
    return round(hp / 10) * 10


def expected_damage(realm: str, rarity: str, level: int) -> int:
    dmg = BASE_DMG * REALMS[realm].dmg_bias * RARITIES[rarity].budget * (1 + level / 20)
    return round(dmg / 10) * 10


# --- Rendered vocabulary ----------------------------------------------------

# Words a temple-goer would recognise, not generic game stats — and
# deliberately not the Pokémon vocabulary (HP / Level / Stage / Weakness /
# Resistance / Retreat).
#
#   陽壽  the lifespan allotted in the underworld's ledger
#   道行  cultivation merit attained over years of practice
#   劫    the tribulation that must be survived to ascend a stage
#   剋    the ngũ hành element that overcomes this one
#   護    the ward that blunts an attack
#   遁    the escape art (土遁, 遁甲) — the cost of slipping away
LABELS = {
    "en": {
        "vitality": "LIFESPAN", "rank": "MERIT", "phase": "TRIAL",
        "bane": "CLASH", "ward": "WARD", "shift": "ESCAPE",
    },
    "zh": {
        "vitality": "陽壽", "rank": "道行", "phase": "劫",
        "bane": "剋", "ward": "護", "shift": "遁",
    },
}
LANGS = tuple(LABELS)
