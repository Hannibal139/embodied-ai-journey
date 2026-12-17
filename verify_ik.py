import warnings
import numpy as np
import matplotlib.pyplot as plt
import os
from kinematics import forward, inverse

warnings.filterwarnings("ignore", category=UserWarning)
os.makedirs("figs", exist_ok=True)
plt.rcParams["figure.dpi"] = 150

L1 = 1.0
L2 = 1.0
N = 80

if __name__ == "__main__":
    xs = np.linspace(-(L1 + L2), L1 + L2, N)
    ys = np.linspace(-(L1 + L2), L1 + L2, N)

    elbow_up_x = []
    elbow_up_y = []
    elbow_down_x = []
    elbow_down_y = []

    total = 0
    reach = 0

    for x in xs:
        for y in ys:
            total += 1
            sols = inverse(x, y, L1, L2)
            if len(sols) == 0:
                continue
            reach += 1
            (q1a, q2a), _ = sols
            if q2a > 0:
                elbow_up_x.append(x)
                elbow_up_y.append(y)
            else:
                elbow_down_x.append(x)
                elbow_down_y.append(y)

    print(f"总采样点：{total}")
    print(f"可达点：{reach}")

    fig, ax = plt.subplots()
    ax.scatter(elbow_up_x, elbow_up_y, s=3, c="#4477dd", label="Elbow up")
    ax.scatter(elbow_down_x, elbow_down_y, s=3, c="#ee8833", label="Elbow down")

    # 画理论奇异圆
    theta = np.linspace(0, 2 * np.pi, 200)
    r_outer = L1 + L2
    r_inner = abs(L1 - L2)
    ax.plot(r_outer * np.cos(theta), r_outer * np.sin(theta), "r--", label="Singular boundary")
    ax.plot(r_inner * np.cos(theta), r_inner * np.sin(theta), "r--")

    ax.axis("equal")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.legend()
    ax.set_title("2-link IK verification")
    plt.savefig("figs/ik_verify.png")
    plt.close()

