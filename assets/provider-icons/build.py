#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# ///
"""Build the tick3d provider icon pack.

This script is the source of truth for every icon. It writes one SVG per icon,
manifest.json and preview.html. The preview embeds the same SVG markup, so the
preview and the files cannot drift.

Run: uv run assets/provider-icons/build.py
Run with --check to fail when a generated file differs from the files on disk.
"""

import json
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

HERE = Path(__file__).resolve().parent
INK = "#000000"
WHITE = "#FFFFFF"
QLIK_GREEN = "#009845"
YELLOW = "#FFE14D"
CLAWD = "#E8784E"
CREAM = "#FDE8D7"

# Grid: 24 x 24. The tile is 19 x 19 at (1.75, 1.75) with a 1.5 ink stroke.
# The shadow is the same tile, moved 1.75 right and down. The outer edge of the
# shadow stroke ends at 23.25, so nothing clips at the viewBox edge.
TILE = 'x="{x}" y="{x}" width="19" height="19" rx="4"'
C = 11.25  # center of the tile

Badge = Literal["qlik"]
Category = Literal["active", "popular"]


@dataclass(frozen=True)
class Icon:
    id: str
    name: str
    category: Category
    fill: str
    glyph: str
    note: str
    badge: Badge | None = None
    overlay: str = ""
    accent_color: str | None = None


def p(v: float) -> str:
    return f"{round(v, 2):g}"


def pts(points: list[tuple[float, float]]) -> str:
    return "M" + "L".join(f"{p(x)} {p(y)}" for x, y in points) + "Z"


def band_bottom(y: float) -> str:
    return f"M1.75 {y}H20.75V16.75A4 4 0 0 1 16.75 20.75H5.75A4 4 0 0 1 1.75 16.75Z"


def band_top(y: float) -> str:
    return f"M1.75 {y}V5.75A4 4 0 0 1 5.75 1.75H16.75A4 4 0 0 1 20.75 5.75V{y}Z"


def stroke(d: str, width: float = 2.25, color: str = INK, join: str = "round", cap: str = "round") -> str:
    return (
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
        f'stroke-linecap="{cap}" stroke-linejoin="{join}"/>'
    )


def shape(d: str, fill: str = INK, outline: float | None = None) -> str:
    extra = f' stroke="{INK}" stroke-width="{outline}" stroke-linejoin="round"' if outline else ""
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def rect(x: float, y: float, w: float, h: float, rx: float, fill: str = INK, outline: float | None = None) -> str:
    extra = f' stroke="{INK}" stroke-width="{outline}"' if outline else ""
    return f'<rect x="{p(x)}" y="{p(y)}" width="{p(w)}" height="{p(h)}" rx="{p(rx)}" fill="{fill}"{extra}/>'


def circle(cx: float, cy: float, r: float, fill: str = INK, outline: float | None = None) -> str:
    extra = f' stroke="{INK}" stroke-width="{outline}"' if outline else ""
    return f'<circle cx="{p(cx)}" cy="{p(cy)}" r="{p(r)}" fill="{fill}"{extra}/>'


# --- Glyphs -----------------------------------------------------------------

BIG_LEGS = "".join(rect(x, 16.5, 2.25, 4.25, 0) for x in (4.25, 8, 12.25, 16))
BIG_BOTTOM = shape(band_bottom(16.5), CREAM) + BIG_LEGS + stroke("M1.75 16.5H20.75", 1.5, cap="butt")
BIG_ARMS = rect(1.75, 9.5, 1.75, 3, 0) + rect(19, 9.5, 1.75, 3, 0)


def big_face_glyph(eye_top: float = 6.75, extra: str = "") -> str:
    eyes = rect(6.75, eye_top, 2.5, 4.5, 0) + rect(13.25, eye_top, 2.5, 4.5, 0)
    return eyes + BIG_ARMS + extra


BIG_TIE = shape(
    pts([(9.25, 11.75), (13.25, 11.75), (12.5, 13.75), (14.25, 17.75), (11.25, 20.75),
         (8.25, 17.75), (10, 13.75)]),
    YELLOW, 1.5,
)
BIG_HELMET = (
    shape(band_top(6.5), QLIK_GREEN)
    + stroke("M1.75 6.5H20.75", 1.5, cap="butt")
    + rect(10.25, 1.75, 2, 4.75, 0, WHITE)
)

