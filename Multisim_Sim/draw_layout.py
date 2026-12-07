#!/usr/bin/env python3
"""Render a clean Multisim 14.3 schematic layout guide PNG using pycairo."""

import math
import cairo

W, H = 2200, 1360
OUT1 = "/home/fuchs/Documents/Amplifier_Project/Multisim_Sim/SO_DO_BO_TRI_MULTISIM.png"
OUT2 = "/home/fuchs/.gemini/antigravity/brain/f730868b-6c3f-4171-a628-db3d81bb4d79/SO_DO_BO_TRI_MULTISIM.png"


def set_rgb(ctx, hex_str, alpha=1.0):
    hex_str = hex_str.lstrip("#")
    r = int(hex_str[0:2], 16) / 255.0
    g = int(hex_str[2:4], 16) / 255.0
    b = int(hex_str[4:6], 16) / 255.0
    ctx.set_source_rgba(r, g, b, alpha)


def draw_text(ctx, x, y, text, size=15, bold=False, color="#1a1a1a", align="left", valign="middle"):
    ctx.save()
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    set_rgb(ctx, color)
    ext = ctx.text_extents(text)
    dx = 0
    if align == "center":
        dx = -ext.width / 2 - ext.x_bearing
    elif align == "right":
        dx = -ext.width - ext.x_bearing
    dy = 0
    if valign == "middle":
        dy = -ext.height / 2 - ext.y_bearing
    elif valign == "top":
        dy = -ext.y_bearing
    ctx.move_to(x + dx, y + dy)
    ctx.show_text(text)
    ctx.restore()


def draw_box(ctx, x, y, w, h, fill_hex, stroke_hex, title, subtitle=""):
    ctx.save()
    set_rgb(ctx, fill_hex, 0.45)
    ctx.rectangle(x, y, w, h)
    ctx.fill()
    set_rgb(ctx, stroke_hex, 0.85)
    ctx.set_line_width(2.0)
    ctx.set_dash([8.0, 5.0])
    ctx.rectangle(x, y, w, h)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, x + w / 2, y + 18, title, size=15, bold=True, color=stroke_hex, align="center")
    if subtitle:
        draw_text(ctx, x + w / 2, y + 37, subtitle, size=12, bold=False, color="#444444", align="center")


def wire(ctx, pts, color="#b91c1c", width=2.5):
    ctx.save()
    set_rgb(ctx, color)
    ctx.set_line_width(width)
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    ctx.move_to(pts[0][0], pts[0][1])
    for x, y in pts[1:]:
        ctx.line_to(x, y)
    ctx.stroke()
    ctx.restore()


def junction(ctx, x, y, color="#b91c1c"):
    ctx.save()
    set_rgb(ctx, color)
    ctx.arc(x, y, 4.5, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def net_badge(ctx, x, y, label, bg="#eef2ff", fg="#1e3a8a", border="#6366f1"):
    ctx.save()
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(12)
    ext = ctx.text_extents(label)
    pw, ph = ext.width + 12, 20
    set_rgb(ctx, bg)
    ctx.rectangle(x - pw / 2, y - ph / 2, pw, ph)
    ctx.fill()
    set_rgb(ctx, border)
    ctx.set_line_width(1.2)
    ctx.rectangle(x - pw / 2, y - ph / 2, pw, ph)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, x, y, label, size=12, bold=True, color=fg, align="center")


def draw_gnd(ctx, x, y):
    ctx.save()
    set_rgb(ctx, "#111827")
    ctx.set_line_width(2.5)
    ctx.move_to(x, y)
    ctx.line_to(x, y + 14)
    ctx.move_to(x - 14, y + 14)
    ctx.line_to(x + 14, y + 14)
    ctx.move_to(x - 9, y + 20)
    ctx.line_to(x + 9, y + 20)
    ctx.move_to(x - 4, y + 26)
    ctx.line_to(x + 4, y + 26)
    ctx.stroke()
    ctx.restore()


def draw_vcc_sym(ctx, x, y, label="VCC +12V"):
    ctx.save()
    set_rgb(ctx, "#dc2626")
    ctx.set_line_width(2.5)
    ctx.move_to(x, y)
    ctx.line_to(x, y - 16)
    ctx.move_to(x - 12, y - 16)
    ctx.line_to(x + 12, y - 16)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, x, y - 28, label, size=13, bold=True, color="#dc2626", align="center")


