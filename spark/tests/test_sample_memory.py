"""Task 43: the memory sampler, stack/measure/sample_memory.py, loaded from its path. Every reading here is a stand-in's:
a stand-in /proc with its meminfo and its engines' status, comm and cmdline, a stand-in nvidia-smi's text, and a clock
that moves only when the sampler sleeps. No test reads the box: the fixture swaps the script's own /proc and nvidia-smi
for ones that fail the test if reached."""

import csv
import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "stack" / "measure" / "sample_memory.py"
SPARK_UID = 996  # the spark account's uid on the box; any number does here
GIB_KB = 1024 * 1024


@pytest.fixture
def sm(monkeypatch):
    spec = importlib.util.spec_from_file_location("sample_memory", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "sample_memory", module)
    spec.loader.exec_module(module)

    def the_box(*args, **kwargs):
        raise AssertionError("a test reached the sampler's own nvidia-smi or account lookup, which read the box")

    monkeypatch.setattr(module, "nvidia_smi", the_box)
    monkeypatch.setattr(module, "spark_uid", the_box)
    monkeypatch.setattr(module, "PROC", Path("/nonexistent-proc-for-tests"))
    return module


class Proc:
    """A stand-in /proc: meminfo, and processes each with comm, status and cmdline."""

    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=True)
        self.meminfo(available=80.0, free=10.0, cached=40.0)

    def meminfo(self, *, available, free, cached):
        (self.root / "meminfo").write_text(
            f"MemTotal:       127533356 kB\nMemFree:        {int(free * GIB_KB)} kB\n"
            f"MemAvailable:   {int(available * GIB_KB)} kB\nBuffers:          123456 kB\n"
            f"Cached:         {int(cached * GIB_KB)} kB\nSwapCached:            0 kB\n")

    def process(self, pid, comm, argv, *, uid=SPARK_UID, rss_anon_kb=1024):
        d = self.root / str(pid)
        d.mkdir()
        (d / "comm").write_text(comm + "\n")
        (d / "cmdline").write_bytes(b"\0".join(a.encode() for a in argv) + b"\0")
        (d / "status").write_text(f"Name:\t{comm}\nUid:\t{uid}\t{uid}\t{uid}\t{uid}\n"
                                  f"RssAnon:\t{rss_anon_kb:>10} kB\nRssFile:\t     2048 kB\n")
        return d


def coder_argv():
    return ["/opt/local-ai/bin/llama.cpp/b11146/llama-server", "--host", "127.0.0.1", "--port", "805",
            "--alias", "qwen3.8-27b", "-m", "/x.gguf"]


