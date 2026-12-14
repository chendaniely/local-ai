# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Memory, sampled to a CSV (Phase 2a, Task 43; Tasks 44, 45 and 47 sample with it too). Each row holds the time,
MemAvailable, MemFree and Cached, and each engine's RssAnon and nvidia-smi's figure for it. On the Spark, from the
repo's root, writing outside the repo:

    mkdir -p ~/samples && uv run --no-project stack/measure/sample_memory.py --out ~/samples/pagecache.csv --seconds 300

- `time` is the wall clock, to the millisecond, to line up with the journals; `t` is seconds since the first sample.
  MemAvailable, MemFree and Cached are /proc/meminfo's, in GiB.
- An engine is a process of the spark account named llama-server or whisper-server, keyed by its --alias, or by
  `<name>:<port>` without one. Its `<key> RssAnon` is /proc/<pid>/status's, in GiB. Its `<key> nvidia-smi` is
  nvidia-smi's used memory for that pid, in MiB as it gives it, blank where it gives none ([N/A], or no line for it,
  or no nvidia-smi).
- --hz samples a second (10 by default, at most 100), for --seconds, or until Ctrl-C. It reads, then sleeps until the
  next sample is due; a slow read makes that row late, never two rows at once.
- Each row is written and flushed as it is taken, so Ctrl-C (exit 130) or a crash keeps every row before it. An engine
  that loads mid-run adds its two columns: the file is rewritten whole with the wider header, the rows before it blank
  there, and so is a row after an engine leaves.
- --out is refused inside the repo, since samples hold the box's figures, and refused if it exists or its folder
  doesn't (exit 2).

Standard library only (PEP 723, no dependencies). spark/tests/test_sample_memory.py loads it from this path."""

import argparse
import csv
import os
import pwd
import subprocess
import sys
import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

PROC = Path("/proc")
REPO = Path(__file__).resolve().parents[2]
KIB_PER_GIB = 1024 * 1024
ENGINES = ("llama-server", "whisper-server")
ACCOUNT = "spark"  # the account llama-swap runs the engines as
NVIDIA_SMI = ["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"]
FIXED = ["time", "t", "MemAvailable", "MemFree", "Cached"]
HZ, MAX_HZ = 10.0, 100.0
EXIT_DONE, EXIT_REFUSED, EXIT_CTRL_C = 0, 2, 130


def nvidia_smi() -> str:
    """nvidia-smi's compute apps, pid and used memory, or "" when it is missing, fails or takes over 2 s."""
    try:
        return subprocess.run(NVIDIA_SMI, capture_output=True, text=True, timeout=2, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def spark_uid() -> int:
    return pwd.getpwnam(ACCOUNT).pw_uid


def _meminfo(proc: Path) -> dict[str, float]:
    fields = {}
    for line in (proc / "meminfo").read_text().splitlines():
        name, _, value = line.partition(":")
        if name in ("MemAvailable", "MemFree", "Cached"):
            fields[name] = int(value.split()[0]) / KIB_PER_GIB
    return {name: fields[name] for name in ("MemAvailable", "MemFree", "Cached")}


def _used_mib(text: str) -> dict[int, str]:
    """nvidia-smi's "pid, used" lines as {pid: used}, blank where the figure isn't a number."""
    used = {}
    for line in text.splitlines():
        pid, _, value = (part.strip() for part in line.partition(","))
        if pid.isdigit():
            used[int(pid)] = value if value.replace(".", "", 1).isdigit() else ""
    return used


def _option(argv: list[str], name: str) -> str | None:
    for i, arg in enumerate(argv[:-1]):
        if arg == name:
            return argv[i + 1]
    return None


def _engine(path: Path, uid: int | None) -> tuple[str, float] | None:
    """(its key, its RssAnon in GiB), or None for a process that isn't one of the account's engines, or has gone."""
    try:
        comm = (path / "comm").read_text().strip()
        if comm not in ENGINES:
            return None
        status = (path / "status").read_text().splitlines()
        argv = [a.decode() for a in (path / "cmdline").read_bytes().split(b"\0") if a]
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        return None
    fields = {name: value.split() for name, _, value in (line.partition(":") for line in status)}
    if uid is not None and int(fields["Uid"][0]) != uid:
        return None
    rss = int(fields["RssAnon"][0]) / KIB_PER_GIB if "RssAnon" in fields else 0.0
    key = _option(argv, "--alias") or f"{comm}:{_option(argv, '--port')}"
    return key, rss


def row(proc: Path, nvidia: Callable[[], str], *, uid: int | None = None) -> dict:
    """One sample: MemAvailable, MemFree and Cached in GiB, then each engine's `<key> RssAnon` (GiB) and
    `<key> nvidia-smi` (MiB, blank where nvidia-smi gives none), in pid order. `uid` keeps the engines to that
    account's; None takes any."""
    sample: dict = _meminfo(proc)
    engines = sorted(int(p.name) for p in proc.iterdir() if p.name.isdigit())
    used = None
    for pid in engines:
        found = _engine(proc / str(pid), uid)
        if found is None:
            continue
        if used is None:
            used = _used_mib(nvidia())
        key, rss = found
        sample[f"{key} RssAnon"] = rss
        sample[f"{key} nvidia-smi"] = used.get(pid, "")
    return sample


class Writer:
    """The CSV, a row at a time, flushed. A new column rewrites the file whole with the wider header."""

    def __init__(self, path: Path):
        self.path, self.columns = path, list(FIXED)
        self.file = path.open("x", newline="")
        self._writer().writeheader()
        self.rows = 0

    def _writer(self) -> csv.DictWriter:
        return csv.DictWriter(self.file, fieldnames=self.columns, restval="")

    def write(self, values: dict) -> None:
        new = [k for k in values if k not in self.columns]
        if new:
            self.file.close()
            with self.path.open(newline="") as f:
                old = list(csv.DictReader(f))
            self.columns += new
            part = self.path.with_name(self.path.name + ".part")
            with part.open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=self.columns, restval="")
                writer.writeheader()
                writer.writerows(old)
            os.replace(part, self.path)
            self.file = self.path.open("a", newline="")
        self._writer().writerow(values)
        self.file.flush()
        self.rows += 1

    def close(self) -> None:
        self.file.close()


