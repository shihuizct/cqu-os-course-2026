#!/usr/bin/env python3
"""Controlled N-round benchmark comparing TVAL (baseline) vs CVAL (Plan A)
on lab5 (1000 Hz) and lab5c (500 Hz) under identical QEMU/CPU/sampling conditions.
"""
from pathlib import Path
import csv
import datetime as dt
import hashlib
import json
import math
import os
import re
import select
import statistics
import subprocess as sp
import sys
import time

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
QEMU_SH = REPO / "03-qemu-labs" / "tools" / "qemu.sh"
SRC = ROOT / "src"
OUT = ROOT / "out"
RESULTS = ROOT / "results"
RAW_DIR = RESULTS / "raw"

VARIANTS = [
    ("tval_1000", 1000, "OFF", "OFF", "TVAL (基线)", "1000 Hz"),
    ("cval_1000", 1000, "OFF", "ON",  "CVAL (改进)", "1000 Hz"),
    ("tval_500",   500, "ON",  "OFF", "TVAL (基线)", "500 Hz"),
    ("cval_500",   500, "ON",  "ON",  "CVAL (改进)", "500 Hz"),
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_all() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {}
    for name, hz, ctrl, cval, _, _ in VARIANTS:
        bdir = OUT / name
        bdir.mkdir(parents=True, exist_ok=True)
        for cmd in [
            ["cmake", "-S", str(SRC), "-B", str(bdir),
             f"-DCONTROL={ctrl}", f"-DUSE_CVAL={cval}"],
            ["cmake", "--build", str(bdir), "--parallel", "4"],
        ]:
            sp.run(cmd, stdout=sp.PIPE, stderr=sp.STDOUT, check=True)
        elf = bdir / "miniEuler.elf"
        raw_bin = bdir / "miniEuler.bin"
        size_out = sp.check_output(["aarch64-linux-gnu-size", str(elf)], text=True)
        readelf_h = sp.check_output(["aarch64-linux-gnu-readelf", "-hW", str(elf)], text=True)
        assert re.search(r"Entry point address:\s+0x40200000", readelf_h), readelf_h
        meta[name] = {
            "target_hz": hz,
            "control": ctrl,
            "use_cval": cval,
            "elf_sha256": sha256_file(elf),
            "bin_sha256": sha256_file(raw_bin),
            "bin_bytes": raw_bin.stat().st_size,
            "size_output": size_out.strip(),
        }
    return meta


def run_once(elf: Path) -> tuple[bytes, bytes]:
    data = bytearray()
    p = sp.Popen(
        ["bash", str(QEMU_SH), str(elf)],
        stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.PIPE,
    )
    deadline = time.monotonic() + 10.0
    try:
        while data.count(b"ticks=") < 10 or data.count(b"\n\r") < 17:
            if time.monotonic() > deadline:
                raise TimeoutError(f"Timed out waiting for 10 samples from {elf}: {data[-180:]!r}")
            if select.select([p.stdout], [], [], 0.2)[0]:
                buf = os.read(p.stdout.fileno(), 4096)
                if not buf:
                    raise RuntimeError(f"QEMU exited prematurely for {elf}")
                data.extend(buf)
    finally:
        p.terminate()
        try:
            _, err = p.communicate(timeout=5)
        except sp.TimeoutExpired:
            p.kill()
            _, err = p.communicate()
    return bytes(data), err


def parse_and_verify(raw: bytes, expected_hz: int) -> dict:
    s = raw.decode("utf-8", errors="replace").replace("\r", "")
    m = re.search(r"rate=(\d+) freq=(\d+)", s)
    assert m, f"Missing rate/freq header: {s!r}"
    hz, freq = map(int, m.groups())
    assert hz == expected_hz, f"Expected {expected_hz} Hz, got {hz} Hz"
    rows = [
        {"sample": int(r[0]), "cycles": int(r[1]), "ticks": int(r[2])}
        for r in re.findall(r"sample=(\d+) cycles=(\d+) ticks=(\d+)", s)
    ]
    assert [r["sample"] for r in rows] == list(range(1, 11)), rows
    assert all(
        b["cycles"] > a["cycles"] and b["ticks"] >= a["ticks"]
        for a, b in zip(rows, rows[1:])
    ), rows
    assert rows[-1]["ticks"] > rows[0]["ticks"] and rows[-1]["cycles"] >= freq // 2
    for r in rows:
        r["observed_hz"] = r["ticks"] * freq / r["cycles"]
    last = rows[-1]
    obs_hz = last["observed_hz"]
    err_pct = (obs_hz - hz) / hz * 100.0
    cycles_per_tick = last["cycles"] / last["ticks"]
    ideal_cycles = freq / hz
    excess_cycles = cycles_per_tick - ideal_cycles
    excess_us = excess_cycles / freq * 1e6
    return {
        "rate_hz": hz,
        "cntfrq_hz": freq,
        "final_cycles": last["cycles"],
        "final_ticks": last["ticks"],
        "observed_hz": obs_hz,
        "error_pct": err_pct,
        "cycles_per_tick": cycles_per_tick,
        "ideal_cycles_per_tick": ideal_cycles,
        "excess_cycles_per_tick": excess_cycles,
        "excess_us_per_tick": excess_us,
        "samples": rows,
    }


def summarize_variant(rounds: list[dict], target_hz: int, cntfrq: int) -> dict:
    obs = [r["observed_hz"] for r in rounds]
    ticks = [r["final_ticks"] for r in rounds]
    cycles = [r["final_cycles"] for r in rounds]
    cpt = [r["cycles_per_tick"] for r in rounds]
    mean_obs = statistics.mean(obs)
    sd_obs = statistics.stdev(obs) if len(obs) > 1 else 0.0
    mean_err_pct = (mean_obs - target_hz) / target_hz * 100.0
    mean_cpt = statistics.mean(cpt)
    ideal_cpt = cntfrq / target_hz
    excess_cpt = mean_cpt - ideal_cpt
    excess_us = excess_cpt / cntfrq * 1e6

    per_sample = []
    for idx in range(10):
        s_ticks = [r["samples"][idx]["ticks"] for r in rounds]
        s_cycles = [r["samples"][idx]["cycles"] for r in rounds]
        s_obs = [r["samples"][idx]["observed_hz"] for r in rounds]
        per_sample.append({
            "sample": idx + 1,
            "target_ms": (idx + 1) * 50,
            "ideal_ticks": int(target_hz * (idx + 1) * 0.05),
            "mean_ticks": statistics.mean(s_ticks),
            "sd_ticks": statistics.stdev(s_ticks) if len(s_ticks) > 1 else 0.0,
            "mean_cycles": statistics.mean(s_cycles),
            "mean_observed_hz": statistics.mean(s_obs),
            "sd_observed_hz": statistics.stdev(s_obs) if len(s_obs) > 1 else 0.0,
        })

    return {
        "n_rounds": len(rounds),
        "target_hz": target_hz,
        "cntfrq_hz": cntfrq,
        "mean_observed_hz": mean_obs,
        "sd_observed_hz": sd_obs,
        "median_observed_hz": statistics.median(obs),
        "min_observed_hz": min(obs),
        "max_observed_hz": max(obs),
        "range_observed_hz": max(obs) - min(obs),
        "mean_error_pct": mean_err_pct,
        "mean_abs_error_hz": abs(mean_obs - target_hz),
        "mean_final_ticks": statistics.mean(ticks),
        "sd_final_ticks": statistics.stdev(ticks) if len(ticks) > 1 else 0.0,
        "mean_final_cycles": statistics.mean(cycles),
        "ideal_cycles_per_tick": ideal_cpt,
        "mean_cycles_per_tick": mean_cpt,
        "mean_excess_cycles_per_tick": excess_cpt,
        "mean_excess_us_per_tick": excess_us,
        "per_sample": per_sample,
    }


def main():
    n_rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    os.environ["LC_ALL"] = "C"
    RESULTS.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    print(f"[1/3] Building 4 variants (TVAL/CVAL x 1000/500 Hz)...", flush=True)
    build_meta = build_all()

    # Check baseline parity against 03-qemu-labs/out/lab5{,c} if available
    parity = {}
    for vname, ref_lab in [("tval_1000", "lab5"), ("tval_500", "lab5c")]:
        ref_bin = REPO / "03-qemu-labs" / "out" / ref_lab / "miniEuler.bin"
        if ref_bin.exists():
            ref_sha = sha256_file(ref_bin)
            parity[vname] = {
                "ref_path": str(ref_bin.relative_to(REPO)),
                "ref_sha256": ref_sha,
                "var_sha256": build_meta[vname]["bin_sha256"],
                "exact_match": ref_sha == build_meta[vname]["bin_sha256"],
            }
            assert parity[vname]["exact_match"], f"Baseline parity mismatch for {vname}!"

    print(f"[2/3] Running N={n_rounds} interleaved rounds (ABAB order per round)...", flush=True)
    per_variant_rounds = {v[0]: [] for v in VARIANTS}
    csv_rows = []
    started_at = dt.datetime.now().isoformat(timespec="seconds")

    for r_idx in range(1, n_rounds + 1):
        load1, load5, load15 = os.getloadavg()
        line_parts = [f"Round {r_idx:2d}/{n_rounds} (load1={load1:.2f}):"]
        for name, hz, ctrl, cval, _, _ in VARIANTS:
            vdir = RAW_DIR / name
            vdir.mkdir(parents=True, exist_ok=True)
            t0 = time.monotonic()
            raw, _ = run_once(OUT / name / "miniEuler.elf")
            wall_s = time.monotonic() - t0
            uart_path = vdir / f"round_{r_idx:02d}.uart"
            uart_path.write_bytes(raw)
            parsed = parse_and_verify(raw, hz)
            parsed["round"] = r_idx
            parsed["wall_s"] = round(wall_s, 4)
            parsed["uart_path"] = str(uart_path.relative_to(REPO))
            per_variant_rounds[name].append(parsed)
            line_parts.append(f"{name}={parsed['observed_hz']:.2f}")
            csv_rows.append({
                "round": r_idx,
                "variant": name,
                "target_hz": hz,
                "use_cval": cval,
                "cntfrq_hz": parsed["cntfrq_hz"],
                "final_cycles": parsed["final_cycles"],
                "final_ticks": parsed["final_ticks"],
                "observed_hz": f"{parsed['observed_hz']:.4f}",
                "error_pct": f"{parsed['error_pct']:.4f}",
                "cycles_per_tick": f"{parsed['cycles_per_tick']:.2f}",
                "excess_us_per_tick": f"{parsed['excess_us_per_tick']:.2f}",
                "wall_s": f"{wall_s:.4f}",
                "uart_path": parsed["uart_path"],
            })
        print("  " + " | ".join(line_parts), flush=True)

    finished_at = dt.datetime.now().isoformat(timespec="seconds")

    # Write CSV
    csv_path = RESULTS / "rounds.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        writer.writeheader()
        writer.writerows(csv_rows)

    # Summarize
    qemu_ver = sp.check_output(["qemu-system-aarch64", "--version"], text=True).splitlines()[0]
    gcc_ver = sp.check_output(["aarch64-linux-gnu-gcc", "--version"], text=True).splitlines()[0]
    uname = sp.check_output(["uname", "-a"], text=True).strip()

    summary = {
        "started_at": started_at,
        "finished_at": finished_at,
        "n_rounds": n_rounds,
        "execution_order": "interleaved_per_round (tval_1000 -> cval_1000 -> tval_500 -> cval_500)",
        "fixed_conditions": {
            "qemu_version": qemu_ver,
            "gcc_version": gcc_ver,
            "host_uname": uname,
            "qemu_cmd": "qemu-system-aarch64 -machine virt,gic-version=3 -cpu cortex-a53 -smp 1 -m 256M -display none -serial stdio -monitor none -nic none",
            "sampling_method": "10 cumulative samples every 50 ms (CNTFRQ/20 = 3,125,000 cycles), total window ~0.5 s (31,250,000 cycles), identical unmodified main.c",
        },
        "baseline_parity": parity,
        "build_meta": build_meta,
        "variants": {},
        "rounds": per_variant_rounds,
    }
    for name, hz, *_ in VARIANTS:
        cntfrq = per_variant_rounds[name][0]["cntfrq_hz"]
        summary["variants"][name] = summarize_variant(per_variant_rounds[name], hz, cntfrq)

    summary_path = RESULTS / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n[3/3] Summary (N={} rounds):".format(n_rounds))
    print(f"{'Variant':<12} {'Target':>8} {'Mean (Hz)':>10} {'SD (Hz)':>9} {'Min~Max (Hz)':>18} {'Err (%)':>9} {'Excess (us/tick)':>17}")
    print("-" * 88)
    for name, hz, *_ in VARIANTS:
        st = summary["variants"][name]
        rng = f"{st['min_observed_hz']:.2f}~{st['max_observed_hz']:.2f}"
        print(
            f"{name:<12} {hz:>8d} {st['mean_observed_hz']:>10.2f} {st['sd_observed_hz']:>9.2f} "
            f"{rng:>18} {st['mean_error_pct']:>+8.2f}% {st['mean_excess_us_per_tick']:>+16.2f}"
        )


if __name__ == "__main__":
    main()
