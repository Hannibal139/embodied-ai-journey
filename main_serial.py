import serial
from protocol import from_bytes

ser = serial.Serial("/dev/pts/3", baudrate=115200, timeout=0.1)

while True:
    raw = ser.read(10)
    if len(raw) == 10:
        res = from_bytes(raw)
        if res is not None:
            q1, q2 = res
            print(f"recv q1={q1:.3f}, q2={q2:.3f}")