def draw_res_v(ctx, x, cy, ref, val, lbl_side="right"):
    """Vertical resistor centered at (x, cy), terminals at cy-30 and cy+30."""
    ctx.save()
    set_rgb(ctx, "#1d4ed8")
    ctx.set_line_width(2.2)
    ctx.move_to(x, cy - 30)
    ctx.line_to(x, cy - 20)
    pts = [
        (x - 8, cy - 16), (x + 8, cy - 10), (x - 8, cy - 4),
        (x + 8, cy + 2), (x - 8, cy + 8), (x + 8, cy + 14),
        (x, cy + 18)
    ]
    for px, py in pts:
        ctx.line_to(px, py)
    ctx.line_to(x, cy + 30)
    ctx.stroke()
    ctx.restore()
    if lbl_side == "right":
        draw_text(ctx, x + 13, cy - 8, ref, size=13, bold=True, color="#1e3a8a")
        draw_text(ctx, x + 13, cy + 9, val, size=12, color="#374151")
    else:
        draw_text(ctx, x - 13, cy - 8, ref, size=13, bold=True, color="#1e3a8a", align="right")
        draw_text(ctx, x - 13, cy + 9, val, size=12, color="#374151", align="right")


def draw_pot_v(ctx, x, cy, ref, val, wiper_note, lbl_side="left"):
    """Vertical potentiometer centered at (x, cy), top cy-30, bot cy+30, wiper left/right."""
    draw_res_v(ctx, x, cy, ref, val, lbl_side="right" if lbl_side == "left" else "left")
    ctx.save()
    set_rgb(ctx, "#1d4ed8")
    ctx.set_line_width(2.2)
    if lbl_side == "left":
        ctx.move_to(x - 24, cy)
        ctx.line_to(x - 9, cy)
        ctx.move_to(x - 15, cy - 5)
        ctx.line_to(x - 9, cy)
        ctx.line_to(x - 15, cy + 5)
    else:
        ctx.move_to(x + 24, cy)
        ctx.line_to(x + 9, cy)
        ctx.move_to(x + 15, cy - 5)
        ctx.line_to(x + 9, cy)
        ctx.line_to(x + 15, cy + 5)
    ctx.stroke()
    ctx.restore()
    if wiper_note:
        if lbl_side == "right":
            draw_text(ctx, x + 28, cy + 25, wiper_note, size=11, bold=True, color="#b45309")
        else:
            draw_text(ctx, x - 28, cy + 25, wiper_note, size=11, bold=True, color="#b45309", align="right")


def draw_cap_v(ctx, x, cy, ref, val, polarized=True, plus_top=True, lbl_side="right"):
    ctx.save()
    set_rgb(ctx, "#1d4ed8")
    ctx.set_line_width(2.4)
    ctx.move_to(x, cy - 26)
    ctx.line_to(x, cy - 5)
    ctx.move_to(x - 14, cy - 5)
    ctx.line_to(x + 14, cy - 5)
    if polarized:
        if plus_top:
            ctx.move_to(x - 14, cy + 6)
            ctx.curve_to(x - 5, cy + 1, x + 5, cy + 1, x + 14, cy + 6)
        else:
            ctx.move_to(x - 14, cy + 5)
            ctx.line_to(x + 14, cy + 5)
    else:
        ctx.move_to(x - 14, cy + 5)
        ctx.line_to(x + 14, cy + 5)
    ctx.move_to(x, cy + 5)
    ctx.line_to(x, cy + 26)
    ctx.stroke()
    ctx.restore()
    if polarized:
        py = cy - 14 if plus_top else cy + 14
        draw_text(ctx, x - 14, py, "+", size=14, bold=True, color="#dc2626", align="center")
    if lbl_side == "right":
        draw_text(ctx, x + 18, cy - 8, ref, size=13, bold=True, color="#1e3a8a")
        draw_text(ctx, x + 18, cy + 9, val, size=12, color="#374151")
    else:
        draw_text(ctx, x - 18, cy - 8, ref, size=13, bold=True, color="#1e3a8a", align="right")
        draw_text(ctx, x - 18, cy + 9, val, size=12, color="#374151", align="right")


