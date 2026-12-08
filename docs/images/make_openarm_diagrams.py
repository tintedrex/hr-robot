"""Diagrams for the OpenArm 2.0 section of HR-COMPONENT-SOURCES."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out = Path(__file__).resolve().parent


def font(size, bold=False):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    path = Path(r"C:\Windows\Fonts") / name
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def joints():
    img = Image.new("RGB", (1400, 720), "#F3F1EC")
    d = ImageDraw.Draw(img)
    title = font(28, True)
    small = font(15, True)
    body = font(14)
    d.text((36, 24), "OpenArm 2.0  —  one arm, shoulder to hand", font=title, fill="#10203A")
    d.text((36, 64), "Eight Damiao motors. Two arms means sixteen. Neck motors are not in this drawing.", font=body, fill="#1E7F8C")

    items = [
        ("J1  J2", "DM-J8009P-2EC", "20 / 40 N·m", "24–48 V"),
        ("J3", "DM-J4340P-2EC", "9 / 27 N·m", "24 V"),
        ("J4", "DM-J4340-2EC", "9 / 27 N·m", "24 V"),
        ("J5  J6  J7", "DM-J4310-2EC", "3 / 7 N·m", "24 V"),
        ("Gripper", "DM-J4310-2EC", "3 / 7 N·m", "24 V"),
    ]
    colors = ["#10203A", "#1E7F8C", "#1E7F8C", "#C47A00", "#C47A00"]
    x = 36
    for (name, motor, torque, supply), color in zip(items, colors):
        d.rounded_rectangle((x, 140, x + 250, 420), radius=16, fill=color)
        fill = "#F3F1EC"
        d.text((x + 16, 160), name, font=font(22, True), fill=fill)
        d.text((x + 16, 210), motor, font=small, fill=fill)
        d.text((x + 16, 250), torque, font=body, fill=fill)
        d.text((x + 16, 280), supply, font=body, fill=fill)
        d.text((x + 16, 340), "Qty per arm", font=body, fill="#F2A03D")
        qty = {"J1  J2": "2", "J3": "1", "J4": "1", "J5  J6  J7": "3", "Gripper": "1"}[name]
        d.text((x + 16, 366), qty, font=font(28, True), fill=fill)
        x += 270

    d.text((36, 470), "Pair of arms:  4 × 8009P    2 × 4340P    2 × 4340    8 × 4310", font=small, fill="#10203A")
    d.text((36, 520), "CAN-FD on the Jetson AGX Thor.  Left arm can1, right arm can0.", font=body, fill="#243447")
    d.text((36, 560), "Rated torque is the first number. Peak torque is the second.", font=body, fill="#243447")
    d.text((36, 620), "The two RobStride 01 neck motors stay on the Orin Nano Super. They are a different bus.", font=body, fill="#495467")
    img.save(out / "openarm-joints.png")


def costs():
    img = Image.new("RGB", (1400, 640), "#F3F1EC")
    d = ImageDraw.Draw(img)
    d.text((36, 24), "OpenArm 2.0 parts cost vs a bought pair", font=font(28, True), fill="#10203A")
    d.text((36, 66), "Yen from the published bimanual BOM. (USD) uses 150 JPY = 1 USD.", font=font(15), fill="#1E7F8C")

    rows = [
        ("Actuators, 16 motors", 2649, "#10203A"),
        ("Machined arm parts", 2107, "#1E7F8C"),
        ("Gripper parts", 720, "#C47A00"),
        ("Electrical", 564, "#495467"),
        ("Off-the-shelf + pedestal", 364, "#7A8494"),
    ]
    max_v = 6500
    y = 120
    for label, usd, color in rows:
        d.text((36, y), label, font=font(16), fill="#10203A")
        w = int(900 * usd / max_v)
        d.rounded_rectangle((360, y, 360 + w, y + 28), radius=6, fill=color)
        d.text((360 + w + 12, y + 4), f"(USD {usd:,})", font=font(16, True), fill="#10203A")
        y += 48

    d.text((36, 400), "Japan parts total    ¥960,438 (USD 6,403)", font=font(18, True), fill="#10203A")
    d.text((36, 450), "Bought pair, listed sellers    about $4,999 to $6,500", font=font(18, True), fill="#1E7F8C")
    d.text((36, 510), "Self-build matches the Japan sheet. It does not beat a $5,000 finished pair", font=font(16), fill="#495467")
    d.text((36, 548), "once shipping, duty, tools, and a spare motor are included.", font=font(16), fill="#495467")
    img.save(out / "openarm-cost.png")


if __name__ == "__main__":
    joints()
    costs()
    print(out / "openarm-joints.png")
    print(out / "openarm-cost.png")
