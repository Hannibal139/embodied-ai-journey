import math

class UnitConverter:
    def __init__(self):
        # 示例换算表，你可以按需扩充
        self.factor = {
            "m_cm": 100,
            "cm_m": 0.01,
            "km_m": 1000
        }

    def convert(self, val, from_u, to_u):
        key = f"{from_u}_{to_u}"
        if key not in self.factor:
            raise ValueError("不支持该单位转换")
        return val * self.factor[key]

if __name__ == "__main__":
    conv = UnitConverter()
    while True:
        try:
            raw = input("输入：值 原单位 目标单位（q退出）：")
            if raw.strip().lower() == "q":
                break
            v_str, fu, tu = raw.split()
            v = float(v_str)
            res = conv.convert(v, fu, tu)
            print(f"结果：{res}")
        except ValueError as e:
            print(f"输入错误：{e}")
        except Exception:
            print("格式不对，示例：1 m cm")