COPILOT = "".join([
    rect(4.25, 8.25, 14, 10, 4),                      # head
    rect(4.5, 5.25, 6.25, 5.25, 2, WHITE, 1.5),       # left goggle
    rect(11.75, 5.25, 6.25, 5.25, 2, WHITE, 1.5),     # right goggle
    rect(8.25, 12.75, 1.75, 3, 0.875, WHITE),         # eyes
    rect(12.5, 12.75, 1.75, 3, 0.875, WHITE),
])

GLYPHS: dict[str, str] = {
    "claude": big_face_glyph(),
    "claude-work": big_face_glyph(5.75, BIG_TIE),
    "claude-aisdlc": big_face_glyph(9),
    "copilot": COPILOT,
    "codex": "".join([
        circle(11, 10.25, 4),                         # cloud body
        circle(7.25, 12.75, 3),
        circle(15, 12.5, 3.25),
        rect(7.25, 12, 7.75, 3.75, 0),
        stroke("M8.5 10.5L10.5 12.25L8.5 14", 1.75, WHITE),   # prompt ">"
        stroke("M12 14H14.25", 1.75, WHITE),                   # prompt "_"
    ]),
    "antigravity": "".join([
        stroke("M6.25 18.5V14a5 5 0 0 1 10 0v4.5", 3, join="miter", cap="butt"),
        circle(C, 4.75, 1.6),
    ]),
    "opencode": "".join([
        rect(7.75, 11.25, 7, 4, 0, WHITE),
        rect(6.25, 5.75, 10, 11, 0.5, "none", 3),
    ]),
    "cursor": "".join([
        shape("M11.25 4.25L17.31 7.75V14.75L11.25 18.25L5.19 14.75V7.75Z"),
        shape("M11.25 5.9L15.88 8.58L11.25 11.25L6.62 8.58Z", WHITE),
        stroke("M11.25 11.25V18", 1.25, WHITE),
    ]),
    "windsurf": stroke(
        "M4.75 7.75q3.25-2.5 6.5 0t6.5 0M4.75 11.25q3.25-2.5 6.5 0t6.5 0M4.75 14.75q3.25-2.5 6.5 0t6.5 0",
        2,
    ),
    "cline": "".join([
        stroke("M11.25 8V5.75", 2),
        circle(C, 4.75, 1.5),
        rect(3.75, 11, 2, 4, 0.75),
        rect(16.75, 11, 2, 4, 0.75),
        rect(5.25, 8, 12, 10, 3.5),
        rect(8.25, 11, 2, 3.75, 1, WHITE),
        rect(12.25, 11, 2, 3.75, 1, WHITE),
    ]),
    "roo-code": "".join([
        # A kangaroo in profile: tail, body, neck, head, ears and a long foot.
        stroke("M8.25 15.25Q6 17.75 3.75 18.25", 2.25),
        '<ellipse cx="10.25" cy="13.5" rx="4.5" ry="3.5" fill="#000000" transform="rotate(-35 10.25 13.5)"/>',
        stroke("M12 11.5L14 8", 3),
        '<ellipse cx="15.25" cy="7.25" rx="2.75" ry="1.9" fill="#000000" transform="rotate(12 15.25 7.25)"/>',
        shape("M13.25 6.6L12.25 2.75L15.25 5.5Z"),
        stroke("M14.5 11.25L16.25 12.75", 1.5),
        stroke("M11 16.25L12.25 18.5H17", 2),
        circle(15.6, 6.8, 0.65, "#FF9EB0"),
    ]),
    "aider": "".join([
        stroke("M4 11.25H18.5", 2.5),
        circle(C, C, 3.5, WHITE, 2.25),
    ]),
    "kiro": "".join([
        shape(
            "M6.25 18V10.5a5 5 0 0 1 10 0V18l-1.67-1.5-1.66 1.5-1.67-1.5-1.67 1.5-1.66-1.5Z",
            WHITE, 1.5,
        ),
        rect(8.6, 9.25, 1.6, 2.75, 0.8),
        rect(12.3, 9.25, 1.6, 2.75, 0.8),
    ]),
    "pi": stroke("M5.25 7.5H17.25M9 7.5V17.5M13.5 7.5V15.25q0 2.25 2.25 2.25", 2.5),
    "goose": "".join([
        stroke("M11 8C11 12 7 12.5 7.75 17.75", 3.25),
        circle(11.5, 7.5, 3),
        shape("M14 6.25L18.5 7.75L14 9.25Z", "#FF8A3D", 1.25),
        circle(11.25, 6.75, 0.9, WHITE),
    ]),
    "amp": shape("M12.75 4.25L6.5 12.75H11L9.75 18.25L16 9.75H11.5Z"),
    "gemini": shape(
        "M11.25 3.75C11.75 8.5 14 10.75 18.75 11.25C14 11.75 11.75 14 11.25 18.75"
        "C10.75 14 8.5 11.75 3.75 11.25C8.5 10.75 10.75 8.5 11.25 3.75Z",
        WHITE, 1.5,
    ),
    "openai": "".join(
        f'<rect x="8.25" y="4.5" width="6" height="13.5" rx="3" fill="none" stroke="{INK}" '
        f'stroke-width="2" transform="rotate({a} {C} {C})"/>'
        for a in (0, 60, 120)
    ),
    "anthropic": "".join([
        shape(pts([(3, 18), (6.25, 4.75), (11.5, 4.75), (14.75, 18), (11.75, 18), (8.88, 12.75),
                   (6, 18)]), CLAWD, 1.5),
        rect(7.5, 6.75, 1.25, 2.25, 0),
        rect(9.25, 6.75, 1.25, 2.25, 0),
        shape(pts([(13.75, 4.75), (16.25, 4.75), (19.5, 18), (17, 18)])),
    ]),
    "grok": "".join([
        f'<circle cx="{C}" cy="{C}" r="5.5" fill="none" stroke="{INK}" stroke-width="2.5"/>',
        stroke("M5 17.5L17.5 5", 5, WHITE, cap="butt"),
        stroke("M4.75 17.75L17.75 4.75", 2.5),
    ]),
    "ollama": "".join([
        # Outline llama head, like the Ollama mark: tall ears, eyes and a snout.
        rect(7, 3.75, 2.5, 6.5, 1.25, WHITE, 1.75),
        rect(13, 3.75, 2.5, 6.5, 1.25, WHITE, 1.75),
        rect(5.5, 8.25, 11.5, 10.25, 4.5, WHITE, 1.75),
        circle(8.85, 12, 1.05),
        circle(13.65, 12, 1.05),
        f'<ellipse cx="{C}" cy="15.1" rx="2.4" ry="1.65" fill="none" stroke="{INK}" stroke-width="1.5"/>',
        circle(C, 14.85, 0.7),
    ]),
    "openrouter": "".join([
        stroke("M4.25 11.25H7.5C10.5 11.25 10.5 7 13.5 7H15M7.5 11.25C10.5 11.25 10.5 15.5 13.5 15.5H15", 2.25),
        shape("M14.75 4.5L18.75 7L14.75 9.5Z"),
        shape("M14.75 13L18.75 15.5L14.75 18Z"),
    ]),
    "mistral": shape(
        # A pixel "M" on a 5 x 5 grid with 2.8 cells, from (4.25, 4.25).
        "M4.25 4.25h2.8v14h-2.8z"
        "M15.45 4.25h2.8v14h-2.8z"
        "M7.05 7.05h2.8v2.8h-2.8z"
        "M12.65 7.05h2.8v2.8h-2.8z"
        "M9.85 9.85h2.8v2.8h-2.8z"
    ),
    "deepseek": "".join([
        shape(
            "M4.25 12.5C4.25 8.75 8.75 7.5 12 9C14.25 10 15.25 12 17 11.25L18.75 8.5"
            "C19 12.75 17 14.25 15.25 14.25C14 16.75 11.5 17.75 9 17.25C6.25 16.75 4.25 15 4.25 12.5Z",
            WHITE, 1.5,
        ),
        circle(7.75, 12, 1),
    ]),
    "bedrock": "".join([
        stroke("M4.75 11.75L11.25 15L17.75 11.75M4.75 15L11.25 18.25L17.75 15", 2),
        shape("M11.25 4.75L17.75 8.25L11.25 11.75L4.75 8.25Z", WHITE, 1.75),
    ]),
    "vertex": "".join([
        stroke("M5.5 7.25L11.25 16.5L17 7.25", 2.5),
        circle(5.5, 7.25, 2.1, WHITE, 1.5),
        circle(17, 7.25, 2.1, WHITE, 1.5),
        circle(11.25, 16.5, 2.1, INK),
    ]),
    "terminal": "".join([
        shape("M1.75 7V5.75a4 4 0 0 1 4-4h11a4 4 0 0 1 4 4V7Z"),
        stroke("M6.25 10.75L9.25 13.25L6.25 15.75", 2.25),
        stroke("M11.25 15.75H16", 2.25),
    ]),
}

