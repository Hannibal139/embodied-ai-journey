import serial
import time
from protocol import to_bytes

ser = serial.Serial("/dev/pts/2", baudrate=115200, timeout=0.01)
cnt = 0
t_start = time.time()
while True:
    q1 = cnt * 0.02
    q2 = cnt * 0.01
    frame = to_bytes(q1, q2)
    ser.write(frame)
    print(f"send q1={q1:.3f}, q2={q2:.3f}")
    cnt += 1
    time.sleep(0.05)
