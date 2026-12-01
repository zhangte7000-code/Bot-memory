#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Box-only simulation of apply_mac_budget_patch.py. Does not touch the Mac vault."""
from __future__ import annotations

import importlib.util
import io
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPT = ROOT / "apply_mac_budget_patch.py"
SNAP = Path("/workspace/renovation-budget/snapshots")
PREV = ROOT / "preview"

PAD = (
    "\n\n<!-- BOX-SIM-ONLY remainder padding. "
    "On Mac the live file is the complete original; "
    "this padding only makes the box stand-in longer than the 19995-char truncated snapshot. -->\n"
    + ("（未读取的后续原文占位）\n" * 30)
)


def load_mod():
    spec = importlib.util.spec_from_file_location("apply_mac_budget_patch", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_vault(dest: Path, files: list) -> None:
    for spec in files:
        rel = spec["id"]
        src = SNAP / rel.replace("/", "__")
        if not src.is_file():
            raise FileNotFoundError(src)
        text = src.read_text(encoding="utf-8")
        if spec.get("bodyTruncated") or spec.get("require_live_longer_than_snapshot"):
            if len(text) <= (spec.get("snapshot_chars") or 0):
                text = text + PAD
            if len(text) <= (spec.get("snapshot_chars") or 0):
                raise RuntimeError(f"pad failed for {rel}: {len(text)}")
        path = dest / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def run_main(mod, argv) -> tuple[int, str]:
    buf = io.StringIO()
    old_out, old_err = sys.stdout, sys.stderr
    try:
        sys.stdout = sys.stderr = buf
        rc = mod.main(argv)
    finally:
        sys.stdout, sys.stderr = old_out, old_err
    return rc, buf.getvalue()


def main() -> int:
    errors = []
    r = subprocess.run(
        [sys.executable, str(SCRIPT), "--vault", "/tmp/not-tony-vault", "--dry-run"],
        capture_output=True, text=True,
    )
    if r.returncode != 2 or "拒绝执行" not in (r.stderr + r.stdout):
        errors.append(
            f"wrong-vault not rejected: rc={r.returncode} out={r.stdout!r} err={r.stderr!r}"
        )
    else:
        print("OK: non-Tony --vault rejected")

    mod = load_mod()
    with tempfile.TemporaryDirectory(prefix="budget-v3-sim-") as td:
        td = Path(td)
        vault = td / "vault"
        backup = td / "backup"
        vault.mkdir()
        build_vault(vault, mod.DATA["files"])
        originals = {
            spec["id"]: (vault / spec["id"]).read_text(encoding="utf-8")
            for spec in mod.DATA["files"]
        }

        # monkeypatch only inside this process; the file on disk still hardcodes Tony
        mod.FIXED_VAULT = str(vault)

        rc, out = run_main(mod, ["--vault", str(vault), "--dry-run"])
        print("DRY-RUN rc", rc)
        print(out)
        if rc != 0:
            errors.append(f"dry-run failed: {rc}")
        for rel, text in originals.items():
            if (vault / rel).read_text(encoding="utf-8") != text:
                errors.append(f"dry-run mutated {rel}")

        # concurrency: flip mtime on first re-check after initial reads
        calls = {"n": 0}
        real_stat = mod.stat_sig

        def flaky_stat(path):
            sig = real_stat(path)
            calls["n"] += 1
            if calls["n"] == len(mod.DATA["files"]) + 1:
                sig = dict(sig)
                sig["mtime_ns"] = sig["mtime_ns"] + 1
            return sig

        mod.stat_sig = flaky_stat
        rc, out = run_main(mod, ["--vault", str(vault), "--apply", "--backup-dir", str(backup / "conc")])
        print("CONCURRENCY rc", rc)
        print(out)
        if rc != 5:
            errors.append(f"concurrency did not abort with 5: {rc} {out}")
        for rel, text in originals.items():
            if (vault / rel).read_text(encoding="utf-8") != text:
                errors.append(f"concurrency mutated {rel}")
        mod.stat_sig = real_stat

        # rollback: fail mid-write, originals must be restored
        real_write = mod.write_text_atomic
        written = {"n": 0}

        def fail_write(path, text):
            written["n"] += 1
            if written["n"] >= 3:
                raise RuntimeError("injected write failure")
            return real_write(path, text)

        mod.write_text_atomic = fail_write
        rc, out = run_main(mod, ["--vault", str(vault), "--apply", "--backup-dir", str(backup / "rollback")])
        print("ROLLBACK rc", rc)
        print(out)
        if rc != 7:
            errors.append(f"rollback did not return 7: {rc} {out}")
        if "整批恢复" not in out:
            errors.append("rollback message missing")
        for rel, text in originals.items():
            if (vault / rel).read_text(encoding="utf-8") != text:
                errors.append(f"rollback did not restore {rel}")
        mod.write_text_atomic = real_write

        # successful apply
        rc, out = run_main(mod, ["--vault", str(vault), "--apply", "--backup-dir", str(backup / "apply")])
        print("APPLY rc", rc)
        print(out)
        if rc != 0:
            errors.append(f"apply failed: {rc} {out}")
        else:
            for spec in mod.DATA["files"]:
                rel = spec["id"]
                got = (vault / rel).read_text(encoding="utf-8")
                if spec.get("bodyTruncated"):
                    if PAD.strip() not in got:
                        errors.append("预算变化 pad missing after apply")
                    if len(got) < len(originals[rel]):
                        errors.append("预算变化 shortened")
                    src = originals[rel]
                    out_text, errs = mod.simulate(src, spec["replacements"])
                    if errs:
                        errors.append(f"预算变化 resim {errs}")
                    elif got != out_text:
                        errors.append("预算变化 applied text != simulate(padded)")
                    bak = list((backup / "apply").glob("*04-预算变化.md"))
                    if not bak:
                        errors.append("预算变化 backup missing")
                    else:
                        bak_text = bak[0].read_text(encoding="utf-8")
                        if bak_text != originals[rel]:
                            errors.append("预算变化 backup is not the complete live original")
                        if len(bak_text) <= (spec.get("snapshot_chars") or 0):
                            errors.append("预算变化 backup is truncated")
                else:
                    preview = PREV / Path(rel).name
                    exp = preview.read_text(encoding="utf-8")
                    if got != exp:
                        errors.append(f"{rel}: applied != preview (got {len(got)} exp {len(exp)})")
                    if spec.get("result_sha256") and mod.sha256_text(got) != spec["result_sha256"]:
                        errors.append(f"{rel}: result sha mismatch")

        after = {
            spec["id"]: (vault / spec["id"]).read_text(encoding="utf-8")
            for spec in mod.DATA["files"]
        }
        rc, out = run_main(mod, ["--vault", str(vault), "--apply", "--backup-dir", str(backup / "second")])
        print("SECOND APPLY rc", rc)
        print(out)
        if rc != 0:
            errors.append(f"second apply failed: {rc} {out}")
        for rel, text in after.items():
            if (vault / rel).read_text(encoding="utf-8") != text:
                errors.append(f"second apply mutated {rel}")

    if errors:
        print("SIM FAILED:")
        for e in errors:
            print(" -", e)
        return 1
    print("BOX SIMULATION OK")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        traceback.print_exc()
        sys.exit(9)