BADGES: dict[Badge, str] = {
    # A Qlik-green "Q" sticker in the bottom-right corner.
    "qlik": "".join([
        circle(17.5, 17.5, 5.25, QLIK_GREEN, 1.5),
        f'<circle cx="17.5" cy="17.5" r="2.1" fill="none" stroke="{WHITE}" stroke-width="1.6"/>',
        stroke("M18.9 18.9L20.4 20.4", 1.6, WHITE),
    ]),
}

# With a badge, the base glyph shrinks to 78 % about (2.5, 2.5): it moves up
# and left, and the badge gets the bottom-right corner.
VARIANT_GLYPH = '<g transform="translate(0.55 0.55) scale(0.78)">{}</g>'

ICONS: list[Icon] = [
    Icon("claude", "Claude", "active", CLAWD, GLYPHS["claude"],
         "Coral Clawd big face tile with ink eyes, arm stubs and four legs on a cream band.",
         overlay=BIG_BOTTOM),
    Icon("claude-work", "Claude Work", "active", CLAWD, GLYPHS["claude-work"],
         "Coral Clawd big face tile with a yellow necktie over the legs.",
         overlay=BIG_BOTTOM),
    Icon("claude-aisdlc", "Claude AI-SDLC", "active", CLAWD, GLYPHS["claude-aisdlc"],
         "Coral Clawd big face tile under a Qlik-green helmet band.",
         overlay=BIG_HELMET + BIG_BOTTOM, accent_color=QLIK_GREEN),
    Icon("codex", "Codex", "active", "#FFFFFF", GLYPHS["codex"],
         "White tile with an ink cloud that holds a white prompt."),
    Icon("antigravity", "Antigravity", "active", "#00B3FF", GLYPHS["antigravity"],
         "Blue tile with a heavy arch and a floating dot."),
    Icon("copilot", "Copilot", "active", "#B9A8FF", GLYPHS["copilot"],
         "Lilac tile with the Copilot head and white goggles."),
    Icon("copilot-aisdlc", "Copilot AI-SDLC", "active", "#B9A8FF", GLYPHS["copilot"],
         "Copilot head, smaller, with a Qlik-green Q sticker.", "qlik"),
    Icon("opencode", "OpenCode", "popular", "#FFE14D", GLYPHS["opencode"],
         "Yellow tile with a heavy square O and a white lower half."),
    Icon("cursor", "Cursor", "popular", "#FFFFFF", GLYPHS["cursor"],
         "White tile with an ink cube and a white top face."),
    Icon("windsurf", "Windsurf", "popular", "#5EE6C8", GLYPHS["windsurf"],
         "Teal tile with three waves."),
    Icon("cline", "Cline", "popular", "#FFB347", GLYPHS["cline"],
         "Orange tile with a robot head, antenna and ears."),
    Icon("roo-code", "Roo Code", "popular", "#FF9EB0", GLYPHS["roo-code"],
         "Pink tile with a kangaroo silhouette."),
    Icon("aider", "Aider", "popular", "#7CFF8A", GLYPHS["aider"],
         "Mint tile with a commit node, because Aider commits each change."),
    Icon("kiro", "Kiro", "popular", "#8B7BFF", GLYPHS["kiro"],
         "Violet tile with the white Kiro ghost."),
    Icon("pi", "Pi", "popular", "#FFFFFF", GLYPHS["pi"],
         "White tile with a heavy pi sign."),
    Icon("goose", "Goose", "popular", "#FFE14D", GLYPHS["goose"],
         "Yellow tile with a goose head and an orange beak."),
    Icon("amp", "Amp", "popular", "#FF5277", GLYPHS["amp"],
         "Red tile with a lightning bolt."),
    Icon("gemini", "Gemini", "popular", "#8AB4F8", GLYPHS["gemini"],
         "Periwinkle tile with the white four-point Gemini star."),
    Icon("openai", "OpenAI", "popular", "#FFFFFF", GLYPHS["openai"],
         "White tile with three crossed capsules, a simple OpenAI knot."),
    Icon("anthropic", "Anthropic", "popular", CREAM, GLYPHS["anthropic"],
         "Cream tile with a chunky coral A with Clawd eyes and an ink backslash."),
    Icon("grok", "Grok", "popular", "#FFFFFF", GLYPHS["grok"],
         "White tile with a ring cut by a diagonal."),
    Icon("ollama", "Ollama", "popular", "#FFFFFF", GLYPHS["ollama"],
         "White tile with an ink llama head."),
    Icon("openrouter", "OpenRouter", "popular", "#A0A8FF", GLYPHS["openrouter"],
         "Indigo-lilac tile with one route that splits in two."),
    Icon("mistral", "Mistral", "popular", "#FF8A3D", GLYPHS["mistral"],
         "Orange tile with a pixel M."),
    Icon("deepseek", "DeepSeek", "popular", "#6E8BFF", GLYPHS["deepseek"],
         "Blue tile with a white whale."),
    Icon("bedrock", "AWS Bedrock", "popular", "#FF9900", GLYPHS["bedrock"],
         "AWS-orange tile with three stacked strata."),
    Icon("vertex", "Google Vertex AI", "popular", "#4285F4", GLYPHS["vertex"],
         "Google-blue tile with a V and three nodes."),
    Icon("terminal", "Terminal", "popular", "#FFFFFF", GLYPHS["terminal"],
         "White window with an ink title bar and a prompt."),
]


