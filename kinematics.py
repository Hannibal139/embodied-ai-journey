# kinematics.py
import numpy as np

L1 = 100.0
L2 = 100.0

def forward(q1_deg, q2_deg):
    q1 = np.radians(q1_deg)
    q2 = np.radians(q2_deg)
    x = L1 * np.cos(q1) + L2 * np.cos(q1 + q2)
    y = L1 * np.sin(q1) + L2 * np.sin(q1 + q2)
    theta = np.degrees(q1 + q2)
    return x, y, theta

def inverse(x, y):
    r_sq = x ** 2 + y ** 2
    r = np.sqrt(r_sq)
    if r > L1 + L2 or r < abs(L1 - L2):
        return []
    c2 = (r_sq - L1 ** 2 - L2 ** 2) / (2 * L1 * L2)
    c2 = np.clip(c2, -1.0, 1.0)
    solutions = []
    for sign in [-1,1]:
        q2 = sign * np.arccos(c2)
        phi = np.arctan2(y, x)
        alpha = np.arctan2(L2 * np.sin(q2), L1 + L2 * np.cos(q2))
        q1 = phi - alpha
    	
        q1d = np.degrees(q1) % 360
        q2d = np.degrees(q2) % 360
        if 0 <= q1d <= 180 and 0 <= q2d <= 180:
            solutions.append((q1d, q2d))
    return solutions


if __name__ == "__main__":
    def angle_diff(a, b):
        return ((a - b + 180) % 360) - 180

    np.random.seed(0)
    max_err = 0.0
    for _ in range(100):
        q1r = np.random.uniform(0, 180)
        q2r = np.random.uniform(0, 180)
        x, y, _ = forward(q1r, q2r)
        sols = inverse(x, y)
        if len(sols) >= 1:
            q1i, q2i = sols[0]
        dq1 = angle_diff(q1i, q1r)
        dq2 = angle_diff(q2i, q2r)
        err = np.hypot(dq1, dq2)
        if err > max_err:
            max_err = err
    # 同时打印定点+科学计数，看清真实浮点误差
    print(f"max joint error: {max_err:.4f} deg, raw = {max_err:.2e}")

    # 测试不可达（取消注释验证抛出异常）
    # print(inverse(300, 0))



