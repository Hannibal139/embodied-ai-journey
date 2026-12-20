import numpy as np

L1 = 1.0
L2 = 1.0

def forward(q1, q2, L1, L2):
    x = L1 * np.cos(q1) + L2 * np.cos(q1 + q2)
    y = L1 * np.sin(q1) + L2 * np.sin(q1 + q2)
    return x, y

def inverse(x, y, L1, L2):
    r_sq = x ** 2 + y ** 2
    r = np.sqrt(r_sq)
    # 不在可达空间
    if r > L1 + L2 or r < abs(L1 - L2):
        return []

    cos_q2 = (r_sq - L1 ** 2 - L2 ** 2) / (2 * L1 * L2)
    cos_q2 = np.clip(cos_q2, -1.0, 1.0)

    q2_a = np.arccos(cos_q2)
    q2_b = -np.arccos(cos_q2)

    phi = np.arctan2(y, x)
    beta_a = np.arctan2(L2 * np.sin(q2_a), L1 + L2 * np.cos(q2_a))
    q1_a = phi - beta_a

    beta_b = np.arctan2(L2 * np.sin(q2_b), L1 + L2 * np.cos(q2_b))
    q1_b = phi - beta_b

    return [(q1_a, q2_a), (q1_b, q2_b)]




