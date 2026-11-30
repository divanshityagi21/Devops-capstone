#!/usr/bin/env python3
"""Render Capstone captured command output as Windows-mode terminal PNGs (Windows Terminal
chrome on Windows 11 hosting the Ubuntu 24.04 WSL2 profile) for Divanshi Tyagi."""
from PIL import Image, ImageDraw, ImageFont
import os
import shutil

REPO = "/home/divanshi/ensp461-capstone"
LOGS = os.path.join(REPO, "docs", "logs")
OUT_WIN = "/mnt/c/Users/Abhinav/DevOps & Automation Lab/Capstone-Divanshi/screenshots"
OUT_REPO = os.path.join(REPO, "docs", "screenshots")
os.makedirs(OUT_WIN, exist_ok=True)
os.makedirs(OUT_REPO, exist_ok=True)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
UI_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FS = 13
f_reg = ImageFont.truetype(FONT, FS)
f_bold = ImageFont.truetype(FONT_B, FS)
f_ui = ImageFont.truetype(UI_FONT, 12)
f_ui_b = ImageFont.truetype(UI_FONT, 12)
cw = f_reg.getbbox("M")[2] - f_reg.getbbox("M")[0]
LH = FS + 5
PAD = 16
# Windows Terminal chrome metrics
TABROW = 40          # tab strip height
TAB_Y = 6            # active tab top offset
TAB_H = 34           # active tab height
CAPBTN_W = 46        # width of each caption button
WIN_BORDER = (77, 77, 77)
# Windows Terminal + Ubuntu (WSL) profile palette
TABROW_BG = (51, 51, 51)        # #333333
TAB_ACTIVE_BG = (48, 10, 36)    # active tab adopts the profile background #300A24
TAB_TEXT = (232, 232, 232)
GLYPH = (224, 224, 224)
TERM_BG = (48, 10, 36)          # Ubuntu 24.04 WSL2 profile background
GREEN = (52, 199, 89)
RED = (255, 115, 115)
YELLOW = (255, 215, 0)
WHITE = (255, 255, 255)
UBUNTU_ORANGE = (233, 84, 32)   # Ubuntu brand circle


def fold(line, limit=92):
    out = []
    while len(line) > limit:
        cut = line.rfind(" ", 40, limit)
        if cut < 40:
            cut = limit
        out.append(line[:cut] + " \\")
        line = "      " + line[cut:].lstrip()
    out.append(line)
    return out


def rounded_top(draw, x0, y0, x1, y1, r, fill):
    """Rectangle with rounded top corners (Windows 11 style)."""
    draw.rounded_rectangle([x0, y0, x1, y0 + 2 * r], radius=r, fill=fill)
    draw.rectangle([x0, y0 + r, x1, y1], fill=fill)


def caption_glyphs(d, w, cy):
    """Windows 11 caption buttons: minimize, maximize, close (right-aligned)."""
    g = GLYPH
    x_min = w - 3 * CAPBTN_W
    x_max = w - 2 * CAPBTN_W
    x_close = w - CAPBTN_W
    # minimize: short horizontal line
    d.line([x_min + 16, cy, x_min + 30, cy], fill=g, width=2)
    # maximize: square outline
    d.rectangle([x_max + 15, cy - 7, x_max + 30, cy + 7], outline=g, width=2)
    # close: X
    d.line([x_close + 15, cy - 7, x_close + 30, cy + 7], fill=g, width=2)
    d.line([x_close + 15, cy + 7, x_close + 30, cy - 7], fill=g, width=2)