def _cell(value) -> str:
    return f"{value:.3f}" if isinstance(value, float) else str(value)


def _positive(limit: float | None):
    def parse(text: str) -> float:
        try:
            value = float(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"{text!r} isn't a number") from None
        if not value > 0 or (limit is not None and value > limit):
            raise argparse.ArgumentTypeError(f"{text} must be above 0" + (f" and at most {limit:g}" if limit else ""))
        return value
    return parse


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sample_memory.py", description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", required=True, type=Path, metavar="CSV",
                        help="the file to write, outside the repo; it mustn't exist yet")
    parser.add_argument("--hz", type=_positive(MAX_HZ), default=HZ, help=f"samples a second (default {HZ:g})")
    parser.add_argument("--seconds", type=_positive(None), help="how long to sample (default: until Ctrl-C)")
    return parser


def _refusal(out: Path) -> str | None:
    where = out.expanduser().resolve()
    if where.is_relative_to(REPO):
        return f"{out} is inside the repo, {REPO}, and samples hold the box's figures: write them outside it."
    if where.exists():
        return f"{out} already exists: give a new file, so an earlier run's samples stay."
    if not where.parent.is_dir():
        return f"there's no folder {where.parent}: make it first (mkdir -p)."
    return None


def main(argv: list[str] | None = None, *, proc: Path | None = None, nvidia: Callable[[], str] | None = None,
         clock: Callable[[], float] = time.monotonic, sleep: Callable[[float], None] = time.sleep,
         uid: int | None = None, wall: Callable[[], str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if (why := _refusal(args.out)) is not None:
        print(f"sample_memory: {why} Nothing written.", file=sys.stderr)
        return EXIT_REFUSED
    proc = PROC if proc is None else proc
    nvidia = nvidia_smi if nvidia is None else nvidia
    uid = spark_uid() if uid is None else uid
    wall = wall or (lambda: datetime.now().strftime("%H:%M:%S.%f")[:-3])
    total = None if args.seconds is None else round(args.seconds * args.hz)
    out = args.out.expanduser().resolve()
    writer = Writer(out)
    until = f"for {args.seconds:g} s" if args.seconds else "until Ctrl-C"
    print(f"sample_memory: {args.hz:g} a second to {out}, {until}.", flush=True)
    start, n = clock(), 0
    try:
        while total is None or n < total:
            values = {"time": wall(), "t": f"{n / args.hz:.3f}"}
            values.update({k: _cell(v) for k, v in row(proc, nvidia, uid=uid).items()})
            writer.write(values)
            n += 1
            if total is None or n < total:
                sleep(max(0.0, start + n / args.hz - clock()))
    except KeyboardInterrupt:
        writer.close()
        print(f"sample_memory: stopped by Ctrl-C; {writer.rows} rows in {out}.", flush=True)
        return EXIT_CTRL_C
    writer.close()
    print(f"sample_memory: {writer.rows} rows in {out}.", flush=True)
    return EXIT_DONE


if __name__ == "__main__":
    sys.exit(main())