def draw_cap_h(ctx, cx, y, ref, val, polarized=True, plus_left=True):
    ctx.save()
    set_rgb(ctx, "#1d4ed8")
    ctx.set_line_width(2.4)
    ctx.move_to(cx - 28, y)
    ctx.line_to(cx - 5, y)
    ctx.move_to(cx + 5, y)
    ctx.line_to(cx + 28, y)
    if polarized and plus_left:
        ctx.move_to(cx - 5, y - 14)
        ctx.line_to(cx - 5, y + 14)
        ctx.move_to(cx + 6, y - 14)
        ctx.curve_to(cx + 1, y - 5, cx + 1, y + 5, cx + 6, y + 14)
    elif polarized and not plus_left:
        ctx.move_to(cx - 6, y - 14)
        ctx.curve_to(cx - 1, y - 5, cx - 1, y + 5, cx - 6, y + 14)
        ctx.move_to(cx + 5, y - 14)
        ctx.line_to(cx + 5, y + 14)
    else:
        ctx.move_to(cx - 5, y - 14)
        ctx.line_to(cx - 5, y + 14)
        ctx.move_to(cx + 5, y - 14)
        ctx.line_to(cx + 5, y + 14)
    ctx.stroke()
    ctx.restore()
    if polarized:
        px = cx - 15 if plus_left else cx + 15
        draw_text(ctx, px, y - 15, "+", size=14, bold=True, color="#dc2626", align="center")
    draw_text(ctx, cx, y - 28, ref, size=13, bold=True, color="#1e3a8a", align="center")
    draw_text(ctx, cx, y + 24, val, size=12, color="#374151", align="center")


def draw_diode_down(ctx, x, cy, ref, val):
    ctx.save()
    set_rgb(ctx, "#1d4ed8")
    ctx.set_line_width(2.2)
    ctx.move_to(x, cy - 24)
    ctx.line_to(x, cy - 10)
    ctx.move_to(x - 11, cy - 10)
    ctx.line_to(x + 11, cy - 10)
    ctx.line_to(x, cy + 10)
    ctx.close_path()
    ctx.stroke()
    ctx.move_to(x - 11, cy + 10)
    ctx.line_to(x + 11, cy + 10)
    ctx.move_to(x, cy + 10)
    ctx.line_to(x, cy + 24)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, x - 16, cy - 7, ref, size=13, bold=True, color="#1e3a8a", align="right")
    draw_text(ctx, x - 16, cy + 9, val, size=11, color="#374151", align="right")


def draw_bjt(ctx, cx, cy, kind, ref, val, lbl_side="right"):
    """BJT base left (cx-30, cy), collector top (cx+12, cy-32), emitter bot (cx+12, cy+32)."""
    ctx.save()
    set_rgb(ctx, "#111827")
    ctx.set_line_width(2.0)
    ctx.arc(cx + 2, cy, 24, 0, 2 * math.pi)
    ctx.stroke()

    set_rgb(ctx, "#1d4ed8")
    ctx.set_line_width(2.4)
    # Base line & bar
    ctx.move_to(cx - 30, cy)
    ctx.line_to(cx - 7, cy)
    ctx.move_to(cx - 7, cy - 14)
    ctx.line_to(cx - 7, cy + 14)
    # Top pin
    ctx.move_to(cx - 7, cy - 7)
    ctx.line_to(cx + 12, cy - 22)
    ctx.line_to(cx + 12, cy - 34)
    # Bot pin
    ctx.move_to(cx - 7, cy + 7)
    ctx.line_to(cx + 12, cy + 22)
    ctx.line_to(cx + 12, cy + 34)
    ctx.stroke()

    # Arrow
    set_rgb(ctx, "#1d4ed8")
    if kind == "NPN":
        # Emitter is bottom, arrow points OUT (down-right)
        ctx.move_to(cx + 10, cy + 20)
        ctx.line_to(cx + 1, cy + 19)
        ctx.line_to(cx + 6, cy + 12)
        ctx.close_path()
        ctx.fill()
    else:
        # PNP: Emitter is TOP, arrow points IN (down-left toward base)
        ctx.move_to(cx - 5, cy - 9)
        ctx.line_to(cx + 4, cy - 11)
        ctx.line_to(cx + 1, cy - 18)
        ctx.close_path()
        ctx.fill()
    ctx.restore()

    if kind == "NPN":
        draw_text(ctx, cx + 19, cy - 26, "C", size=11, bold=True, color="#6b7280")
        draw_text(ctx, cx + 19, cy + 26, "E", size=11, bold=True, color="#6b7280")
    else:
        draw_text(ctx, cx + 19, cy - 26, "E", size=11, bold=True, color="#6b7280")
        draw_text(ctx, cx + 19, cy + 26, "C", size=11, bold=True, color="#6b7280")
    draw_text(ctx, cx - 22, cy - 17, "B", size=11, bold=True, color="#6b7280", align="center")

    if lbl_side == "right":
        draw_text(ctx, cx + 32, cy - 8, ref, size=14, bold=True, color="#1e3a8a")
        draw_text(ctx, cx + 32, cy + 10, val, size=12, color="#374151")
    else:
        draw_text(ctx, cx - 35, cy + 22, f"{ref} ({val})", size=12, bold=True, color="#1e3a8a", align="right")


