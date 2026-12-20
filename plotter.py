# plotter.py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np
from kinematics import forward

L1 = 1.0
L2 = 1.0

fig, ax = plt.subplots(figsize=(6, 6))
ax.set_xlim(-2.2, 2.2)
ax.set_ylim(-2.2, 2.2)
ax.set_aspect("equal")
ax.grid(True, alpha=0.3)

link1, = ax.plot([], [], "b-", lw=3)
link2, = ax.plot([], [], "r-", lw=3)
tip, = ax.plot([], [], "ko", markersize=6)
trace, = ax.plot([], [], "g.", markersize=2)

trace_x = []
trace_y = []

def init():
    link1.set_data([], [])
    link2.set_data([], [])
    tip.set_data([], [])
    trace.set_data([], [])
    return link1, link2, tip, trace

def update(frame):
    q1 = np.radians(frame * 4)
    q2 = np.radians(60 + 30 * np.sin(frame * 0.15))
    x, y = forward(q1, q2, L1, L2)

    j1_x = L1 * np.cos(q1)
    j1_y = L1 * np.sin(q1)

    link1.set_data([0, j1_x], [0, j1_y])
    link2.set_data([j1_x, x], [j1_y, y])
    # 单点改成列表
    tip.set_data([x], [y])

    trace_x.append(x)
    trace_y.append(y)
    trace.set_data(trace_x, trace_y)
    return link1, link2, tip, trace

if __name__ == "__main__":
    print("开始生成动画...")
    anim = FuncAnimation(
        fig, update,
        frames=30,
        init_func=init,
        blit=True
    )
    anim.save("figs/anim.gif", writer="pillow", fps=8)
    print("完成：figs/anim.gif")

