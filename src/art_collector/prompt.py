"""Prompt assembly.

Keyword soup gets you generic art. Current models (Gemini/Imagen, GPT-image,
Midjourney v7, Flux) follow *structured* instructions, so the prompt is built
as labelled blocks: subject, composition, style, light, palette, exclusions.

Two things make or break card art, and both are composition, not style:
  1. the moon-gate arch masks the top corners — nothing important may sit there
  2. the sutra panel is laid over the lower third on full-art tiers, so that
     band has to stay dark and quiet or the rules text becomes unreadable
"""

from .card import Card

# One locked house style for the whole set — 23 cards that each look great but
# nothing like each other is a worse set than 23 that clearly belong together.
HOUSE = (
    "painterly East-Asian fantasy illustration, confident clean linework with "
    "soft cel shading, luminous volumetric light, intricate ornament on cloth "
    "and props, semi-realistic proportions, deep matte-painting background, "
    "rich saturated colour, high detail with a readable silhouette"
)

# How close the camera sits. Commons are portraits; lords get a whole scene.
SHOT = {
    "normal": "waist-up portrait",
    "rare": "three-quarter body shot",
    "super_rare": "full body hero shot with some environment",
    "ultra_rare": "full body hero shot enthroned in a full environment",
}

COMPOSITION = (
    "single subject centred on the vertical axis, {shot}, head in the upper "
    "third, at least 12% empty margin on all four sides, nothing important in "
    "the top-left or top-right corners (an arch crops them), the whole subject "
    "and every prop inside the frame with no limb or weapon cut off"
)

LIGHT = (
    "the subject is the brightest thing in the image, rim-lit and clearly "
    "separated from its surroundings; the background sits one to two stops "
    "darker with lower contrast; the bottom third is quiet, dim and free of "
    "detail so text can be laid over it"
)

EXCLUDE = (
    "no text, no letters, no numerals, no calligraphy, no signature, no "
    "watermark, no logo, no border, no frame, no card layout, no UI, no "
    "panel edges, no collage, no split panels"
)


def _subject(card: Card) -> str:
    """The card's own description, with the YAML line-folding whitespace
    squeezed out."""
    return " ".join(card.art_prompt.split())


def build(card: Card) -> str:
    """The full structured prompt. Works as-is in Gemini, Imagen, GPT-image
    and Flux; see for_model() for platform-specific packaging."""
    r, e, q = card.realm_def, card.element_def, card.rarity_def
    comp = COMPOSITION.format(shot=SHOT[card.rarity])
    return "\n".join([
        f"A vertical fantasy trading-card illustration of {_subject(card)}.",
        "",
        f"Subject: a being of the {r.en.lower()} realm — {r.style}.",
        f"Composition: {comp}.",
        f"Style: {HOUSE}.",
        f"Lighting: {LIGHT}.",
        f"Palette: {e.palette}.",
        f"Finish: {q.quality}.",
        f"Exclude: {EXCLUDE}.",
    ])


def for_model(card: Card, model: str, size: tuple = None) -> str:
    """Repackage the same prompt the way each service wants it."""
    body = build(card)
    w, h = size or (0, 0)

    if model == "midjourney":
        # MJ wants one line and its own flags; negatives go in --no
        flat = " ".join(
            line.split(": ", 1)[-1] for line in body.splitlines()
            if line and not line.startswith("Exclude")
        )
        return (f"{flat} --ar 3:4 --style raw --stylize 300 --v 7 "
                "--no text, letters, watermark, signature, border, frame, ui")

    if model == "flux":
        # Distilled Flux runs at guidance 1, so a negative prompt does nothing —
        # the exclusions have to stay inside the positive prompt.
        return body

    if model == "gemini":
        head = f"Generate a {w}x{h} image.\n\n" if w else ""
        return head + body + (
            "\n\nIf the subject does not fit, zoom out rather than cropping it."
        )

    return body


# --- one brief for the whole set ---------------------------------------------

BRIEF_HEAD = """You are illustrating a set of {n} fantasy trading cards drawn from East Asian
folk religion — the six realms of rebirth (celestial, asura, mortal, beast,
wraith, infernal) crossed with the five elements.

Generate the images ONE AT A TIME, in the order listed. For each one, follow
the shared rules below plus that card's own line. After each image, give me the
filename to save it as.

═══ SHARED RULES — apply to every image ═══

STYLE (identical across all {n} images — this is one set, they must look like
siblings):
{house}

COMPOSITION:
{comp}

LIGHTING:
{light}

EXCLUDE:
{exclude}

FRAMING BY RANK:
  NORMAL      waist-up portrait, simple background
  RARE        three-quarter body, atmospheric background
  SUPER RARE  full body hero shot with some environment
  ULTRA RARE  full body hero shot enthroned in a full environment

If a subject will not fit the frame, zoom out — never crop it.

═══ THE {n} CARDS ═══
"""

BRIEF_TAIL = """
═══ SAVING ═══

Save each image with the exact filename given on its line. All {n} files go in
one folder. Nothing else needs to be renamed or resized.
"""


def brief(cards: list, sizes: dict) -> str:
    """A single paste-once prompt covering the whole set, for a chat model that
    can generate images (Gemini, ChatGPT). The shared rules are stated once
    instead of 23 times, so the set stays visually consistent."""
    comp = COMPOSITION.format(shot="framed as listed for its rank")
    lines = [BRIEF_HEAD.format(n=len(cards), house=HOUSE, comp=comp,
                               light=LIGHT, exclude=EXCLUDE)]
    for i, c in enumerate(cards, 1):
        w, h = sizes[c.id]
        lines.append(
            f"\n{i}. {c.id}.png  —  {w}x{h}  —  {c.rarity_def.label}"
            f"\n   {c.title} ({c.alt_title}), {c.realm_def.en.lower()} realm, "
            f"{c.element_def.en.lower()} element"
            f"\n   {_subject(c)}"
            f"\n   Realm feel: {c.realm_def.style}"
            f"\n   Palette: {c.element_def.palette}"
        )
    lines.append(BRIEF_TAIL.format(n=len(cards)))
    return "\n".join(lines)
