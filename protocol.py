import struct

HEAD0, HEAD1 = 0xAA, 0x55
PAYLOAD_LEN = 14
FRAME_LEN = 2 + 1 + PAYLOAD_LEN + 2

_fmt = "<Ihhhhh"                     # tick, cnt, duty, rpm_m, rpm_t, rpm_f

def _crc_table():
    tab = []
    for i in range(256):
        c = i
        for _ in range(8):
            c = (c >> 1) ^ 0xA001 if c & 1 else c >> 1
        tab.append(c)
    return tab

_CRC_TAB = _crc_table()

def crc16_modbus(data: bytes) -> int:
    crc = 0xFFFF
    for b in data:
        crc = (crc >> 8) ^ _CRC_TAB[(crc ^ b) & 0xFF]
    return crc


def pack(tick, cnt, duty, rpm_m, rpm_t, rpm_f) -> bytes:
    payload = struct.pack(_fmt, tick, cnt, duty, rpm_m, rpm_t, rpm_f)
    head_len = bytes([HEAD0, HEAD1, len(payload)])
    crc = crc16_modbus(head_len[1:])          # 覆盖 len + payload
    return head_len + payload + struct.pack("<H", crc)


class FrameParser:
    """字节流进来，完整的帧出去。处理粘包、半帧、坏帧。"""
    def __init__(self):
        self.buf = bytearray()
        self.n_ok = 0
        self.n_crc_err = 0
        self.n_drop = 0

    def feed(self, chunk: bytes):
        self.buf += chunk
        out = []
        while True:
            if len(self.buf) < FRAME_LEN:
                break
            i = self.buf.find(bytes([HEAD0, HEAD1]))
            if i < 0:
                self.n_drop += len(self.buf)
                self.buf.clear()
                break
            if i > 0:
                self.n_drop += i
                del self.buf[:i]
            if len(self.buf) < FRAME_LEN:
                break
            if self.buf[2] != PAYLOAD_LEN:
                self.n_drop += 1
                del self.buf[:1]
                continue
            crc_calc = crc16_modbus(bytes(self.buf[2:3 + PAYLOAD_LEN]))
            crc_recv = struct.unpack("<H", bytes(self.buf[3 + PAYLOAD_LEN:
                                                 5 + PAYLOAD_LEN]))[0]
            if crc_calc != crc_recv:
                self.n_crc_err += 1
                del self.buf[:1]
                continue
            vals = struct.unpack(_fmt, bytes(self.buf[3:3 + PAYLOAD_LEN]))
            out.append(vals)
            self.n_ok += 1
            del self.buf[:FRAME_LEN]
        return out