def build_svg(icon: Icon) -> str:
    glyph = VARIANT_GLYPH.format(icon.glyph) if icon.badge else icon.glyph
    badge = BADGES[icon.badge] if icon.badge else ""
    reoutline = f'<rect {TILE.format(x=1.75)} fill="none" stroke="{INK}" stroke-width="1.5"/>' if icon.overlay else ""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">'
        f'<rect class="shadow" {TILE.format(x=3.5)} fill="{INK}" stroke="{INK}" stroke-width="1.5"/>'
        f'<rect {TILE.format(x=1.75)} fill="{icon.fill}" stroke="{INK}" stroke-width="1.5"/>'
        f"{icon.overlay}{reoutline}{glyph}{badge}</svg>\n"
    )


def accent(icon: Icon) -> str:
    if icon.accent_color:
        return icon.accent_color
    return QLIK_GREEN if icon.badge == "qlik" else icon.fill


def manifest() -> str:
    rows = [
        {
            "id": i.id,
            "name": i.name,
            "category": i.category,
            "file": f"{i.id}.svg",
            "accentColor": accent(i),
            "tileColor": i.fill,
            "note": i.note,
        }
        for i in ICONS
    ]
    return json.dumps({"viewBox": "0 0 24 24", "icons": rows}, indent=2) + "\n"