def draw_battery(ctx, x, cy, ref, val):
    ctx.save()
    set_rgb(ctx, "#1d4ed8")
    ctx.set_line_width(2.4)
    ctx.move_to(x, cy - 28)
    ctx.line_to(x, cy - 7)
    ctx.move_to(x - 18, cy - 7)
    ctx.line_to(x + 18, cy - 7)
    ctx.set_line_width(4.0)
    ctx.move_to(x - 9, cy + 3)
    ctx.line_to(x + 9, cy + 3)
    ctx.set_line_width(2.4)
    ctx.move_to(x, cy + 3)
    ctx.line_to(x, cy + 28)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, x - 16, cy - 16, "+", size=14, bold=True, color="#dc2626", align="center")
    draw_text(ctx, x + 22, cy - 8, ref, size=14, bold=True, color="#1e3a8a")
    draw_text(ctx, x + 22, cy + 10, val, size=13, bold=True, color="#b91c1c")


def draw_instrument_card(ctx, x, y, w, h, title, color, lines):
    ctx.save()
    set_rgb(ctx, "#ffffff")
    ctx.rectangle(x, y, w, h)
    ctx.fill()
    set_rgb(ctx, color)
    ctx.set_line_width(2.0)
    ctx.rectangle(x, y, w, h)
    ctx.stroke()
    set_rgb(ctx, color)
    ctx.rectangle(x, y, w, 28)
    ctx.fill()
    ctx.restore()
    draw_text(ctx, x + 10, y + 14, title, size=13, bold=True, color="#ffffff")
    yy = y + 46
    for ln in lines:
        draw_text(ctx, x + 10, yy, ln, size=12, color="#1f2937")
        yy += 20


