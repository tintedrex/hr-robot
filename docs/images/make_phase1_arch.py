"""Phase 1 head-and-neck architecture diagram for the final document set."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out = Path(__file__).resolve().parent


def font(size, bold=False):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    path = Path(r"C:\Windows\Fonts") / name
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def box(draw, xy, fill, edge, title, lines, title_font, body_font, title_fill="#10203A"):
    draw.rounded_rectangle(xy, radius=16, fill=fill, outline=edge, width=3)
    x0, y0, _, _ = xy
    draw.text((x0 + 16, y0 + 12), title, font=title_font, fill=title_fill)
    y = y0 + 46
    for line in lines:
        draw.text((x0 + 16, y), line, font=body_font, fill="#243447" if fill != "#10203A" else "#F3F1EC")
        y += 24


def main():
    img = Image.new("RGB", (1600, 1040), "#F3F1EC")
    d = ImageDraw.Draw(img)
    title = font(30, True)
    small = font(16, True)
    body = font(15)
    d.text((36, 24), "HR Phase 1  —  head and neck on Jetson Orin Nano Super", font=title, fill="#10203A")
    d.text((36, 68), "Final baseline  ·  5 Dec 2026  ·  BOM AFAQ-HUM-BOM-P1-001 Rev 1  ·  Build Plan v5", font=body, fill="#1E7F8C")

    box(d, (36, 110, 520, 330), "#D9F3EA", "#1E7F8C", "Jetson  ·  perception and voice", [
        "person_tracker",
        "Orbbec Gemini 336L on USB-A1",
        "audio_dialog",
        "reSpeaker Flex on USB-A2 and USB-A4",
        "ROS 2 Humble  ·  JetPack 6",
    ], small, body)
    box(d, (550, 110, 1050, 330), "#FFF0D6", "#C47A00", "Jetson  ·  neck and safety", [
        "neck_controller   100 Hz",
        "safety_supervisor",
        "SocketCAN can0   1 Mbps",
        "CANable on USB-A3",
        "Host CAN id 0xFD",
    ], small, body)
    box(d, (1080, 110, 1564, 330), "#E8EEF7", "#495467", "What stays off this computer", [
        "No Teensy in Phase 1",
        "40-pin header unused",
        "No MoveIt, Nav2, or walking",
        "Thor computer is Phase 2",
        "Hub is keyboard and mouse only",
    ], small, body)

    d.polygon([(760, 340), (800, 340), (780, 378)], fill="#1E7F8C")
    d.text((820, 346), "CAN 2.0   1 Mbps   private protocol   120 ohm at both ends", font=small, fill="#1E7F8C")

    box(d, (200, 400, 1400, 590), "#10203A", "#10203A", "RobStride 00 motors", [
        "M2 yaw   CAN id 1    XT30 (2+2)    fuse F4 5 A",
        "M1 pitch CAN id 2    XT30 (2+2)    fuse F3 5 A",
        "Rated 5 N·m, peak 14 N·m, 48 V, 310 g. One spare motor stays off the bus.",
    ], font(20, True), body, "#F3F1EC")

    d.polygon([(760, 600), (800, 600), (780, 638)], fill="#495467")

    box(d, (36, 660, 780, 900), "#FFFFFF", "#495467", "48 V bench chain", [
        "220 V via 6 A two-pole MCB and PE",
        "Mean Well LRS-350-48",
        "F1 10 A, then K1 contactor",
        "E-stop NC opens the 48 V coil",
        "Reset seals K1. Jetson 19 V stays on.",
    ], small, body)
    box(d, (820, 660, 1564, 900), "#FFFFFF", "#1E7F8C", "Demo the software must pass", [
        "See a person with the depth camera",
        "Turn and nod to face them",
        "Hear an utterance",
        "Speak a reply on both speakers",
        "E-stop still cuts 48 V if software hangs",
    ], small, body)

    d.text((36, 940), "Software stop sends a motor-stop frame. It does not replace the contactor. This e-stop is a bench chain, not an ISO 13849 function.", font=body, fill="#495467")
    d.text((36, 978), "Grounds meet only at the CANable GND. Do not add a second tie between Jetson 0 V and the 48 V return.", font=body, fill="#495467")
    img.save(out / "phase1-architecture.png")
    print(out / "phase1-architecture.png")


if __name__ == "__main__":
    main()
