"""Architecture diagram for HR-SAD A-03 (Jetson, ROS 2, Teensy)."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out = Path(__file__).resolve().parent


def font(size, bold=False):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    path = Path(r"C:\Windows\Fonts") / name
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def box(draw, xy, fill, edge, title, lines, title_font, body_font):
    draw.rounded_rectangle(xy, radius=16, fill=fill, outline=edge, width=3)
    x0, y0, x1, y1 = xy
    draw.text((x0 + 18, y0 + 12), title, font=title_font, fill="#10203A")
    y = y0 + 48
    for line in lines:
        draw.text((x0 + 18, y), line, font=body_font, fill="#243447")
        y += 26


def main():
    img = Image.new("RGB", (1600, 980), "#F3F1EC")
    d = ImageDraw.Draw(img)
    title = font(32, True)
    small = font(16, True)
    body = font(16)
    d.text((40, 28), "HR-SAD 1.0  —  Jetson ROS 2 graph to Teensy", font=title, fill="#10203A")
    d.text((40, 74), "ISO/IEC/IEEE 42010  ·  Phase-0 balance now, MoveIt 2 and Nav2 in Phase-1", font=body, fill="#1E7F8C")

    box(d, (40, 130, 500, 300), "#D9F3EA", "#1E7F8C", "Jetson  ·  planning", [
        "move_group   (MoveIt 2)",
        "bt_navigator, controller  (Nav2)",
        "balance_outer",
        "Publishes goals, cmd_vel, refs",
    ], small, body)
    box(d, (550, 130, 1050, 300), "#FFF0D6", "#C47A00", "Jetson  ·  ros2_control", [
        "controller_manager",
        "joint_trajectory_controller",
        "joint_state_broadcaster",
        "hr_teensy_hardware  (plugin)",
    ], small, body)
    box(d, (1100, 130, 1560, 300), "#E8EEF7", "#495467", "Jetson  ·  state", [
        "robot_state_publisher",
        "/joint_states   /tf",
        "/hr/faults   /hr/mode",
        "Logging and operator status",
    ], small, body)

    d.polygon([(760, 310), (800, 310), (780, 350)], fill="#1E7F8C")
    d.text((820, 318), "USB serial  ·  versioned ICD  ·  heartbeat", font=small, fill="#1E7F8C")

    box(d, (430, 370, 1170, 560), "#10203A", "#10203A", "", [], small, body)
    d.text((455, 395), "Teensy 4.x   real-time peer", font=font(22, True), fill="#F3F1EC")
    d.text((455, 445), "1 kHz balance / arbitration loop", font=body, fill="#F3F1EC")
    d.text((455, 478), "Watchdog, torque limits, SafeStop, E-stop", font=body, fill="#F3F1EC")
    d.text((455, 511), "Does not run MoveIt or Nav2", font=body, fill="#F2A03D")

    d.polygon([(780, 570), (820, 570), (800, 610)], fill="#495467")

    box(d, (40, 630, 760, 820), "#FFFFFF", "#495467", "Actuators", [
        "EtherCAT preferred, CAN-FD if reviewed",
        "COTS arm / leg masters or project drives",
        "STO and fault bits back to the Teensy",
    ], small, body)
    box(d, (820, 630, 1560, 820), "#FFFFFF", "#1E7F8C", "Topics that cross the link", [
        "Jetson to Teensy: mode, balance ref, joint cmd",
        "Teensy to Jetson: joint state, IMU, faults",
        "Missed heartbeat or stale ref forces SafeStop",
    ], small, body)

    d.text((40, 880), "Nav2 /cmd_vel is a walk request. The Teensy still owns balance and will refuse a command that breaks SafeStop.", font=body, fill="#495467")
    d.text((40, 920), "High-level nodes never open the Teensy port. Only hr_teensy_hardware does.", font=body, fill="#495467")
    img.save(out / "hr-sad-architecture.png")
    print(out / "hr-sad-architecture.png")


if __name__ == "__main__":
    main()
