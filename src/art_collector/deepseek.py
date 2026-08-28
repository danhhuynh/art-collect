"""DeepSeek: text only. Used to turn a one-line card idea into an art prompt."""

import json
import os
import urllib.request

URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-chat"

SYSTEM = (
    "You write prompts for a text-to-image model that illustrates trading cards. "
    "Given a card, reply with ONE English paragraph under 70 words describing only "
    "what is visible: subject, pose, clothing, props, setting, light. "
    "No card layout, no text or lettering in the image, no style-name dropping, "
    "no preamble, no quotes."
)


def expand(card, idea: str = "") -> str:
    key = os.getenv("DEEPSEEK_API_KEY")
    if not key:
        raise SystemExit("$DEEPSEEK_API_KEY is unset")

    r = card.realm_def
    user = (
        f"Card: {card.title}"
        + (f" — {card.sub}" if card.sub else "")
        + f"\nRealm: {r.en} ({r.zh}) — {r.style}"
        f"\nElement: {card.element_def.en} ({card.element_def.zh})"
        f"\nIdea: {idea or card.art_prompt}"
    )
    req = urllib.request.Request(
        URL,
        data=json.dumps({
            "model": MODEL,
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": user}],
            "temperature": 1.0,
        }).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read())
    return data["choices"][0]["message"]["content"].strip()