def test_a_row_holds_each_field(sm, tmp_path):
    proc = Proc(tmp_path / "proc")
    proc.meminfo(available=78.5, free=9.25, cached=46.0)
    proc.process(101, "llama-server", coder_argv(), rss_anon_kb=2 * GIB_KB)
    proc.process(202, "whisper-server", ["/opt/whisper-server", "--port", "807", "-m", "/w.bin"], rss_anon_kb=GIB_KB // 2)
    proc.process(303, "bash", ["bash"])  # not an engine
    proc.process(404, "llama-server", ["/x/llama-server", "--alias", "someone-elses"], uid=1000)  # not spark's
    (tmp_path / "proc" / "self").mkdir()  # not a pid

    row = sm.row(tmp_path / "proc", lambda: "101, 28348\n202, 1953\n", uid=SPARK_UID)

    assert row == {"MemAvailable": 78.5, "MemFree": 9.25, "Cached": 46.0,
                   "qwen3.8-27b RssAnon": 2.0, "qwen3.8-27b nvidia-smi": "28348",
                   "whisper-server:807 RssAnon": 0.5, "whisper-server:807 nvidia-smi": "1953"}


def test_nvidia_na_is_blank(sm, tmp_path):
    proc = Proc(tmp_path / "proc")
    proc.process(101, "llama-server", coder_argv())
    proc.process(202, "llama-server", ["/x/llama-server", "--alias", "qwen3.6-35b-a3b"])
    proc.process(303, "llama-server", ["/x/llama-server", "--alias", "qwen3-embedding-0.6b"])
    row = sm.row(tmp_path / "proc", lambda: "101, [N/A]\n202, [Not Supported]\n", uid=SPARK_UID)
    assert row["qwen3.8-27b nvidia-smi"] == ""
    assert row["qwen3.6-35b-a3b nvidia-smi"] == ""
    assert row["qwen3-embedding-0.6b nvidia-smi"] == ""  # nvidia-smi didn't list it at all
    # nvidia-smi missing or failing gives every engine a blank, never a stopped run.
    assert sm.row(tmp_path / "proc", lambda: "", uid=SPARK_UID)["qwen3.8-27b nvidia-smi"] == ""


def test_an_engine_gone_mid_read_is_skipped(sm, tmp_path):
    proc = Proc(tmp_path / "proc")
    proc.process(101, "llama-server", coder_argv())
    gone = proc.process(202, "llama-server", ["/x/llama-server", "--alias", "qwen3.6-35b-a3b"])
    (gone / "status").unlink()  # it exited between reading its comm and its status
    assert [k for k in sm.row(tmp_path / "proc", lambda: "", uid=SPARK_UID) if k.endswith("RssAnon")] == [
        "qwen3.8-27b RssAnon"]


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        assert seconds >= 0
        self.now += seconds


def run(sm, tmp_path, *argv, proc=None, nvidia=lambda: "", clock=None):
    clock = clock or Clock()
    proc = proc or Proc(tmp_path / "proc")
    return sm.main(list(argv), proc=proc.root, nvidia=nvidia, clock=clock, sleep=clock.sleep, uid=SPARK_UID,
                   wall=lambda: "12:00:00.000")


def read_csv(path):
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def test_it_samples_ten_times_a_second(sm, tmp_path, capsys):
    out = tmp_path / "s.csv"
    assert run(sm, tmp_path, "--out", str(out), "--seconds", "3") == 0
    header, rows = read_csv(out)
    assert header == ["time", "t", "MemAvailable", "MemFree", "Cached"]  # no engine in this stand-in /proc
    assert len(rows) == 30  # ten rows per simulated second
    assert [float(r["t"]) for r in rows[:3]] == [0.0, 0.1, 0.2] and float(rows[-1]["t"]) == pytest.approx(2.9)
    assert "30 rows" in capsys.readouterr().out
    # --hz changes the rate.
    out2 = tmp_path / "s2.csv"
    assert run(sm, tmp_path / "b", "--out", str(out2), "--seconds", "2", "--hz", "4") == 0
    assert len(read_csv(out2)[1]) == 8


def test_an_engine_that_loads_or_leaves_mid_run_keeps_the_file_whole(sm, tmp_path):
    # The coder loads after the fifth sample and leaves after the eighth: its columns join the header, rows before it
    # blank there, and the file stays one CSV with one header, every row kept.
    proc = Proc(tmp_path / "proc")
    proc.process(202, "llama-server", ["/x/llama-server", "--alias", "qwen3.6-35b-a3b"], rss_anon_kb=GIB_KB)
    clock = Clock()
    sleeps = []

    def sleep(seconds):
        clock.sleep(seconds)
        sleeps.append(seconds)
        if len(sleeps) == 5:
            proc.process(101, "llama-server", coder_argv(), rss_anon_kb=3 * GIB_KB)
        if len(sleeps) == 8:
            for f in (proc.root / "101").iterdir():
                f.unlink()
            (proc.root / "101").rmdir()

    out = tmp_path / "s.csv"
    assert sm.main(["--out", str(out), "--seconds", "1"], proc=proc.root, nvidia=lambda: "", clock=clock, sleep=sleep,
                   uid=SPARK_UID, wall=lambda: "12:00:00.000") == 0
    header, rows = read_csv(out)
    assert out.read_text().count("time,t,") == 1 and len(rows) == 10
    assert header == ["time", "t", "MemAvailable", "MemFree", "Cached", "qwen3.6-35b-a3b RssAnon",
                      "qwen3.6-35b-a3b nvidia-smi", "qwen3.8-27b RssAnon", "qwen3.8-27b nvidia-smi"]
    assert [r["qwen3.8-27b RssAnon"] for r in rows] == [""] * 5 + ["3.000"] * 3 + [""] * 2
    assert all(r["qwen3.6-35b-a3b RssAnon"] == "1.000" for r in rows)


@pytest.mark.parametrize("where", ["the repo's root", "a folder in the repo"])
def test_it_refuses_to_write_inside_the_repo(sm, tmp_path, capsys, where):
    out = ROOT / "samples.csv" if where == "the repo's root" else ROOT / "stack" / "measure" / "samples.csv"
    assert run(sm, tmp_path, "--out", str(out), "--seconds", "1") == 2
    assert not out.exists()
    assert "inside the repo" in capsys.readouterr().err


def test_it_refuses_a_file_that_exists_or_a_folder_that_doesnt(sm, tmp_path, capsys):
    out = tmp_path / "kept.csv"
    out.write_text("an earlier run\n")
    assert run(sm, tmp_path, "--out", str(out), "--seconds", "1") == 2
    assert out.read_text() == "an earlier run\n"
    assert "already exists" in capsys.readouterr().err
    assert run(sm, tmp_path, "--out", str(tmp_path / "no-such-folder" / "s.csv"), "--seconds", "1") == 2
    assert "no folder" in capsys.readouterr().err


@pytest.mark.parametrize("argv", [["--hz", "0"], ["--hz", "101"], ["--seconds", "0"], ["--seconds", "-1"]])
def test_it_refuses_a_rate_or_a_length_it_cant_keep(sm, tmp_path, argv):
    out = tmp_path / "s.csv"
    with pytest.raises(SystemExit) as stop:
        run(sm, tmp_path, "--out", str(out), *argv)
    assert stop.value.code == 2 and not out.exists()


def test_ctrl_c_keeps_every_row_written(sm, tmp_path, capsys):
    clock = Clock()
    taken = []

    def sleep(seconds):
        clock.sleep(seconds)
        taken.append(seconds)
        if len(taken) == 7:
            raise KeyboardInterrupt

    out = tmp_path / "s.csv"
    proc = Proc(tmp_path / "proc")
    assert sm.main(["--out", str(out)], proc=proc.root, nvidia=lambda: "", clock=clock, sleep=sleep, uid=SPARK_UID,
                   wall=lambda: "12:00:00.000") == 130
    assert len(read_csv(out)[1]) == 7
    assert "7 rows" in capsys.readouterr().out


def test_the_real_nvidia_smi_query_reads_pid_and_memory(sm):
    # What main runs by default: pid and used memory, no header, no units, so the parser reads "pid, value" lines.
    assert sm.NVIDIA_SMI == ["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"]
