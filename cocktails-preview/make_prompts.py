"""Build one photo prompt per drink of the Academy ingredient-search database (lib/bar-db).

    python cocktails-preview/make_prompts.py bar.json      # bar.json = dump of BAR_DRINKS + English names
-> cocktails-preview/prompts.json  [{id, name, glass, prompt}]

The look is locked to the "Three Dots" card (public/cards/tdd.webp): dark rustic wooden bar, warm candle-lit
speakeasy, blurred bottles and candles behind, 85mm f/1.8, 4:5 portrait, slightly elevated angle.
The glass, colour, ice and garnish come from each recipe, so every photo matches its drink.
"""
from __future__ import annotations

import colorsys
import json
import sys
from pathlib import Path

STYLE = (
    "standing on a dark rustic wooden bar counter with small natural condensation droplets on the wood, "
    "warm moody speakeasy candlelight, dark softly blurred background with liquor bottles on shelves and small "
    "candles glowing as bokeh, shallow depth of field, shot on 85mm lens at f/1.8, camera slightly elevated at a "
    "35 degree angle, vertical 4:5 portrait framing with the glass centered, photorealistic editorial cocktail "
    "photography, rich warm tones, no people, no hands, no text, no labels, no logos, no watermark"
)

GLASS = {
    "coupe": "a stemmed coupe glass",
    "martini": "a stemmed V-shaped martini glass",
    "margarita": "a stemmed margarita glass with a wide rim",
    "rocks": "a heavy cut-crystal rocks glass",
    "highball": "a tall straight highball glass",
    "collins": "a tall slim collins glass",
    "flute": "a tall champagne flute",
    "wine": "a large balloon wine glass",
    "copper_mug": "a hammered copper mug",
    "hurricane": "a curvy hurricane glass",
    "tiki": "a carved tiki mug",
    "shot": "a small shot glass",
    "mug": "a clear heat-proof glass mug with a handle",
    "pint": "a tall pint beer glass",
}

FIZZ = {"soda_water", "tonic", "ginger_beer", "ginger_ale", "cola", "lemon_soda", "grapefruit_soda", "bitter_lemon",
        "champagne", "energy_drink", "beer", "cider", "lemonade"}
CREAMY = {"cream", "milk", "irish_cream", "coconut_cream", "ice_cream", "egg"}
FOAM = {"egg"}


def colour_words(hexcode: str, keys: set[str]) -> str:
    h = hexcode.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    deg = hue * 360
    if sat < 0.18:
        base = "crystal clear" if light > 0.8 else "pale cloudy white" if light > 0.6 else "smoky grey-brown" if light > 0.25 else "near-black"
    elif deg < 12 or deg >= 340:
        base = "deep ruby red" if light < 0.45 else "bright red"
    elif deg < 25:
        base = "dark mahogany brown" if light < 0.3 else "coral red-orange"
    elif deg < 42:
        base = "dark brown" if light < 0.25 else "amber" if light < 0.5 else "peach orange" if light < 0.75 else "pale peach"
    elif deg < 58:
        base = "deep golden amber" if light < 0.45 else "golden yellow" if light < 0.75 else "pale straw yellow"
    elif deg < 75:
        base = "lemon yellow" if light < 0.75 else "pale lemon"
    elif deg < 160:
        base = "deep green" if light < 0.4 else "bright green" if light < 0.7 else "pale mint green"
    elif deg < 200:
        base = "turquoise teal"
    elif deg < 255:
        base = "electric blue" if light < 0.7 else "pale sky blue"
    elif deg < 300:
        base = "violet purple" if light < 0.6 else "soft lavender"
    else:
        base = "magenta pink" if light < 0.55 else "soft pink"
    texture = "creamy opaque" if keys & CREAMY else "translucent"
    return f"{texture} {base}"


def ice_words(glass: str, method: str, keys: set[str]) -> str:
    if method == "hot":
        return "served hot with gentle wisps of steam rising, no ice"
    if method == "blend":
        return "frozen blended slushy texture filling the glass, no separate ice cubes"
    if method == "layer":
        return "poured in clearly separated colour layers, no ice"
    if method == "bomb":
        return "a shot glass dropped into the glass, no ice"
    if glass in ("coupe", "martini", "margarita", "flute", "shot"):
        return "served straight up with no ice, the glass lightly frosted from the cold"
    if glass == "copper_mug":
        return "ice cubes showing at the rim of the mug"
    if glass in ("hurricane", "tiki") or method == "muddle":
        return "filled with crushed ice"
    if glass == "rocks":
        return "over one large clear ice cube" if method == "stir" or len(keys) <= 3 else "over clear ice cubes"
    if glass == "pint":
        return "no ice"
    return "filled with tall clear ice cubes"


def prompt_for(dr: dict, names: dict, garnish: dict) -> str:
    keys = {k for k, *_ in dr["ing"]}
    main = [names[k].split(" (")[0].lower() for k, *_ in dr["ing"] if k not in ("water", "sugar", "salt")][:5]
    parts = [
        f"The {dr['name']} cocktail in {GLASS[dr['glass']]}",
        f"made with {', '.join(main)}",
        f"the drink is {colour_words(dr['color'], keys)}",
        ice_words(dr["glass"], dr["method"], keys),
    ]
    if keys & FIZZ and dr["method"] not in ("hot", "blend"):
        parts.append("fine bubbles rising through the drink")
    if keys & FOAM and dr["method"] == "shake":
        parts.append("a thick silky white foam layer on top")
    if "beer" in keys:
        parts.append("a white beer foam head")
    g = dr["garnish"]
    if g == "salt_rim":
        parts.append("the rim coated with coarse salt")
    elif g == "sugar_rim":
        parts.append("the rim coated with sugar crystals")
    elif g != "none":
        parts.append(f"garnish: {garnish[g].lower()}")
    else:
        parts.append("no garnish")
    return ", ".join(parts) + ", " + STYLE


def main() -> None:
    src = json.loads(Path(sys.argv[1]).read_text())
    out = [
        {"id": dr["id"], "name": dr["name"], "glass": dr["glass"], "prompt": prompt_for(dr, src["names"], src["garnish"])}
        for dr in src["drinks"]
    ]
    dest = Path(__file__).with_name("prompts.json")
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"{len(out)} prompts -> {dest}")


if __name__ == "__main__":
    main()
