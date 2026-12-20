import numpy as np

def to_bytes(q1, q2):
    buf = bytearray()
    buf.append(0xAA)
    buf.extend(np.array(q1, dtype=np.float32).tobytes())
    buf.extend(np.array(q2, dtype=np.float32).tobytes())
    
    ck = sum(buf) & 0xFF
    buf.append(ck)
    return bytes(buf)

def from_bytes(raw: bytes):
    if len(raw) != 1 + 4 + 4 + 1:
        return None
    if raw[0] != 0xAA:
        return None

    ck_calc = sum(raw[:-1]) & 0xFF
    if ck_calc != raw[-1]:
        return None
    
    q1 = np.frombuffer(raw[1:5],dtype=np.float32)[0]
    q2 = np.frombuffer(raw[5:9],dtype=np.float32)[0]
    return float(q1), float(q2)