def main():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)

    # White background
    set_rgb(ctx, "#ffffff")
    ctx.paint()

    # Subtle Multisim-like grid + border letters/numbers
    ctx.save()
    set_rgb(ctx, "#e5e7eb")
    ctx.set_line_width(1.0)
    for gx in range(40, W - 40, 40):
        ctx.move_to(gx, 70)
        ctx.line_to(gx, H - 110)
    for gy in range(70, H - 110, 40):
        ctx.move_to(40, gy)
        ctx.line_to(W - 40, gy)
    ctx.stroke()
    ctx.restore()

    # Outer border
    ctx.save()
    set_rgb(ctx, "#9ca3af")
    ctx.set_line_width(2.0)
    ctx.rectangle(40, 70, W - 80, H - 180)
    ctx.stroke()
    ctx.restore()

    # Title banner
    draw_text(
        ctx, W / 2, 26,
        "BẢN ĐỒ SẮP XẾP SƠ ĐỒ MULTISIM 14.3 CHUẨN 5 KHỐI — CLASS-AB OTL 12V / 8Ω",
        size=22, bold=True, color="#111827", align="center"
    )
    draw_text(
        ctx, W / 2, 52,
        "Xếp từ TRÁI sang PHẢI theo dòng tín hiệu | Đường nguồn +12V (VCC) ở trên, GND (0V) ở dưới | Máy đo đặt gọn phía trên dùng tên Net",
        size=14, color="#4b5563", align="center"
    )

    # 5 Zone boxes (main circuit area y=390..1180)
    draw_box(ctx, 60, 400, 310, 760, "#dcfce7", "#15803d", "KHỐI 1: NGUỒN 12V", "(Không gắn VIQ/VITOT 0V ở đây)")
    draw_box(ctx, 390, 400, 340, 760, "#dbeafe", "#1d4ed8", "KHỐI 2: NGÕ VÀO & VOLUME", "(Dùng XFG1 + POTENTIOMETER 10k)")
    draw_box(ctx, 750, 400, 460, 760, "#fef9c3", "#b45309", "KHỐI 3: TẦNG 1 (CE - 2N2222)", "(Tiền khuếch đại điện áp)")
    draw_box(ctx, 1230, 400, 560, 760, "#fee2e2", "#b91c1c", "KHỐI 4: PHÂN CỰC & CÔNG SUẤT", "(Xếp 2 cột dọc song song: Diode | TIP41C-42C)")
    draw_box(ctx, 1810, 400, 330, 760, "#f3e8ff", "#7e22ce", "KHỐI 5: XUẤT ÂM & TẢI LOA", "(Tụ 1000µF chặn DC + Trở 8Ω)")

    # Top Instruments Zone (y=90..380)
    draw_box(ctx, 60, 90, 2080, 290, "#f8fafc", "#334155", "KHU VỰC MÁY ĐO CẮM SẴN (Đặt thẳng hàng ở mép trên — dùng Wire ngắn hoặc On-page Connector / Tên Net để không cắt chéo mạch chính)", "")

    # Draw Instruments cards in Top Zone
    draw_instrument_card(ctx, 85, 130, 310, 225, "XFG1 - Function Generator", "#0f766e", [
        "• Cực (+) -> đầu trên VR_vol",
        "• Cực (COM) -> GND",
        "• Dạng sóng: Sine | Freq: 1 kHz",
        "• Amplitude: 100 mVp | Offset: 0 V",
        "*(Thay cho nguồn VGEN trong file .cir)*",
    ])
    draw_instrument_card(ctx, 415, 130, 360, 225, "XSC1 - 4-Ch Oscilloscope", "#1d4ed8", [
        "• Kênh A (AC, 100mV/div) -> net IN",
        "• Kênh B (AC, 500mV/div) -> net COL1",
        "• Kênh C (DC, 2V/div) -> net MID (~6V)",
        "• Kênh D (AC, 200mV/div) -> net SPK",
        "• Timebase: 500 µs/div | Chân G -> GND",
    ])
    draw_instrument_card(ctx, 795, 130, 430, 225, "XMM1..XMM4 - Đồng hồ vạn năng (DC)", "#b45309", [
        "• XMM1 (DC V): + vào MID, - vào GND  (~5.99 V)",
        "• XMM2 (DC V): + vào COL1, - vào GND (~7.29 V)",
        "• XMM3 (DC A): Mắc NỐI TIẾP giữa VCC và chân C Q2",
        "   -> Đọc Iq (chỉnh VR1 từ 0% để đạt 20-30 mA)",
        "• XMM4 (DC A): Nối tiếp sau V1+ -> Itot (~31.4 mA)",
    ])
    draw_instrument_card(ctx, 1245, 130, 430, 225, "XWM1 (Wattmeter) & XDA1 (THD)", "#7e22ce", [
        "• XWM1 (đo công suất Pout trên loa RL 8Ω):",
        "   I+/I- nối tiếp giữa Cout(-) và đầu trên RL",
        "   V+ vào net SPK, V- vào GND",
        "• XDA1 (Distortion Analyzer - đo THD%):",
        "   + vào net SPK, - vào GND | Fund = 1 kHz",
    ])
    draw_instrument_card(ctx, 1695, 130, 420, 225, "XBP1 (Bode) & Voltage Probes", "#be123c", [
        "• XBP1 (Bode Plotter - đo Av & băng thông):",
        "   IN(+) -> net IN  | OUT(+) -> net SPK",
        "   IN(-), OUT(-) -> GND | 10Hz-100kHz, Log",
        "• Voltage Probes (Place > Probe > Voltage):",
        "   Đặt tại BASE1, E1, COL1, BN, BP xem trực tiếp",
    ])

    # Common rails inside circuit area:
    # Top VCC rail y = 490 (from x=115 to x=1612)
    # Bottom GND rail y = 1090 (from x=115 to x=2060)
    Y_VCC = 490
    Y_GND = 1090

    # --- KHỐI 1: NGUỒN ---
    # V1 at x=115, cy=790; XMM4 in series above V1 at y=600
    wire(ctx, [(115, Y_VCC), (115, 560)])
    wire(ctx, [(115, 640), (115, 762)])
    draw_battery(ctx, 115, 790, "V1", "12V DC")
    wire(ctx, [(115, 818), (115, Y_GND)])
    # XMM4 inline box
    ctx.save()
    set_rgb(ctx, "#fef3c7")
    ctx.rectangle(80, 560, 70, 80)
    ctx.fill()
    set_rgb(ctx, "#b45309")
    ctx.set_line_width(2.0)
    ctx.rectangle(80, 560, 70, 80)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, 115, 585, "XMM4", size=12, bold=True, color="#b45309", align="center")
    draw_text(ctx, 115, 603, "(DC A)", size=11, color="#374151", align="center")
    draw_text(ctx, 115, 622, "Itot", size=11, bold=True, color="#1f2937", align="center")

    # C_pwr at x=205
    wire(ctx, [(205, Y_VCC), (205, 764)])
    draw_cap_v(ctx, 205, 790, "C_pwr", "2200µF/35V", polarized=True, plus_top=True, lbl_side="right")
    wire(ctx, [(205, 816), (205, Y_GND)])
    # C_dec at x=335
    wire(ctx, [(335, Y_VCC), (335, 764)])
    draw_cap_v(ctx, 335, 790, "C_dec", "100nF", polarized=False, lbl_side="left")
    wire(ctx, [(335, 816), (335, Y_GND)])

    # VCC rail across blocks 1,3,4
    wire(ctx, [(115, Y_VCC), (1612, Y_VCC)], color="#dc2626", width=3.2)
    draw_vcc_sym(ctx, 115, Y_VCC, "VCC (+12V)")
    junction(ctx, 205, Y_VCC, "#dc2626")
    junction(ctx, 335, Y_VCC, "#dc2626")

    # GND rail across all blocks
    wire(ctx, [(115, Y_GND), (2060, Y_GND)], color="#111827", width=3.2)
    draw_gnd(ctx, 115, Y_GND)
    draw_gnd(ctx, 1100, Y_GND)
    draw_gnd(ctx, 2060, Y_GND)
    junction(ctx, 205, Y_GND, "#111827")
    junction(ctx, 335, Y_GND, "#111827")

    # --- KHỐI 2: NGÕ VÀO & VOLUME ---
    # XFG1 port at x=435, y=730
    ctx.save()
    set_rgb(ctx, "#ccfbf1")
    ctx.rectangle(405, 700, 95, 65)
    ctx.fill()
    set_rgb(ctx, "#0f766e")
    ctx.set_line_width(2.0)
    ctx.rectangle(405, 700, 95, 65)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, 452, 722, "XFG1 (+)", size=13, bold=True, color="#0f766e", align="center")
    draw_text(ctx, 452, 742, "1kHz 100mVp", size=11, color="#1f2937", align="center")

    # VR_vol at x=545, cy=790
    wire(ctx, [(500, 732), (545, 732), (545, 760)])
    draw_pot_v(ctx, 545, 790, "VR_vol", "10k POT", "", lbl_side="right")
    draw_text(ctx, 488, 822, "Key B | 100%", size=11, bold=True, color="#b45309", align="center")
    wire(ctx, [(545, 820), (545, Y_GND)])
    junction(ctx, 545, Y_GND, "#111827")

    # Wiper goes right from (569, 790) to Cin at cx=675
    wire(ctx, [(569, 790), (647, 790)])
    net_badge(ctx, 610, 762, "IN", bg="#dbeafe", fg="#1e40af", border="#3b82f6")
    draw_cap_h(ctx, 675, 790, "Cin", "10µF/25V", polarized=True, plus_left=False)
    wire(ctx, [(703, 790), (830, 790)])

    # --- KHỐI 3: TẦNG 1 (CE - 2N2222) ---
    # R1 & R2 divider at x=830
    wire(ctx, [(830, Y_VCC), (830, 610)])
    draw_res_v(ctx, 830, 640, "R1", "100kΩ", lbl_side="left")
    wire(ctx, [(830, 670), (830, 870)])
    draw_res_v(ctx, 830, 900, "R2", "15kΩ", lbl_side="left")
    wire(ctx, [(830, 930), (830, Y_GND)])
    junction(ctx, 830, Y_VCC, "#dc2626")
    junction(ctx, 830, 790, "#b91c1c")
    junction(ctx, 830, Y_GND, "#111827")

    # Q1 at cx=970, cy=790 (base at x=940, collector/emitter at x=982)
    wire(ctx, [(830, 790), (940, 790)])
    net_badge(ctx, 888, 768, "BASE1", bg="#fef3c7", fg="#92400e", border="#f59e0b")
    draw_bjt(ctx, 970, 790, "NPN", "Q1", "2N2222A", lbl_side="right")

    # Rc above Q1 at x=982
    wire(ctx, [(982, Y_VCC), (982, 570)])
    draw_res_v(ctx, 982, 600, "Rc", "5.6kΩ", lbl_side="left")
    wire(ctx, [(982, 630), (982, 756)])
    junction(ctx, 982, Y_VCC, "#dc2626")
    junction(ctx, 982, 710, "#b91c1c")
    net_badge(ctx, 1022, 686, "COL1", bg="#fef3c7", fg="#92400e", border="#f59e0b")

    # Re1 & Re2 below Q1 at x=982
    wire(ctx, [(982, 824), (982, 855)])
    net_badge(ctx, 948, 840, "E1", bg="#fef3c7", fg="#92400e", border="#f59e0b")
    draw_res_v(ctx, 982, 885, "Re1", "330Ω", lbl_side="left")
    wire(ctx, [(982, 915), (982, 955)])
    junction(ctx, 982, 935, "#b91c1c")
    net_badge(ctx, 944, 935, "E1B", bg="#fef3c7", fg="#92400e", border="#f59e0b")
    draw_res_v(ctx, 982, 985, "Re2", "680Ω", lbl_side="left")
    wire(ctx, [(982, 1015), (982, Y_GND)])
    junction(ctx, 982, Y_GND, "#111827")

    # Ce bypass at x=1110 (connected to E1B by default; dashed option to E1)
    wire(ctx, [(982, 935), (1110, 935), (1110, 959)])
    draw_cap_v(ctx, 1110, 985, "Ce", "47µF/25V", polarized=True, plus_top=True, lbl_side="right")
    wire(ctx, [(1110, 1011), (1110, Y_GND)])
    junction(ctx, 1110, Y_GND, "#111827")
    # Dashed option line for Config B
    ctx.save()
    set_rgb(ctx, "#0284c7")
    ctx.set_line_width(1.6)
    ctx.set_dash([5.0, 4.0])
    ctx.move_to(982, 840)
    ctx.line_to(1110, 840)
    ctx.line_to(1110, 935)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, 1070, 826, "Cấu hình B (chuyển lên E1)", size=11, bold=True, color="#0284c7", align="center")

    # C_c coupling from COL1 (982, 710) -> NX (1340, 718) via horizontal cap at (1140, 710)
    wire(ctx, [(982, 710), (1112, 710)])
    draw_cap_h(ctx, 1140, 710, "C_c", "10µF/25V", polarized=True, plus_left=True)
    wire(ctx, [(1168, 710), (1260, 710), (1260, 718), (1340, 718)])

    # --- KHỐI 4: PHÂN CỰC & CÔNG SUẤT CLASS-AB ---
    # Column 4A: Bias chain at x=1340 (strictly vertical!)
    # Rb1 (550), D1 (650), VR1 (790), D2 (910), Rb2 (1020)
    wire(ctx, [(1340, Y_VCC), (1340, 520)])
    draw_res_v(ctx, 1340, 550, "R_b1", "1kΩ", lbl_side="left")
    wire(ctx, [(1340, 580), (1340, 626)])
    junction(ctx, 1340, Y_VCC, "#dc2626")
    junction(ctx, 1340, 602, "#b91c1c")
    net_badge(ctx, 1300, 602, "BN", bg="#fee2e2", fg="#991b1b", border="#ef4444")

    draw_diode_down(ctx, 1340, 650, "D1", "1N4148")
    wire(ctx, [(1340, 674), (1340, 760)])
    junction(ctx, 1340, 718, "#b91c1c")
    net_badge(ctx, 1372, 718, "NX", bg="#fee2e2", fg="#991b1b", border="#ef4444")
    draw_pot_v(ctx, 1340, 790, "VR1", "1kΩ POT", "", lbl_side="left")
    draw_text(ctx, 1353, 816, "Key A | BẮT ĐẦU 0%", size=11, bold=True, color="#b45309")
    # Tie wiper (1316, 790) to bottom (1340, 835) as rheostat
    wire(ctx, [(1316, 790), (1302, 790), (1302, 835), (1340, 835)])
    junction(ctx, 1340, 835, "#b91c1c")
    net_badge(ctx, 1372, 845, "NY", bg="#fee2e2", fg="#991b1b", border="#ef4444")

    wire(ctx, [(1340, 820), (1340, 886)])
    draw_diode_down(ctx, 1340, 910, "D2", "1N4148")
    wire(ctx, [(1340, 934), (1340, 990)])
    junction(ctx, 1340, 962, "#b91c1c")
    net_badge(ctx, 1300, 962, "BP", bg="#fee2e2", fg="#991b1b", border="#ef4444")

    draw_res_v(ctx, 1340, 1020, "R_b2", "1kΩ", lbl_side="left")
    wire(ctx, [(1340, 1050), (1340, Y_GND)])
    junction(ctx, 1340, Y_GND, "#111827")

    # Column 4B: Q2 & Q3 Push-Pull at cx=1600 (C/E pin line at x=1612, Base at x=1570)
    # Q2 centered at (1600, 602) -> Base is at y=602! Directly aligned with BN!
    wire(ctx, [(1340, 602), (1570, 602)])
    draw_bjt(ctx, 1600, 602, "NPN", "Q2", "TIP41C", lbl_side="right")

    # XMM3 inline between VCC (1612, 490) and Q2 collector (1612, 568)
    wire(ctx, [(1612, Y_VCC), (1612, 505)])
    ctx.save()
    set_rgb(ctx, "#fef3c7")
    ctx.rectangle(1577, 505, 70, 48)
    ctx.fill()
    set_rgb(ctx, "#b45309")
    ctx.set_line_width(2.0)
    ctx.rectangle(1577, 505, 70, 48)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, 1612, 521, "XMM3", size=12, bold=True, color="#b45309", align="center")
    draw_text(ctx, 1612, 539, "Iq (A)", size=11, color="#1f2937", align="center")
    wire(ctx, [(1612, 553), (1612, 568)])

    # Re3 at x=1612, cy=705 (from Q2 E at 636 to MID at 790)
    wire(ctx, [(1612, 636), (1612, 675)])
    draw_res_v(ctx, 1612, 705, "Re3", "0.47Ω (5W)", lbl_side="right")
    wire(ctx, [(1612, 735), (1612, 845)])
    junction(ctx, 1612, 790, "#b91c1c")
    net_badge(ctx, 1662, 768, "MID (~6V)", bg="#f3e8ff", fg="#6b21a8", border="#9333ea")

    # Re4 at x=1612, cy=875
    draw_res_v(ctx, 1612, 875, "Re4", "0.47Ω (5W)", lbl_side="right")
    wire(ctx, [(1612, 905), (1612, 928)])

    # Q3 centered at (1600, 962) -> Base is at y=962! Directly aligned with BP!
    wire(ctx, [(1340, 962), (1570, 962)])
    draw_bjt(ctx, 1600, 962, "PNP", "Q3", "TIP42C (E trên, C dưới)", lbl_side="right")
    wire(ctx, [(1612, 996), (1612, Y_GND)])
    junction(ctx, 1612, Y_GND, "#111827")

    # --- KHỐI 5: XUẤT ÂM OTL & TẢI LOA ---
    wire(ctx, [(1612, 790), (1862, 790)])
    draw_cap_h(ctx, 1890, 790, "Cout", "1000µF/35V", polarized=True, plus_left=True)
    wire(ctx, [(1918, 790), (2060, 790), (2060, 860)])
    net_badge(ctx, 1985, 768, "SPK", bg="#f3e8ff", fg="#6b21a8", border="#9333ea")

    draw_res_v(ctx, 2060, 890, "RL", "8Ω (Loa)", lbl_side="left")
    wire(ctx, [(2060, 920), (2060, Y_GND)])
    junction(ctx, 2060, Y_GND, "#111827")

    # Footer tips bar (y=1195..1340)
    ctx.save()
    set_rgb(ctx, "#fffbeb")
    ctx.rectangle(40, 1195, W - 80, 140)
    ctx.fill()
    set_rgb(ctx, "#d97706")
    ctx.set_line_width(2.0)
    ctx.rectangle(40, 1195, W - 80, 140)
    ctx.stroke()
    ctx.restore()

    draw_text(ctx, 65, 1220, "MẸO THAO TÁC NHANH TRÊN MULTISIM 14.3:", size=15, bold=True, color="#b45309")
    draw_text(ctx, 65, 1248, "1. Phím tắt xoay & lật linh kiện: Chọn linh kiện -> Ctrl + R (xoay 90°), Alt + X (lật ngang), Alt + Y (lật dọc). Dùng Ctrl+R để quay thẳng Q2, Q3 và nằm ngang Cin, C_c, Cout.", size=13, color="#1f2937")
    draw_text(ctx, 65, 1274, "2. Nếu đang sửa trên tab amp_classAB.cir: XÓA bỏ 2 nguồn 0V giả (VITOT, VIQ) và VGEN/RVR_VOL/RVR1 cố định; thay bằng XFG1, POTENTIOMETER và CAP_ELECTROLIT để mạch chạy chuẩn.", size=13, color="#1f2937")
    draw_text(ctx, 65, 1300, "3. Bí quyết chống rối dây: Dùng biểu tượng VCC và GROUND cục bộ cho từng cột, hoặc nhấp đúp vào dây -> đặt Net name (IN, COL1, MID, SPK) + dùng On-page Connector để nối lên khu máy đo.", size=13, color="#1f2937")
    draw_text(ctx, 65, 1324, "4. Lưu ý an toàn: Luôn để VR1 (1kΩ POT) ở 0% trước khi bấm Run, theo dõi XMM3 (Iq) rồi mới tăng từng nấc 0.5% lên 20–30 mA.", size=13, bold=True, color="#b91c1c")

    surf.write_to_png(OUT1)
    surf.write_to_png(OUT2)
    print("Wrote:", OUT1)
    print("Wrote:", OUT2)


if __name__ == "__main__":
    main()
