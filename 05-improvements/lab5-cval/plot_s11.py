#!/usr/bin/env python3
"""Generate Overleaf报告模板/images/S11.png from N=10 TVAL vs CVAL summary.json."""
from pathlib import Path
import json
import os

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_cache")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
SUMMARY_PATH = ROOT / "results" / "summary.json"
OUT_PNG = REPO / "Overleaf报告模板" / "images" / "S11.png"

# Configure CJK font cleanly
FONT_PATH = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
if Path(FONT_PATH).exists():
    font_manager.fontManager.addfont(FONT_PATH)
    cjk_name = font_manager.FontProperties(fname=FONT_PATH).get_name()
    plt.rcParams["font.sans-serif"] = [cjk_name, "DejaVu Sans"]
else:
    plt.rcParams["font.sans-serif"] = ["WenQuanYi Zen Hei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# Colorblind-safe high-contrast palette
C_TVAL = "#D95F02"   # Vermilion / orange-red (baseline)
C_CVAL = "#1F77B4"   # Deep blue (improved)
C_IDEAL = "#555555"  # Neutral dark gray
C_GRID = "#E2E8F0"


def style_ax(ax):
    ax.grid(True, linestyle="--", linewidth=0.7, color=C_GRID, alpha=0.9)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#94A3B8")
    ax.spines["bottom"].set_color("#94A3B8")
    ax.tick_params(colors="#1E293B", labelsize=9.5)


def main():
    data = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    n = data["n_rounds"]
    rounds_x = np.arange(1, n + 1)

    t1000_obs = [r["observed_hz"] for r in data["rounds"]["tval_1000"]]
    c1000_obs = [r["observed_hz"] for r in data["rounds"]["cval_1000"]]
    t500_obs = [r["observed_hz"] for r in data["rounds"]["tval_500"]]
    c500_obs = [r["observed_hz"] for r in data["rounds"]["cval_500"]]

    st_t1000 = data["variants"]["tval_1000"]
    st_c1000 = data["variants"]["cval_1000"]
    st_t500 = data["variants"]["tval_500"]
    st_c500 = data["variants"]["cval_500"]

    fig, axes = plt.subplots(2, 2, figsize=(13.2, 7.8), dpi=300)
    fig.patch.set_facecolor("white")

    # (a) 1000 Hz per-round observed frequency
    ax = axes[0, 0]
    style_ax(ax)
    ax.axhline(1000.0, color=C_IDEAL, linestyle=":", linewidth=1.3, label="理想目标 1000 Hz")
    ax.plot(rounds_x, t1000_obs, marker="s", markersize=5.5, linewidth=1.8, color=C_TVAL,
            label=f"TVAL 基线 ({st_t1000['mean_observed_hz']:.2f}±{st_t1000['sd_observed_hz']:.2f} ticks/s)")
    ax.plot(rounds_x, c1000_obs, marker="o", markersize=5.5, linewidth=2.0, color=C_CVAL,
            label=f"CVAL 改进 ({st_c1000['mean_observed_hz']:.2f}±{st_c1000['sd_observed_hz']:.2f} ticks/s)")
    ax.fill_between(rounds_x,
                    st_t1000["mean_observed_hz"] - st_t1000["sd_observed_hz"],
                    st_t1000["mean_observed_hz"] + st_t1000["sd_observed_hz"],
                    color=C_TVAL, alpha=0.10)
    ax.annotate("R6 宿主机短时抖动\n993.86 (追赶保护生效)",
                xy=(6, c1000_obs[5]), xytext=(6.25, 950),
                fontsize=8.3, color="#0F172A",
                bbox=dict(boxstyle="round,pad=0.25", fc="#F8FAFC", ec="#94A3B8", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#475569", lw=0.9))
    ax.set_title("(a) 1000 Hz 档位各轮实测频率（N=10 轮）", fontsize=11, fontweight="bold", pad=8, color="#0F172A")
    ax.set_xlabel("交替实验轮次 (Round)", fontsize=9.8)
    ax.set_ylabel("观测频率 (ticks/s)", fontsize=9.8)
    ax.set_xticks(rounds_x)
    ax.set_ylim(805, 1022)
    ax.legend(loc="lower left", fontsize=8.3, frameon=True, facecolor="white", framealpha=0.92, edgecolor="#CBD5E1")

    # (b) 500 Hz per-round observed frequency
    ax = axes[0, 1]
    style_ax(ax)
    ax.axhline(500.0, color=C_IDEAL, linestyle=":", linewidth=1.3, label="理想目标 500 Hz")
    ax.plot(rounds_x, t500_obs, marker="s", markersize=5.5, linewidth=1.8, color=C_TVAL,
            label=f"TVAL 基线 ({st_t500['mean_observed_hz']:.2f}±{st_t500['sd_observed_hz']:.2f} ticks/s)")
    ax.plot(rounds_x, c500_obs, marker="o", markersize=5.5, linewidth=2.0, color=C_CVAL,
            label=f"CVAL 改进 ({st_c500['mean_observed_hz']:.2f}±{st_c500['sd_observed_hz']:.2f} ticks/s)")
    ax.fill_between(rounds_x,
                    st_t500["mean_observed_hz"] - st_t500["sd_observed_hz"],
                    st_t500["mean_observed_hz"] + st_t500["sd_observed_hz"],
                    color=C_TVAL, alpha=0.10)
    ax.annotate("R10 宿主机抖动\n494.00 (追赶保护生效)",
                xy=(10, c500_obs[9]), xytext=(5.5, 474),
                fontsize=8.3, color="#0F172A",
                bbox=dict(boxstyle="round,pad=0.25", fc="#F8FAFC", ec="#94A3B8", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#475569", lw=0.9))
    ax.set_title("(b) 500 Hz 档位各轮实测频率（N=10 轮）", fontsize=11, fontweight="bold", pad=8, color="#0F172A")
    ax.set_xlabel("交替实验轮次 (Round)", fontsize=9.8)
    ax.set_ylabel("观测频率 (ticks/s)", fontsize=9.8)
    ax.set_xticks(rounds_x)
    ax.set_ylim(416, 514)
    ax.legend(loc="lower left", fontsize=8.3, frameon=True, facecolor="white", framealpha=0.92, edgecolor="#CBD5E1")

    # (c) Cumulative tick drift within the 0..500 ms window (1000 Hz)
    ax = axes[1, 0]
    style_ax(ax)
    ms_x = np.array([p["target_ms"] for p in st_t1000["per_sample"]])
    t_drift = np.array([p["mean_ticks"] - p["ideal_ticks"] for p in st_t1000["per_sample"]])
    t_sd = np.array([p["sd_ticks"] for p in st_t1000["per_sample"]])
    c_drift = np.array([p["mean_ticks"] - p["ideal_ticks"] for p in st_c1000["per_sample"]])
    c_sd = np.array([p["sd_ticks"] for p in st_c1000["per_sample"]])

    ax.axhline(0.0, color=C_IDEAL, linestyle=":", linewidth=1.3, label="理想零漂移 (ΔTick = 0)")
    ax.errorbar(ms_x, t_drift, yerr=t_sd, marker="s", markersize=5.2, linewidth=1.8, capsize=3,
                color=C_TVAL, label="TVAL 基线：延迟线性累积")
    ax.errorbar(ms_x, c_drift, yerr=c_sd, marker="o", markersize=5.2, linewidth=2.0, capsize=3,
                color=C_CVAL, label="CVAL 改进：相位锁定无累积漂移")
    ax.annotate(f"500 ms 末点：\nTVAL {t_drift[-1]:+.1f}±{t_sd[-1]:.1f} ticks",
                xy=(500, t_drift[-1]), xytext=(285, -59),
                fontsize=8.5, color=C_TVAL, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc="#FFF7ED", ec=C_TVAL, lw=0.8),
                arrowprops=dict(arrowstyle="->", color=C_TVAL, lw=1.0))
    ax.annotate(f"CVAL {c_drift[-1]:+.1f}±{c_sd[-1]:.1f} ticks",
                xy=(500, c_drift[-1]), xytext=(315, -17),
                fontsize=8.5, color=C_CVAL, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc="#EFF6FF", ec=C_CVAL, lw=0.8),
                arrowprops=dict(arrowstyle="->", color=C_CVAL, lw=1.0))
    ax.set_title("(c) 1000 Hz 窗口内累计 Tick 漂移曲线（均值 ± 1 SD）", fontsize=11, fontweight="bold", pad=8, color="#0F172A")
    ax.set_xlabel("采样时刻 (ms，步长 50 ms = 3.125M 计数)", fontsize=9.8)
    ax.set_ylabel("累计 Tick 偏差 ΔTick (实测 - 理想)", fontsize=9.8)
    ax.set_xticks(ms_x)
    ax.set_ylim(-75, 10)
    ax.legend(loc="lower left", fontsize=8.3, frameon=True, facecolor="white", framealpha=0.92, edgecolor="#CBD5E1")

    # (d) Summary bar chart: Relative error magnitude (%) & excess latency (us/tick)
    ax = axes[1, 1]
    style_ax(ax)
    groups = ["1000 Hz (lab5)", "500 Hz (lab5c)"]
    x = np.arange(len(groups))
    w = 0.34
    t_errs = [abs(st_t1000["mean_error_pct"]), abs(st_t500["mean_error_pct"])]
    c_errs = [abs(st_c1000["mean_error_pct"]), abs(st_c500["mean_error_pct"])]
    t_err_sd = [st_t1000["sd_observed_hz"] / 1000 * 100, st_t500["sd_observed_hz"] / 500 * 100]
    c_err_sd = [st_c1000["sd_observed_hz"] / 1000 * 100, st_c500["sd_observed_hz"] / 500 * 100]
    t_us = [st_t1000["mean_excess_us_per_tick"], st_t500["mean_excess_us_per_tick"]]
    c_us = [st_c1000["mean_excess_us_per_tick"], st_c500["mean_excess_us_per_tick"]]

    c_err_lo = [min(v, sd) for v, sd in zip(c_errs, c_err_sd)]
    c_err_hi = c_err_sd

    b1 = ax.bar(x - w / 2, t_errs, width=w, yerr=t_err_sd, capsize=4, color=C_TVAL, alpha=0.88,
                edgecolor="#9A3412", linewidth=0.8, label="TVAL 基线（相对重装）")
    b2 = ax.bar(x + w / 2, c_errs, width=w, yerr=[c_err_lo, c_err_hi], capsize=4, color=C_CVAL, alpha=0.90,
                edgecolor="#1E40AF", linewidth=0.8, label="CVAL 改进（绝对比较累进）")

    for i, rect in enumerate(b1):
        h = rect.get_height()
        ax.text(rect.get_x() + rect.get_width() / 2, h + t_err_sd[i] + 0.45,
                f"{t_errs[i]:.2f}%\n(+{t_us[i]:.1f} us/tick)",
                ha="center", va="bottom", fontsize=8.6, fontweight="bold", color="#9A3412")
    for i, rect in enumerate(b2):
        h = rect.get_height()
        ax.text(rect.get_x() + rect.get_width() / 2, h + c_err_sd[i] + 0.45,
                f"{c_errs[i]:.2f}%\n(+{c_us[i]:.2f} us/tick)",
                ha="center", va="bottom", fontsize=8.6, fontweight="bold", color="#1E40AF")

    ax.set_title("(d) 平均相对频率误差与单周期附加延迟对比", fontsize=11, fontweight="bold", pad=8, color="#0F172A")
    ax.set_xticks(x)
    ax.set_xticklabels(groups, fontsize=10)
    ax.set_ylabel("平均相对频率误差 |Error| (%)", fontsize=9.8)
    ax.set_ylim(0, 16.8)
    ax.legend(loc="upper right", fontsize=8.5, frameon=True, facecolor="white", framealpha=0.92, edgecolor="#CBD5E1")

    fig.suptitle(
        "本组优化对照（S11）：lab5 时钟中断相对 TVAL 重装 vs 绝对 CVAL 累进重装",
        fontsize=13.5, fontweight="bold", color="#0F172A", y=0.985,
    )
    fig.text(
        0.5, 0.942,
        "固定条件：QEMU 8.2.2 virt (GICv3, Cortex-A53, SMP=1, 256M) | GCC 13.3.0 (-Os) | CNTFRQ=62.5 MHz | "
        "未改 main.c 采样 (10×50 ms=0.5 s) | ABAB 交替 N=10 轮 | 开销：.text +48 B, .bss +24 B",
        ha="center", va="center", fontsize=8.8, color="#475569",
    )

    plt.tight_layout(rect=[0.0, 0.0, 1.0, 0.925])
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=300, facecolor="white")
    print(f"Saved {OUT_PNG} ({OUT_PNG.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