def render(name, title, text, max_lines=64):
    lines = []
    for raw in text.rstrip("\n").split("\n"):
        if raw.strip() == "" and lines and lines[-1] == "":
            continue
        lines.extend(fold(raw))
    if len(lines) > max_lines:
        lines = lines[: max_lines - 1] + ["[... output truncated to fit terminal frame ...]"]
    cols = max((len(l) for l in lines), default=40)
    cols = max(cols, 76)
    term_w = cols * cw + PAD * 2
    term_h = len(lines) * LH + PAD * 2
    w = term_w + 2
    h = TABROW + term_h + 2

    img = Image.new("RGB", (w, h), TERM_BG)
    d = ImageDraw.Draw(img)

    # ---- Windows Terminal tab strip ----
    d.rectangle([0, 0, w, TABROW], fill=TABROW_BG)
    # window border + rounded top corners
    d.rectangle([0, TABROW, w - 1, h - 1], outline=WIN_BORDER, width=1)
    d.line([1, 0, w - 2, 0], fill=WIN_BORDER)
    d.point([0, 0], fill=TERM_BG)

    # active tab (rounded top, profile background) with Ubuntu logo + title + close glyph
    tw = d.textlength(title, font=f_ui)
    tab_x0, tab_x1 = 8, int(8 + 16 + 10 + tw + 12 + 18)
    rounded_top(d, tab_x0, TAB_Y, tab_x1, TABROW, 6, TAB_ACTIVE_BG)
    lcy = TAB_Y + TAB_H // 2
    d.ellipse([tab_x0 + 10, lcy - 7, tab_x0 + 24, lcy + 7], fill=UBUNTU_ORANGE)
    d.text((tab_x0 + 30, lcy - 8), title, font=f_ui, fill=TAB_TEXT)
    gx = tab_x1 - 14
    d.line([gx - 4, lcy - 4, gx + 4, lcy + 4], fill=(176, 176, 176), width=1)
    d.line([gx - 4, lcy + 4, gx + 4, lcy - 4], fill=(176, 176, 176), width=1)
    # "+" new tab button
    d.text((tab_x1 + 10, lcy - 9), "+", font=f_ui_b, fill=GLYPH)
    # caption buttons
    caption_glyphs(d, w, TABROW // 2)
    d.line([0, TABROW, w, TABROW], fill=(26, 26, 26), width=1)

    # ---- terminal content (Ubuntu WSL profile) ----
    y = TABROW + PAD
    for ln in lines:
        if "divanshi@ubuntu" in ln:
            i = ln.find("$")
            if 0 < i < 60:
                d.text((PAD, y), ln[: i + 1], font=f_bold, fill=GREEN)
                d.text((PAD + (i + 1) * cw, y), ln[i + 1:], font=f_reg, fill=WHITE)
                y += LH
                continue
        if any(k in ln for k in ("FAILED", "BLOCKED", "ERROR", "ROLLBACK_TRIGGERED", "permission denied", "502", "PRIMARY_DOWN")):
            d.text((PAD, y), ln, font=f_bold, fill=RED)
        elif any(k in ln for k in ("PASSED", "RECOVERED", "BACKUP_OK", "RESTORE_OK", "VERIFIED", "VAULT_SYNC_OK", "DRIFT_SELF_HEALED", "PROMOTE")):
            d.text((PAD, y), ln, font=f_bold, fill=GREEN)
        elif ln.startswith(">>>") or ln.startswith("[gitops]") or ln.startswith("[PHASE") or ln.startswith("[POST"):
            d.text((PAD, y), ln, font=f_bold, fill=YELLOW)
        else:
            d.text((PAD, y), ln, font=f_reg, fill=WHITE)
        y += LH

    p_win = os.path.join(OUT_WIN, name)
    p_rep = os.path.join(OUT_REPO, name)
    img.save(p_win)
    shutil.copy2(p_win, p_rep)
    print("rendered", name, img.size)


def read_log(fname):
    return open(os.path.join(LOGS, fname), encoding="utf-8", errors="replace").read()


SPECS = [
    ("cap-01-git-ci.png", "divanshi@ubuntu: ~/ensp461-capstone (Git & CI Test Gates)", "01-git-and-ci-gates.log"),
    ("cap-02-docker-trivy.png", "divanshi@ubuntu: ~/ensp461-capstone (Docker & Trivy Security)", "02-docker-and-trivy.log"),
    ("cap-03-iac.png", "divanshi@ubuntu: ~/ensp461-capstone (Terraform & Ansible IaC)", "03-terraform-ansible.log"),
    ("cap-04-vault.png", "divanshi@ubuntu: ~/ensp461-capstone (HashiCorp Vault Secrets)", "04-vault-secrets.log"),
    ("cap-05-k8s-gitops.png", "divanshi@ubuntu: ~/ensp461-capstone (Kubernetes & GitOps)", "05-k8s-and-gitops.log"),
    ("cap-06-canary.png", "divanshi@ubuntu: ~/ensp461-capstone (Canary Rollout & Rollback)", "06-canary-rollout.log"),
    ("cap-07-obs.png", "divanshi@ubuntu: ~/ensp461-capstone (Prometheus & JSON Logs)", "07-monitoring-logging.log"),
    ("cap-08-dr.png", "divanshi@ubuntu: ~/ensp461-capstone (Disaster Recovery Failover)", "08-disaster-recovery.log"),
]

for out_png, title, log_name in SPECS:
    if os.path.exists(os.path.join(LOGS, log_name)):
        render(out_png, title, read_log(log_name))

print("DIVANSHI CAPSTONE SCREENSHOTS DONE (Windows Terminal mode)")