def verify(svg: str, icon: Icon) -> None:
    root = ET.fromstring(svg)
    assert root.tag == "{http://www.w3.org/2000/svg}svg", icon.id
    assert root.get("viewBox") == "0 0 24 24", icon.id
    banned = {"text", "filter", "linearGradient", "radialGradient", "image", "animate", "style", "use"}
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        assert tag not in banned, f"{icon.id}: <{tag}> is not allowed"


def preview(svgs: dict[str, str]) -> str:
    template = (HERE / "preview.template.html").read_text()
    data = [{"id": i.id, "name": i.name, "category": i.category, "fill": i.fill, "note": i.note} for i in ICONS]
    return template.replace("/*ICONS*/null", json.dumps(data)).replace("/*SVGS*/null", json.dumps(svgs))


def main() -> int:
    ids = [i.id for i in ICONS]
    assert len(ids) == len(set(ids)), "duplicate icon id"
    svgs = {}
    for icon in ICONS:
        svg = build_svg(icon)
        verify(svg, icon)
        svgs[icon.id] = svg.strip()

    outputs = {f"{i.id}.svg": build_svg(i) for i in ICONS}
    outputs["manifest.json"] = manifest()
    outputs["preview.html"] = preview(svgs)

    if "--check" in sys.argv:
        stale = [n for n, text in outputs.items() if not (HERE / n).exists() or (HERE / n).read_text() != text]
        if stale:
            print("Stale files, run build.py:", ", ".join(stale))
            return 1
        print(f"OK: {len(ICONS)} icons match the generated output.")
        return 0

    for name, text in outputs.items():
        (HERE / name).write_text(text)
    print(f"Wrote {len(ICONS)} SVG files, manifest.json and preview.html.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
