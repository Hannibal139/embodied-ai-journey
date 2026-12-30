#!/usr/bin/env python3
"""
STM32 速度环离线仿真。
与 ctrl.c / speed.c 同构，用于无硬件时整定 Kp/Ki。
用法：
    python sim_motor.py --kp 250 --ki 20
    python sim_motor.py --sweep 100 200 300 400 500
"""

import argparse
import os
from collections import deque

import numpy as np
import matplotlib.pyplot as plt

# ============ 与 ctrl.c 完全对齐的参数 ============
DEADZONE           = 150     # 电机启动死区（duty 分度）
RPM_PER_DUTY_MILLI = 3000    # k × 1000，k = 3.0 RPM/duty
DUTY_MAX           = 1000
INTEG_MAX          = 300
ERR_DEADBAND       = 2       # RPM
OUT_DEADZONE       = 20      # duty 分度

# ============ 被控对象参数 ============
TAU         = 0.025          # 一阶惯性时间常数，s
DT          = 0.01           # 10 ms 控制周期，与 R_M_WIN 一致
NOISE_RPM   = 5.0            # 编码器量化 + 机械噪声
DELAY_STEPS = 2              # PWM→转矩延迟 20 ms


class SimMotor:
    """带死区、一阶惯性、纯延迟、噪声的空载直流电机"""

    def __init__(self, seed=42):
        self.rng = np.random.default_rng(seed)
        self.rpm = 0.0
        self.delay = deque([0] * DELAY_STEPS, maxlen=DELAY_STEPS)

    def step(self, duty):
        self.delay.append(duty)
        duty_d = self.delay[0]                 # 延迟后的指令生效

        d = abs(duty_d)
        if d > DEADZONE:
            tgt = (d - DEADZONE) * RPM_PER_DUTY_MILLI / 1000.0
            if duty_d < 0:
                tgt = -tgt
        else:
            tgt = 0.0

        alpha = 1.0 - np.exp(-DT / TAU)
        self.rpm += alpha * (tgt - self.rpm)

        return self.rpm + self.rng.normal(0.0, NOISE_RPM)


class PIController:
    """与 ctrl.c 的 Ctrl_Update 同构"""

    def __init__(self, kp, ki):
        self.kp = kp
        self.ki = ki
        self.integ = 0.0

    def update(self, target, feedback):
        err = target - feedback
        if abs(err) < ERR_DEADBAND:
            err = 0.0

        ff = target * 1000.0 / RPM_PER_DUTY_MILLI
        p = self.kp * err / 1000.0

        out = ff + p + self.integ
        if -DUTY_MAX < out < DUTY_MAX:
            self.integ += self.ki * err / 1000.0
            self.integ = max(-INTEG_MAX, min(INTEG_MAX, self.integ))

        out = ff + p + self.integ

        if out > 0:
            out += DEADZONE
        elif out < 0:
            out -= DEADZONE

        if abs(out) < OUT_DEADZONE:
            out = 0.0

        return max(-DUTY_MAX, min(DUTY_MAX, out))


def run_step(kp, ki, target=500.0, t_total=3.0):
    """跑一次阶跃，返回时间序列"""
    n = int(t_total / DT)
    motor = SimMotor()
    ctrl = PIController(kp, ki)

    t = np.arange(n) * DT
    ref = np.full(n, target)
    rpm = np.zeros(n)
    duty = np.zeros(n)

    for i in range(n):
        # 先测速（读模型当前值）
        fb = motor.rpm
        # PI 算新 duty
        d = ctrl.update(target, fb)
        # 电机走一步
        r = motor.step(d)

        rpm[i] = r
        duty[i] = d

    return t, ref, rpm, duty


def calc_metrics(t, ref, rpm):
    target = ref[0]
    final = np.mean(rpm[-int(0.5 / DT):])
    err = abs(final - target) / target

    lo, hi = target * 0.1, target * 0.9
    t_rise = float("nan")
    for i in range(len(rpm)):
        if rpm[i] >= lo:
            for j in range(i, len(rpm)):
                if rpm[j] >= hi:
                    t_rise = t[j] - t[i]
                    break
            break

    peak = np.max(rpm)
    overshoot = (peak - target) / target * 100.0

    band = target * 0.05
    above = rpm > target + band
    crossings = int(np.sum(above[1:] != above[:-1]))

    return {
        "t_rise_ms": t_rise * 1000,
        "overshoot_pct": overshoot,
        "ss_error_rpm": abs(final - target),
        "ss_error_pct": err * 100,
        "crossings": crossings,
        "final_rpm": final,
    }


def plot_result(t, ref, rpm, duty, kp, ki, save_path=None):
    fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True,
                           gridspec_kw={"height_ratios": [2, 1]})

    ax[0].plot(t, ref, "k--", lw=1, label="target")
    ax[0].plot(t, rpm, "b", lw=1.2, label="rpm (feedback)")
    ax[0].set_ylabel("RPM")
    ax[0].set_title(f"Speed step response   Kp={kp}  Ki={ki}")
    ax[0].legend(loc="lower right")
    ax[0].grid(alpha=0.3)

    ax[1].plot(t, duty, "r", lw=1, label="duty")
    ax[1].set_xlabel("time (s)")
    ax[1].set_ylabel("duty")
    ax[1].legend(loc="upper right")
    ax[1].grid(alpha=0.3)

    fig.tight_layout()
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, dpi=120)
        print(f"[save] {save_path}")
    plt.show()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kp", type=float, default=250)
    ap.add_argument("--ki", type=float, default=20)
    ap.add_argument("--target", type=float, default=500)
    ap.add_argument("--t", type=float, default=3.0)
    ap.add_argument("--sweep", type=float, nargs="*", default=None,
                    help="扫 Kp 列表，如 --sweep 100 200 300 400")
    ap.add_argument("--no-plot", action="store_true")
    args = ap.parse_args()

    if args.sweep:
        print(f"{'Kp':>6} {'Ki':>6} {'rise(ms)':>10} {'over(%)':>9} "
              f"{'ss_err(RPM)':>12} {'crossings':>10}")
        print("-" * 62)
        for kp in args.sweep:
            t, ref, rpm, _ = run_step(kp, args.ki, args.target, args.t)
            m = calc_metrics(t, ref, rpm)
            print(f"{kp:>6.0f} {args.ki:>6.0f} {m['t_rise_ms']:>10.1f} "
                  f"{m['overshoot_pct']:>9.1f} {m['ss_error_rpm']:>12.1f} "
                  f"{m['crossings']:>10d}")
        return

    t, ref, rpm, duty = run_step(args.kp, args.ki, args.target, args.t)
    m = calc_metrics(t, ref, rpm)

    print(f"Kp={args.kp}  Ki={args.ki}  target={args.target}")
    print(f"  上升时间   : {m['t_rise_ms']:.1f} ms")
    print(f"  超调       : {m['overshoot_pct']:.1f} %")
    print(f"  稳态误差   : {m['ss_error_rpm']:.1f} RPM ({m['ss_error_pct']:.2f}%)")
    print(f"  穿越次数   : {m['crossings']}  (>=4 视为振荡)")
    print(f"  稳态转速   : {m['final_rpm']:.1f} RPM")

    if not args.no_plot:
        plot_result(t, ref, rpm, duty, args.kp, args.ki,
                    save_path=f"figs/sim_kp{int(args.kp)}_ki{int(args.ki)}.png")


if __name__ == "__main__":
    main()

