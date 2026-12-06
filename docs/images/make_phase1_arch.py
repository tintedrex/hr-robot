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
    d.text((36, 24), "HR head test  —  Jetson Orin Nano Super", font=title, fill="#10203A")
    d.text((36, 68), "AGX Thor is the whole robot  ·  OpenArm 2.0 arms come later", font=body, fill="#1E7F8C")

    box(d, (36, 110, 520, 330), "#D9F3EA", "#1E7F8C", "Nano  ·  perception", [
        "person_tracker",
        "Gemini 336 on USB 3",
        "Mid-360 on Ethernet",
        "audio_dialog, two ear mics",
        "ROS 2 Humble",
    ], small, body)
    box(d, (550, 110, 1050, 330), "#FFF0D6", "#C47A00", "Nano  ·  neck and safety", [
        "neck_controller   100 Hz",
        "safety_supervisor",
        "SocketCAN can0   1 Mbps",
        "CANable on a root USB port",
        "Yaw id 1, pitch id 2",
    ], small, body)
    box(d, (1080, 110, 1564, 330), "#E8EEF7", "#495467", "What stays off this graph", [
        "No computer on the head plate",
        "40-pin header unused",
        "No MoveIt, Nav2, or walking",
        "No slip ring",
        "Hub is keyboard and mouse only",
    ], small, body)

    d.polygon([(760, 340), (800, 340), (780, 378)], fill="#1E7F8C")
    d.text((820, 346), "CAN 2.0   1 Mbps   codec follows the fitted actuator", font=small, fill="#1E7F8C")

    box(d, (200, 400, 1400, 590), "#10203A", "#10203A", "Neck actuators, one brand for both axes", [
        "Yaw at the torso, CAN id 1. Pitch above it, CAN id 2.",
        "Damiao DM-J4310-2EC: 3.5 N·m, 24 V. Or RobStride 01: 6 N·m, 24-50 V.",
        "Stops: yaw ±110 degrees, pitch -25 to +36 degrees.",
    ], font(20, True), body, "#F3F1EC")

    d.polygon([(760, 600), (800, 600), (780, 638)], fill="#495467")

    box(d, (36, 660, 780, 900), "#FFFFFF", "#495467", "Power stays split", [
        "Motor bus: 24 V Damiao, or 24-50 V RobStride 01",
        "Contactor K1 drops only that bus",
        "Lidar supply is 9-27 V, not the motor bus",
        "Thor adapter stays on during e-stop",
        "Cable loop, not a slip ring",
    ], small, body)
    box(d, (820, 660, 1564, 900), "#FFFFFF", "#1E7F8C", "What the head must do", [
        "15 degree nose-down plate",
        "Face a person inside the neck stops",
        "Hear left and right, not front and back",
        "Lidar cloud already in the torso frame",
        "E-stop still cuts motor power",
    ], small, body)

    d.text((36, 940), "Software stop sends a motor-stop frame. It does not replace the contactor. This e-stop is a bench chain, not an ISO 13849 function.", font=body, fill="#495467")
    d.text((36, 978), "Hold torque is about 0.26 N·m at 40 mm. The software cap is 1.0 N·m, under both rated torques.", font=body, fill="#495467")
    img.save(out / "phase1-architecture.png")
    print(out / "phase1-architecture.png")


if __name__ == "__main__":
    main()
