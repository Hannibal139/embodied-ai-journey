import sys
import time
import math
from collections import deque

import numpy as np
import serial

import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from protocol import from_bytes

# ===================== 串口配置 =====================
PORT = "/dev/pts/5"
BAUDRATE = 115200

# ===================== 绘图配置 =====================
MAX_POINTS = 300
Y_MIN = -2.0
Y_MAX = 2.0

# ===================== 机械臂配置 =====================
L1 = 1.0
L2 = 1.0

# 左右两个子图
fig, (ax_arm, ax_angle) = plt.subplots(
    1, 2, figsize=(12, 5)
)

ax_arm.set_title("2-DOF Arm")
ax_arm.set_xlim(-2.3, 2.3)
ax_arm.set_ylim(-2.3, 2.3)
ax_arm.set_aspect("equal")
ax_arm.grid(True)

ax_angle.set_title("Actual / Target Angle")
ax_angle.set_xlabel("Sample")
ax_angle.set_ylabel("Angle [rad]")
ax_angle.set_ylim(Y_MIN, Y_MAX)
ax_angle.grid(True)

link1, = ax_arm.plot(
    [], [], color="blue", linewidth=3
)
link2, = ax_arm.plot(
    [], [], color="red", linewidth=3
)
tip, = ax_arm.plot(
    [], [], "o", color="red", markersize=8
)

actual_line, = ax_angle.plot(
    [], [], color="blue", label="actual angle"
)
target_line, = ax_angle.plot(
    [], [], color="red", label="target angle"
)
ax_angle.legend()

# 数据缓存
actual_x = deque(maxlen=MAX_POINTS)
actual_y = deque(maxlen=MAX_POINTS)
target_x = deque(maxlen=MAX_POINTS)
target_y = deque(maxlen=MAX_POINTS)

# 接收缓存和统计
rx_buffer = bytearray()
frame_count = 0
bad_count = 0
byte_count = 0
last_print_time = time.time()


def forward(q1, q2, l1, l2):
    """
    相对角度机械臂：
    q1 是第一杆绝对角度；
    q2 是第二杆相对第一杆的角度。
    """
    x1 = l1 * math.cos(q1)
    y1 = l1 * math.sin(q1)

    x2 = x1 + l2 * math.cos(q1 + q2)
    y2 = y1 + l2 * math.sin(q1 + q2)

    return x1, y1, x2, y2


def read_and_parse(ser):
    """
    从串口读取新字节，并按照 0xAA 帧头 + 累加和进行同步。
    协议：
    [0xAA][float32 q1][float32 q2][checksum]
    总长度 10 字节。
    """
    global rx_buffer, frame_count, bad_count, byte_count

    waiting = ser.in_waiting
    if waiting <= 0:
        return None

    data = ser.read(waiting)
    rx_buffer.extend(data)
    byte_count += len(data)

    result = None

    while True:
        # 找到帧头 0xAA
        start = rx_buffer.find(b"\xAA")

        if start < 0:
            # 没有帧头，只保留最后一个字节，防止误删可能的帧头
            if len(rx_buffer) > 1:
                del rx_buffer[:-1]
            break

        # 删除帧头之前的垃圾字节
        if start > 0:
            del rx_buffer[:start]

        # 还不够一帧
        if len(rx_buffer) < 10:
            break

        frame = bytes(rx_buffer[:10])
        parsed = from_bytes(frame)

        if parsed is None:
            # 校验失败，丢弃这个假帧头，继续寻找下一个
            bad_count += 1
            del rx_buffer[0]
            continue

        # 成功解析一帧
        q1, q2 = parsed
        frame_count += 1
        result = (q1, q2)

        # 删除已经处理完的 10 个字节
        del rx_buffer[:10]

    return result


def init():
    link1.set_data([], [])
    link2.set_data([], [])
    tip.set_data([], [])
    actual_line.set_data([], [])
    target_line.set_data([], [])
    return link1, link2, tip, actual_line, target_line


def update(_):
    global last_print_time

    try:
        frame = read_and_parse(ser)
    except Exception as e:
        print("串口读取错误：", e)
        return link1, link2, tip, actual_line, target_line

    if frame is None:
        return link1, link2, tip, actual_line, target_line

    actual_angle, target_angle = frame

    sample_index = len(actual_x)

    actual_x.append(sample_index)
    actual_y.append(actual_angle)

    target_x.append(sample_index)
    target_y.append(target_angle)

    # 更新机械臂
    j1_x = L1 * math.cos(actual_angle)
    j1_y = L1 * math.sin(actual_angle)

    end_x, end_y = (
        j1_x + L2 * math.cos(
            actual_angle + target_angle
        ),
        j1_y + L2 * math.sin(
            actual_angle + target_angle
        )
    )

    link1.set_data([0, j1_x], [0, j1_y])
    link2.set_data([j1_x, end_x], [j1_y, end_y])
    tip.set_data([end_x], [end_y])

    # 更新曲线
    actual_line.set_data(actual_x, actual_y)
    target_line.set_data(target_x, target_y)

    # 固定滚动窗口
    if len(actual_x) > 0:
        x_start = max(0, sample_index - MAX_POINTS)
        ax_angle.set_xlim(
            x_start,
            x_start + MAX_POINTS
        )

    # 每秒打印一次统计
    now = time.time()
    if now - last_print_time >= 1.0:
        print(
            f"成功帧={frame_count} "
            f"坏帧={bad_count} "
            f"接收字节={byte_count} "
            f"actual={actual_angle:.4f} "
            f"target={target_angle:.4f}"
        )
        last_print_time = now

    return link1, link2, tip, actual_line, target_line


def main():
    global ser

    print(f"正在打开串口 {PORT} ...")

    try:
        ser = serial.Serial(
            PORT,
            BAUDRATE,
            timeout=0.01
        )
    except Exception as e:
        print("串口打开失败：", e)
        print("请确认：")
        print("1. socat 虚拟串口已经创建；")
        print("2. 当前端口号与代码里的 PORT 一致；")
        print("3. fake_stm32.py 正在使用另一个端口；")
        print("4. 没有其他程序占用该串口。")
        input("按回车退出...")
        sys.exit(1)

    print("串口打开成功，等待数据...")

    anim = FuncAnimation(
        fig,
        update,
        init_func=init,
        interval=20,
        blit=True,
        cache_frame_data=False
    )

    plt.show()

    ser.close()
    print("串口已关闭")


if __name__ == "__main__":
    main()

