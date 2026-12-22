#!/usr/bin/env python3
"""Render a self-contained 57-second GasGolf demo video from local evidence.

Requires Pillow and ffmpeg. The output is docs/demo_video.mp4.
No wallet, network access, or external media is required.
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
OUT = ROOT / "docs" / "demo_video.mp4"

W, H = 1280, 720
BG_TOP = (5, 14, 11)
BG_BOTTOM = (10, 28, 21)
INK = (238, 248, 240)
MUTED = (145, 170, 153)
GREEN = (166, 255, 77)
GREEN_DIM = (96, 180, 92)
PANEL = (13, 29, 23)
PANEL_EDGE = (33, 64, 49)
WHITE = (255, 255, 255)

FONT_DIR = Path(r"C:\Windows\Fonts") if Path(r"C:\Windows\Fonts").exists() else Path("/usr/share/fonts/truetype/liberation")


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = {
        "bold": ["segoeuib.ttf", "seguisb.ttf", "arialbd.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"],
        "regular": ["segoeui.ttf", "arial.ttf", "LiberationSans-Regular.ttf", "DejaVuSans.ttf"],
        "mono": ["consola.ttf", "cour.ttf", "LiberationMono-Regular.ttf", "DejaVuSansMono.ttf"],
        "monobold": ["consolab.ttf", "courbd.ttf", "LiberationMono-Bold.ttf", "DejaVuSansMono-Bold.ttf"],
    }
    for candidate in candidates[name]:
        path = FONT_DIR / candidate
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


F_TITLE = font("bold", 50)
F_SUB = font("regular", 25)
F_BODY = font("regular", 25)
F_SMALL = font("regular", 20)
F_TINY = font("regular", 16)
F_MONO = font("mono", 19)
F_MONOB = font("monobold", 20)
F_NUM = font("bold", 78)


def bg() -> Image.Image:
    img = Image.new("RGB", (W, H), BG_TOP)
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        for x in range(W):
            px[x, y] = (r, g, b)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((860, -260, 1540, 420), fill=(70, 190, 80, 46))
    gd.ellipse((-360, 470, 360, 1190), fill=(40, 130, 85, 34))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    return Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")


def brand(img: Image.Image) -> None:
    draw = ImageDraw.Draw(img)
    logo = Image.open(ASSETS / "gasgolf-logo.png").convert("RGB").resize((48, 48), Image.Resampling.LANCZOS)
    img.paste(logo, (58, 34))
    draw.text((118, 40), "GasGolf", font=font("bold", 26), fill=INK)
    draw.text((1226, 44), "Track 1 · Build a Subnet", font=F_SMALL, fill=MUTED, anchor="ra")
    draw.line((58, 98, 1222, 98), fill=(34, 61, 48), width=1)
    draw.text((58, 682), "github.com/KOL2016/gasgolf", font=F_SMALL, fill=MUTED)
    draw.text((1222, 682), "GasGolf demo · 2026-12-23", font=F_SMALL, fill=MUTED, anchor="ra")


def title(draw: ImageDraw.ImageDraw, text: str, y: int = 126) -> None:
    draw.text((60, y), text, font=F_TITLE, fill=INK)


def wrapped(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for word in words:
        test = (cur + " " + word).strip()
        box = draw.textbbox((0, 0), test, font=fnt)
        if box[2] - box[0] <= max_width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def bullets(draw: ImageDraw.ImageDraw, x: int, y: int, items: list[tuple[str, str]], width: int, gap: int = 22) -> int:
    """Draw (bold lead, body) bullets. Returns y after the last bullet."""
    for lead, body in items:
        draw.ellipse((x, y + 10, x + 9, y + 19), fill=GREEN)
        tx = x + 24
        if lead:
            draw.text((tx, y), lead, font=F_BOLD, fill=INK)
            lead_width = draw.textbbox((0, 0), lead, font=F_BOLD)[2]
            tx += lead_width + 12
        lines = wrapped(draw, body, F_BODY, width - (tx - x))
        for line in lines:
            draw.text((tx, y), line, font=F_BODY, fill=MUTED)
            tx = x + 24
            y += 35
        y += gap
    return y


F_BOLD = font("bold", 25)


def panel(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int = 18) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=PANEL, outline=PANEL_EDGE, width=2)


def terminal(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, lines: list[str]) -> None:
    panel(draw, (x, y, x + w, y + h), 18)
    for i, color in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        draw.ellipse((x + 22 + i * 24, y + 19, x + 34 + i * 24, y + 31), fill=color)
    draw.line((x + 2, y + 48, x + w - 2, y + 48), fill=PANEL_EDGE, width=1)
    ty = y + 68
    for line in lines:
        color = GREEN if line.startswith("$") else (215, 230, 220)
        draw.text((x + 28, ty), line, font=F_MONO, fill=color)
        ty += 31


def cover() -> Image.Image:
    img = bg()
    d = ImageDraw.Draw(img)
    # subtle diagonal accent lines
    for offset in range(-360, 1000, 56):
        d.line((offset, H, offset + 460, 0), fill=(25, 52, 39), width=1)
    badge = "BITTENSOR GLOBAL HACKATHON 2026 · TRACK 1"
    badge_w = d.textbbox((0, 0), badge, font=font("bold", 13))[2]
    d.rounded_rectangle((44, 42, 60 + badge_w + 16, 70), radius=14, outline=GREEN_DIM, width=2)
    d.text((60, 49), badge, font=font("bold", 13), fill=GREEN)
    d.text((58, 112), "GasGolf", font=font("bold", 112), fill=GREEN)
    d.line((62, 254, 338, 254), fill=GREEN, width=5)
    d.text((60, 282), "Verifiable EVM gas-optimization", font=font("regular", 35), fill=INK)
    d.text((60, 326), "bounty subnet on Bittensor", font=font("regular", 35), fill=INK)
    chips = ["NETUID 758", "3 NEURONS", "TEMPO 360", "BURN 0.51 TAO"]
    cx = 60
    for chip in chips:
        tw = d.textbbox((0, 0), chip, font=F_SMALL)[2]
        d.rounded_rectangle((cx, 414, cx + tw + 34, 456), radius=12, fill=(15, 44, 29), outline=(54, 108, 62), width=1)
        d.text((cx + 17, 424), chip, font=F_SMALL, fill=GREEN)
        cx += tw + 48
    d.text((60, 622), "github.com/KOL2016/gasgolf", font=font("bold", 24), fill=INK)
    d.text((60, 658), "Canonical repository · local evaluation reproducible", font=F_SMALL, fill=MUTED)

    logo = Image.open(ASSETS / "gasgolf-logo.png").convert("RGB").resize((300, 300), Image.Resampling.LANCZOS)
    mask = Image.new("L", (300, 300), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 299, 299), radius=50, fill=255)
    img.paste(logo, (880, 214), mask)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((810, 140, 1250, 590), outline=(130, 235, 90, 110), width=3)
    return Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")


def slide_problem() -> Image.Image:
    img = bg(); d = ImageDraw.Draw(img); brand(img); title(d, "Every optimizer claims savings.")
    d.text((60, 194), "GasGolf makes the claim verifiable.", font=font("bold", 38), fill=GREEN)
    d.text((60, 260), "A validator-published EVM bytecode task becomes a falsifiable, on-chain reward.", font=F_SUB, fill=MUTED)

    cards = [
        ("01", "Task", "Baseline runtime bytecode, interface, public calldata, hardfork, minimum gain."),
        ("02", "Optimize", "Miners submit smaller or faster candidate runtime bytecode."),
        ("03", "Verify", "Same EthereumJS EVM executes public + seed-derived holdout calldata."),
        ("04", "Reward", "Return data, revert status and logs must all match. Gas savings become score."),
    ]
    cw = 278
    for i, (num, head, body) in enumerate(cards):
        x = 60 + i * (cw + 22)
        panel(d, (x, 330, x + cw, 618), 16)
        d.text((x + 20, 350), num, font=font("bold", 32), fill=GREEN)
        d.text((x + 20, 398), head, font=F_BOLD, fill=INK)
        yy = 440
        for line in wrapped(d, body, F_SMALL, cw - 40):
            d.text((x + 20, yy), line, font=F_SMALL, fill=MUTED)
            yy += 28
    d.text((60, 644), "No trust in the miner's claim. Only reproducible execution.", font=F_SUB, fill=INK)
    return img


def slide_local_demo() -> Image.Image:
    img = bg(); d = ImageDraw.Draw(img); brand(img); title(d, "Live local evaluation")
    lines = [
        "$ python scripts/run_local_demo.py",
        "task                base gas  cand gas    saved   score  status",
        "add-zero-v1              432       288   33.33%    3333  ok",
        "double-v1                464       384   17.24%    1724  ok",
        "dup-pop-v1               416       288   30.76%    3076  ok",
        "square-v1               1344       416   69.04%    6904  ok",
        "negative-control         432       288    0.00%       0  semantic mismatch on case 0",
    ]
    terminal(d, 60, 205, 1160, 278, lines)
    panel(d, (60, 512, 1220, 638), 18)
    d.text((86, 530), "WHY THE NEGATIVE CONTROL EARNS ZERO", font=font("bold", 19), fill=GREEN)
    d.text((86, 565), "It is 33% cheaper, but returns a constant instead of the input value. The semantic gate rejects it.", font=F_BODY, fill=INK)
    return img


def slide_attestation() -> Image.Image:
    img = bg(); d = ImageDraw.Draw(img); brand(img); title(d, "Deterministic attestations")
    cmd = "$ gasgolf-eval evaluate --task tasks/square.json --optimize"
    lines = [
        cmd,
        '  "task_id": "square-v1",',
        '  "baseline_gas": 1344,   "candidate_gas": 416,',
        '  "gas_saved_bps": 6904,  "semantic_match": true,',
        '  "basis": "4 public + 12 seed-derived fuzz cases",',
        '  "attestation": "0x17250db4565847183a21821369f01a16..."',
    ]
    terminal(d, 60, 205, 760, 292, lines)
    panel(d, (850, 205, 1220, 540), 18)
    d.text((880, 230), "26 / 26", font=F_NUM, fill=GREEN)
    d.text((882, 320), "tests passing", font=F_SUB, fill=INK)
    d.line((880, 366, 1190, 366), fill=PANEL_EDGE, width=1)
    d.text((882, 388), "Reproducible by anyone", font=F_BOLD, fill=INK)
    for i, line in enumerate(["No miner trust required", "Public + holdout calldata", "Machine-readable receipts"]):
        d.text((882, 420 + i * 32), "• " + line, font=F_SMALL, fill=MUTED)
    d.text((60, 575), "Every score ships with task hash, candidate hash, evaluation seed and attestation.", font=F_BODY, fill=MUTED)
    d.text((60, 625), "The verdict can be replayed. No validator reputation or shadowy benchmark needed.", font=F_BODY, fill=INK)
    return img


def slide_incentives() -> Image.Image:
    img = bg(); d = ImageDraw.Draw(img); brand(img); title(d, "Incentives that resist winner-take-all")
    data = [("square-v1", 6904), ("add-zero-v1", 3333), ("dup-pop-v1", 3076), ("double-v1", 1724)]
    x0, y0, maxw = 86, 250, 450
    d.text((62, 208), "LOCAL DEMO SCORES (bps)", font=font("bold", 18), fill=GREEN)
    for i, (name, val) in enumerate(data):
        yy = y0 + i * 68
        d.text((62, yy), name, font=F_SMALL, fill=INK)
        bw = int(maxw * val / 6904)
        d.rounded_rectangle((62, yy + 29, 62 + maxw, yy + 51), radius=10, fill=(17, 36, 28))
        d.rounded_rectangle((62, yy + 29, 62 + bw, yy + 51), radius=10, fill=GREEN if i == 0 else GREEN_DIM)
        d.text((62 + maxw + 18, yy + 21), f"{val}", font=F_MONOB, fill=INK)
    items = [
        ("Score.", "Gas saved in basis points, gated by semantic equivalence."),
        ("Weights.", "Proportional to score^1.5, with a 35% per-miner cap."),
        ("Bounties.", "Top three valid submissions split the pool 60% / 25% / 15%."),
        ("Sybil resistance.", "Repeated low-quality submissions earn no score; copying winners adds no gas savings."),
    ]
    bullets(d, 680, 205, items, 530, 13)
    return img


def slide_testnet() -> Image.Image:
    img = bg(); d = ImageDraw.Draw(img); brand(img); title(d, "Live on Bittensor testnet")
    panel(d, (60, 205, 540, 512), 20)
    d.text((88, 224), "Testnet NetUID", font=F_SUB, fill=MUTED)
    d.text((86, 275), "758", font=font("bold", 150), fill=GREEN)
    d.text((90, 448), "3 neurons · tempo 360 · burn 0.51 TAO", font=F_SMALL, fill=INK)
    d.text((90, 476), "live loop · 2026-12-23", font=F_SMALL, fill=MUTED)
    facts = [
        ("Network", "Bittensor testnet · wss://test.finney.opentensor.ai:443"),
        ("Identity", "KOL2016 · github.com/KOL2016/gasgolf"),
        ("Live loop", "miner→validator→evaluate→commit-reveal set_weights"),
        ("Weights", "Weights[758][0]=[(1,65535),(2,65535)]"),
    ]
    yy = 215
    for k, v in facts:
        d.text((590, yy), k.upper(), font=font("bold", 16), fill=GREEN)
        lines = wrapped(d, v, F_BODY, 610)
        yy += 24
        for line in lines:
            d.text((590, yy), line, font=F_BODY, fill=INK)
            yy += 33
        yy += 13
    d.text((60, 590), "Reference validator and miner neurons are included in the repository.", font=F_BODY, fill=MUTED)
    d.text((60, 630), "Every evaluation is replayable on top of Bittensor's incentive layer.", font=F_BODY, fill=INK)
    return img


def slide_gtm() -> Image.Image:
    img = bg(); d = ImageDraw.Draw(img); brand(img); title(d, "From verifiable audit to subnet market")
    panel(d, (60, 208, 600, 610), 18)
    d.text((88, 232), "WEDGE", font=font("bold", 18), fill=GREEN)
    lines = [
        "Free verifiable gas-audit report for an EVM bytecode target",
        "Convert findings into paid optimization bounty pools",
        "Miners compete; validators attest deterministic savings",
        "Top three miners share each task bounty 60 / 25 / 15",
    ]
    yy = 276
    for i, line in enumerate(lines):
        d.text((88, yy), f"0{i+1}", font=font("bold", 24), fill=GREEN)
        for j, part in enumerate(wrapped(d, line, F_BODY, 455)):
            d.text((142, yy + j * 34), part, font=F_BODY, fill=INK)
        yy += 78
    panel(d, (630, 208, 1220, 610), 18)
    d.text((660, 232), "FIRST CUSTOMERS", font=font("bold", 18), fill=GREEN)
    for i, (head, body) in enumerate([
        ("Rollups & L2s", "Sequencers pay recurring gas for hot paths and system contracts."),
        ("High-gas dApps", "DeFi, bridges and MEV infrastructure optimize for marginal cost."),
        ("Audit & performance teams", "Turn one-off reviews into measurable, contestable savings."),
    ]):
        yb = 280 + i * 102
        d.text((660, yb), head, font=F_BOLD, fill=INK)
        for j, line in enumerate(wrapped(d, body, F_SMALL, 520)):
            d.text((660, yb + 33 + j * 28), line, font=F_SMALL, fill=MUTED)
    d.text((60, 644), "Start narrow: EVM runtime bytecode savings. Expand with the proof-of-execution layer.", font=F_SUB, fill=INK)
    return img


def slide_close() -> Image.Image:
    img = bg(); d = ImageDraw.Draw(img)
    # fade-like glow for closing
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((390, 60, 890, 560), fill=(70, 190, 80, 50))
    glow = glow.filter(ImageFilter.GaussianBlur(100))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(img)
    logo = Image.open(ASSETS / "gasgolf-logo.png").convert("RGB").resize((148, 148), Image.Resampling.LANCZOS)
    img.paste(logo, (566, 104))
    d.text((640, 282), "GasGolf", font=font("bold", 78), fill=INK, anchor="ma")
    d.text((640, 386), "Verifiable EVM gas-optimization bounty subnet", font=font("regular", 31), fill=MUTED, anchor="ma")
    d.text((640, 430), "native to Bittensor", font=font("regular", 31), fill=GREEN, anchor="ma")
    d.text((640, 532), "https://github.com/KOL2016/gasgolf", font=font("bold", 30), fill=INK, anchor="ma")
    d.text((640, 585), "Testnet NetUID 758  ·  Track 1: Build a Subnet", font=F_SUB, fill=MUTED, anchor="ma")
    return img


def render() -> Path:
    ffmpeg = shutil.which("ffmpeg") or r"C:\Users\15836\.workbuddy\binaries\ffmpeg\bin\ffmpeg.exe"
    if not Path(ffmpeg).exists():
        raise SystemExit("ffmpeg not found")

    slides = [
        (cover(), 5.0),
        (slide_problem(), 7.0),
        (slide_local_demo(), 10.0),
        (slide_attestation(), 8.0),
        (slide_incentives(), 8.0),
        (slide_testnet(), 8.0),
        (slide_gtm(), 7.0),
        (slide_close(), 5.0),
    ]
    with tempfile.TemporaryDirectory(prefix="gasgolf_video_") as tmp:
        tmpdir = Path(tmp)
        manifest = []
        for i, (img, duration) in enumerate(slides, start=1):
            path = tmpdir / f"slide_{i:02d}.png"
            img.save(path)
            manifest.append(f"file '{path.as_posix()}'\nduration {duration}\n")
        # concat demuxer needs the last image repeated once so its duration is kept
        manifest.append(f"file '{(tmpdir / f'slide_{len(slides):02d}.png').as_posix()}'\n")
        manifest_path = tmpdir / "slides.txt"
        manifest_path.write_text("".join(manifest), encoding="utf-8")
        OUT.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(manifest_path),
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-vf", "fps=30,format=yuv420p",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-c:a", "aac", "-b:a", "64k", "-shortest",
            "-movflags", "+faststart", str(OUT),
        ]
        subprocess.run(cmd, check=True)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    render()