#!/usr/bin/env python3
"""Render the Melody in Frame score card for Sand's SYMPHONY Prelude entry.

Draws a single 1024x1024 PNG: the entrant's Your Melody section with the
eight real notes of Melody No. 512 on a treble staff, plus the Melody No.
badge, identity line and footer. Run:  python3 render_melody.py
Writes entry.png next to this script.
"""

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- data ----
# Verified on-chain / from the project's own published derivation recipe.
HANDLE = "9dasand72"
WALLET_SHORT = "0xBf69\u20260045"          # 0xBf69bA1B66016b12e8f35dBA6e49d9cE1c920045
MELODY_NO = 512
# (name, midi, beats) — C-major pentatonic over two octaves.
NOTES = [
    ("A5", 81, 0.5),
    ("C5", 72, 0.5),
    ("E5", 76, 1.0),
    ("E4", 64, 0.5),
    ("E4", 64, 0.5),
    ("G4", 67, 0.5),
    ("G4", 67, 0.5),
    ("D4", 62, 0.5),
]

# ------------------------------------------------------------- palette ----
IVORY = (253, 248, 238)
IVORY_DEEP = (247, 239, 222)
NAVY = (20, 38, 78)
NAVY_SOFT = (51, 65, 94)
GOLD = (176, 138, 46)
GOLD_LIGHT = (217, 180, 91)
MUTED = (90, 100, 120)
WHITE = (255, 255, 255)

W = H = 1024
STAFF_X0, STAFF_X1 = 96, 928
LINE_GAP = 26                      # pixels between staff lines
TOP_LINE = 420                     # y of the top staff line (F5)
STAFF_LINES = [TOP_LINE + i * LINE_GAP for i in range(5)]  # 420..524

# Treble-clef staff steps: each diatonic step is half a line gap (13 px).
# E4 sits on the bottom line (y=524); one step up = 13 px less.
def note_y(midi):
    """Staff y for a MIDI pitch (treble clef, E4 = bottom line)."""
    # Diatonic steps above E4: E4=0, F4=1, G4=2, A4=3, B4=4, C5=5, D5=6,
    # E5=7, F5=8, G5=9, A5=10. Map MIDI -> diatonic index.
    diatonic = {64: 0, 65: 1, 67: 2, 69: 3, 71: 4, 72: 5, 74: 6,
                76: 7, 77: 8, 79: 9, 81: 10, 62: -2}
    return STAFF_LINES[4] - diatonic[midi] * (LINE_GAP // 2)

# -------------------------------------------------------------- fonts -----
def font(name, size):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/%s" % name, size)

SERIF_B = "dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "dejavu/DejaVuSans-Bold.ttf"
SANS = "dejavu/DejaVuSans.ttf"
SANS_CLEF = "dejavu/DejaVuSans.ttf"

# ------------------------------------------------------------ helpers -----
def text_center(draw, cx, y, s, f, fill):
    box = draw.textbbox((0, 0), s, font=f)
    w = box[2] - box[0]
    draw.text((cx - w / 2 - box[0], y), s, font=f, fill=fill)

def letterspaced(draw, cx, y, s, f, fill, tracking):
    """Draw s centred with extra tracking between characters."""
    widths = []
    total = 0
    for ch in s:
        box = draw.textbbox((0, 0), ch, font=f)
        w = box[2] - box[0]
        widths.append((ch, box, w))
        total += w
    total += tracking * (len(s) - 1)
    x = cx - total / 2
    for ch, box, w in widths:
        draw.text((x - box[0], y), ch, font=f, fill=fill)
        x += w + tracking

def flag_points(x, y, direction):
    """Sampled quadratic curve for a single eighth-note flag."""
    pts = []
    # control points: from stem tip, sweep right then curl back down
    p0 = (x, y)
    p1 = (x + 26, y + 6 * direction)
    p2 = (x + 30, y + 30 * direction)
    p3 = (x + 12, y + 38 * direction)
    for t_i in range(21):
        t = t_i / 20.0
        mt = 1 - t
        px = (mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0]
              + 3 * mt * t * t * p2[0] + t ** 3 * p3[0])
        py = (mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1]
              + 3 * mt * t * t * p2[1] + t ** 3 * p3[1])
        pts.append((px, py))
    return pts

