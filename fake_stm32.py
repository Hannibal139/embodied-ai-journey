# fake_stm32.py
import serial
import time
import numpy as np
import protocol


def main():
    # socat 的发送端
    ser = serial.Serial("/dev/pts/4", 115200, timeout=0.001)

    t = 0.0

    while True:
        t += 0.01

        # q1、q2 的单位是弧度
        q1 = np.radians(30.0 * np.sin(t))
        q2 = np.radians(45.0 + 20.0 * np.sin(0.7 * t))

        frame = protocol.to_bytes(q1, q2)
        ser.write(frame)

        print(f"send q1={q1:.4f}, q2={q2:.4f}")

        # 100 Hz 发送
        time.sleep(0.01)


if __name__ == "__main__":
    main()

