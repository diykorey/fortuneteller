"""Step 99 (docs/steps/theme-switch.md): the soft charcoal dark theme's text colours against the
page and the card grounds, as WCAG's contrast ratio. Usage: theme_contrast.py"""

TEXTS = {
    "text #e8e8e8": "e8e8e8",
    "grey #b3b3b3": "b3b3b3",
    "accent #9ab4d8": "9ab4d8",
    "up #6fcf8c": "6fcf8c",
    "down #ff9c90": "ff9c90",
}
GROUNDS = {"page #191919": "191919", "card #222222": "222222", "soft #262626": "262626"}


def luminance(hex_: str) -> float:
    def channel(c: int) -> float:
        v = c / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(int(hex_[i : i + 2], 16)) for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


if __name__ == "__main__":
    for text, t in TEXTS.items():
        print(f"{text:16}" + "  ".join(f"{g}: {ratio(t, h):.1f}" for g, h in GROUNDS.items()))
    worst = min(ratio(t, h) for t in TEXTS.values() for h in GROUNDS.values())
    print(f"lowest {worst:.2f}:1, the bar 7:1")