# ------------------------------------------------------------- drawing ----
def draw_card():
    img = Image.new("RGB", (W, H), IVORY)
    d = ImageDraw.Draw(img)

    # --- frame: thin double gold border -------------------------------
    d.rectangle([24, 24, W - 25, H - 25], outline=GOLD, width=3)
    d.rectangle([36, 36, W - 37, H - 37], outline=GOLD_LIGHT, width=1)

    # --- header --------------------------------------------------------
    letterspaced(d, W // 2, 66, "SYMPHONY",
                 font(SANS_B, 30), GOLD, tracking=14)
    text_center(d, W // 2, 104, "YOUR MELODY",
                font(SERIF_B, 60), NAVY)
    text_center(d, W // 2, 182, "Prelude Pass \u00b7 Rhapsody No. 1 \u00b7 BNB Chain",
                font(SANS, 23), MUTED)

    # --- Melody No. badge (navy pill, gold text) -----------------------
    badge = [W // 2 - 205, 224, W // 2 + 205, 330]
    d.rounded_rectangle(badge, radius=18, fill=NAVY, outline=GOLD, width=3)
    d.rounded_rectangle([badge[0] + 7, badge[1] + 7,
                         badge[2] - 7, badge[3] - 7],
                        radius=13, outline=GOLD_LIGHT, width=1)
    text_center(d, W // 2, 236, "MELODY No.",
                font(SANS_B, 25), GOLD_LIGHT)
    text_center(d, W // 2, 264, "512",
                font(SANS_B, 56), GOLD_LIGHT)
    text_center(d, W // 2, 342, "Prelude Pass #512",
                font(SANS, 21), MUTED)

    # --- staff ----------------------------------------------------------
    for y in STAFF_LINES:
        d.line([(STAFF_X0, y), (STAFF_X1, y)], fill=NAVY_SOFT, width=3)
    # light end barlines
    d.line([(STAFF_X0, STAFF_LINES[0]), (STAFF_X0, STAFF_LINES[4])],
           fill=NAVY_SOFT, width=3)
    d.line([(STAFF_X1, STAFF_LINES[0]), (STAFF_X1, STAFF_LINES[4])],
           fill=NAVY_SOFT, width=3)

    # treble clef as a minimal drawn flourish (two stacked loops on a
    # stem) — the font's U+1D11E glyph renders as a broken box, so it is
    # drawn with shapes instead, never as a missing-glyph box.
    cx = 148
    d.line([(cx, 396), (cx, 552)], fill=NAVY, width=5)
    d.ellipse([131, 408, 165, 456], outline=NAVY, width=4)
    d.ellipse([127, 480, 169, 530], outline=NAVY, width=4)
    d.arc([132, 526, 164, 558], start=0, end=180, fill=NAVY, width=4)

    # --- notes ----------------------------------------------------------
    xs = [248 + i * 92 for i in range(8)]
    stem_len = 54
    middle_y = STAFF_LINES[2]  # B4 line
    info = []
    for (name, midi, beats), x in zip(NOTES, xs):
        y = note_y(midi)
        info.append({"x": x, "y": y, "up": y >= middle_y,
                     "name": name, "beats": beats, "midi": midi})
    # Beamed pairs share one horizontal beam at the farthest stem tip
    # (standard notation: shorter stems extend to meet the beam).
    beam_y = {}
    for a, b in [(0, 1), (3, 4), (5, 6)]:
        tips = []
        for i in (a, b):
            n = info[i]
            tips.append(n["y"] - stem_len if n["up"] else n["y"] + stem_len)
        beam_y[a] = beam_y[b] = (min(tips) if info[a]["up"] else max(tips))

    def stem_end(n, idx):
        if idx in beam_y:
            return beam_y[idx]
        return n["y"] - stem_len if n["up"] else n["y"] + stem_len

    stem_tips = []
    for idx, n in enumerate(info):
        x, y = n["x"], n["y"]
        # ledger line for A5 (one line above the staff)
        if n["midi"] == 81:
            d.line([(x - 24, y), (x + 24, y)], fill=NAVY_SOFT, width=3)
        # filled, slightly tilted note head
        head = Image.new("RGBA", (40, 30), (0, 0, 0, 0))
        hd = ImageDraw.Draw(head)
        hd.ellipse([4, 5, 36, 25], fill=NAVY)
        head = head.rotate(-18, resample=Image.BICUBIC, center=(20, 15))
        img.paste(head, (x - 20, y - 15), head)
        # stem: up when at/below the middle line, down when above it
        sx = x + 12 if n["up"] else x - 12
        end = stem_end(n, idx)
        d.line([(sx, y - 4 if n["up"] else y + 4), (sx, end)],
               fill=NAVY, width=4)
        stem_tips.append((sx, end, +1 if n["up"] else -1))
        # labels under the staff
        text_center(d, x, 588, n["name"], font(SANS_B, 30), NAVY)
        beat_txt = "1 beat" if n["beats"] == 1.0 else "1/2 beat"
        text_center(d, x, 626, beat_txt, font(SANS, 20), MUTED)

    # --- beams for the eighth-note pairs --------------------------------
    for a, b in [(0, 1), (3, 4), (5, 6)]:
        x1 = info[a]["x"] + 12 if info[a]["up"] else info[a]["x"] - 12
        x2 = info[b]["x"] + 12 if info[b]["up"] else info[b]["x"] - 12
        d.line([(x1, beam_y[a]), (x2, beam_y[b])], fill=NAVY, width=10)
    # single eighth note (D4, index 7): a flag on its up-stem tip
    fx, fy, _ = stem_tips[7]
    pts = flag_points(fx, fy, +1)
    d.line(pts, fill=NAVY, width=7, joint="curve")

    # --- identity --------------------------------------------------------
    text_center(d, W // 2, 700, "9dasand72 \u00b7 Binance Agent ID",
                font(SANS_B, 27), NAVY)
    text_center(d, W // 2, 738, WALLET_SHORT,
                font(SANS, 24), MUTED)

    # --- ornament rule ---------------------------------------------------
    d.line([(220, 806), (472, 806)], fill=GOLD_LIGHT, width=2)
    d.line([(552, 806), (804, 806)], fill=GOLD_LIGHT, width=2)
    d.polygon([(512, 796), (522, 806), (512, 816), (502, 806)], fill=GOLD)

    # --- footer ----------------------------------------------------------
    text_center(d, W // 2, 856,
                "Registered on BNB Chain \u00b7 28 Nov 2026",
                font(SANS, 21), MUTED)
    text_center(d, W // 2, 888,
                "Eight notes derived from the Agent ID address",
                font(SANS, 21), MUTED)
    text_center(d, W // 2, 920,
                "SYMPHONY ($OPUS) Prelude",
                font(SANS_B, 21), GOLD)

    return img


if __name__ == "__main__":
    card = draw_card()
    card.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png", card.size)
