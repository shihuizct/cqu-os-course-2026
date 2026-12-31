#!/usr/bin/env python3
"""S11 对照：baseline（相对 TVAL 重装） vs absolute（绝对 CVAL 重装）。
同一 QEMU/CPU/采样方法，1000 Hz 与 500 Hz 各运行 ROUNDS 轮，每轮取第 10 个累计采样。"""
import os, re, select, subprocess as sp, sys, time, pathlib

HOME = pathlib.Path.home()
LAB = HOME / "os-course/03-qemu-labs"
EXT = HOME / "os-course/03-qemu-labs-ext"
SRC = {
    "baseline": LAB / "lab5/src",
    "absolute": EXT / "lab5-abs/src",
}
OUT = EXT / "s11-out"
SAVE = EXT / "s11-results"
ROUNDS = int(os.environ.get("ROUNDS", "3"))


def build(name, ctrl, odir):
    flags = ["-DCONTROL=ON"] if ctrl else []
    sp.run(["cmake", "-S", str(SRC[name]), "-B", str(odir), *flags],
           check=True, stdout=sp.DEVNULL, stderr=sp.STDOUT)
    sp.run(["cmake", "--build", str(odir), "--parallel", "4"],
           check=True, stdout=sp.DEVNULL, stderr=sp.STDOUT)


def run_once(elf, raw_path):
    p = sp.Popen(["bash", "tools/qemu.sh", str(elf)], cwd=LAB, stdin=sp.PIPE,
                 stdout=sp.PIPE, stderr=sp.DEVNULL)
    data = bytearray()
    end = time.monotonic() + 20
    try:
        while b"sample=10" not in data and time.monotonic() < end:
            if select.select([p.stdout], [], [], 0.2)[0]:
                b = os.read(p.stdout.fileno(), 4096)
                if not b:
                    break
                data.extend(b)
        time.sleep(0.3)
        while select.select([p.stdout], [], [], 0.05)[0]:
            b = os.read(p.stdout.fileno(), 4096)
            if not b:
                break
            data.extend(b)
    finally:
        p.terminate()
        try:
            p.wait(timeout=5)
        except Exception:
            p.kill()
    raw_path.write_bytes(bytes(data))
    return bytes(data)


def parse(raw):
    s = raw.decode(errors="replace").replace("\r", "")
    hz = int(re.search(r"rate=(\d+)", s)[1])
    freq = int(re.search(r"freq=(\d+)", s)[1])
    rows = [tuple(map(int, r)) for r in re.findall(r"sample=(\d+) cycles=(\d+) ticks=(\d+)", s)]
    c, t = rows[-1][1], rows[-1][2]
    return hz, freq, c, t, t * freq / c


def main():
    OUT.mkdir(exist_ok=True)
    SAVE.mkdir(exist_ok=True)
    print(f"S11 tick compare: same QEMU/CPU/sampling, {ROUNDS} rounds each")
    print(f"{'version':<9} {'target':>7}  {'cycles':>9} {'ticks':>5}  {'observed':>10}  {'error':>7}")
    lines = []
    for name in ("baseline", "absolute"):
        for ctrl in (False, True):
            odir = OUT / f"{name}-{500 if ctrl else 1000}"
            build(name, ctrl, odir)
            elf = odir / "miniEuler.elf"
            obs_list = []
            for r in range(1, ROUNDS + 1):
                raw = run_once(elf, SAVE / f"{name}-{500 if ctrl else 1000}-r{r}.uart")
                hz, freq, c, t, obs = parse(raw)
                obs_list.append(obs)
                line = (f"{name:<9} {hz:>4d} Hz  {c:9d} {t:5d}  {obs:10.2f}  "
                        f"{(obs - hz) / hz * 100:+6.2f}%")
                print(line)
                lines.append(line)
            avg = sum(obs_list) / len(obs_list)
            sm = f"  -> {name} {hz} Hz mean of {ROUNDS} runs: {avg:.2f} ticks/s ({(avg-hz)/hz*100:+.2f}%)"
            print(sm)
            lines.append(sm)
    (SAVE / "s11_summary.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
