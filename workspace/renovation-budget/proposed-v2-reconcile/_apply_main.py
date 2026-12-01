def fmt_dec(v: Decimal) -> str:
    return f"{v.quantize(Decimal('0.01'))}"


def parse_three(text: str, kind: str):
    if kind == "top_table":
        m = re.search(
            r"### [^\n]*预算[^\n]*\n+\|[^\n]+\|\n\|[^\n]+\|\n\|[ \t]*([0-9,]+(?:\.[0-9]+)?)[ \t]*\|[ \t]*([0-9,]+(?:\.[0-9]+)?)[ \t]*\|[ \t]*([0-9,]+(?:\.[0-9]+)?)[ \t]*\|",
            text,
        )
    elif kind == "master_total":
        m = re.search(
            r"\|[ \t]*—[ \t]*\|[ \t]*\*\*合计\*\*[^\n]*\|[ \t]*\*\*([0-9,]+(?:\.[0-9]+)?)\*\*[ \t]*\|[ \t]*\*\*([0-9,]+(?:\.[0-9]+)?)\*\*[ \t]*\|[ \t]*\*\*([0-9,]+(?:\.[0-9]+)?)\*\*",
            text,
        )
    elif kind == "purchase_total":
        m = re.search(
            r"\*\*合计[^\n]*\*\*[^\n]*\|[ \t]*\*\*([0-9,]+(?:\.[0-9]+)?)\*\*[ \t]*\|[ \t]*\*\*([0-9,]+(?:\.[0-9]+)?)\*\*",
            text,
        )
        if m:
            paid = Decimal(m.group(1).replace(",", ""))
            unpaid = Decimal(m.group(2).replace(",", ""))
            return paid + unpaid, paid, unpaid
        return None
    else:
        return None
    if not m:
        return None
    nums = [Decimal(x.replace(",", "")) for x in m.groups()[-3:]]
    return nums[0], nums[1], nums[2]


def check_links(original: str, result: str, spec: dict) -> list:
    errs = []
    allowed = set(spec.get("allowed_removed_links") or [])
    src = set(extract_links(original))
    dst = set(extract_links(result))
    for link in src - dst:
        if link not in allowed:
            errs.append(f"link removed: {link}")
    return errs


def check_amounts(result: str, spec: dict) -> list:
    errs = []
    kind = spec.get("amount_source") or "none"
    if kind in ("none", None):
        return errs
    parsed = parse_three(result, kind)
    if parsed is None:
        errs.append(f"cannot parse amounts ({kind})")
        return errs
    b, p, u = parsed
    if not money_eq(b, p + u):
        errs.append(f"budget!=paid+unpaid: {b} != {p}+{u}")
    for name, got, key in (("budget", b, "expected_budget"), ("paid", p, "expected_paid"), ("unpaid", u, "expected_unpaid")):
        exp = spec.get(key)
        if exp in (None, "n/a"):
            continue
        if not money_eq(got, Decimal(str(exp))):
            errs.append(f"{name} {got} != expected {exp}")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="装修预算对账补丁（自包含）。默认 --dry-run，须加 --apply 才会写入。")
    ap.add_argument("--vault", default=DATA["default_vault"], help="Obsidian vault 根目录")
    ap.add_argument("--backup-dir", default="", help="备份目录，默认为 ~/Documents/renovation-budget-backups/<timestamp>/")
    ap.add_argument("--apply", action="store_true", help="校验通过后真正写入；不加则只做 dry-run")
    ap.add_argument("--dry-run", action="store_true", help="只校验不写（默认）")
    args = ap.parse_args(argv)
    apply = bool(args.apply) and not args.dry_run

    vault = Path(args.vault).expanduser()
    if not vault.is_dir():
        print(f"ERROR: vault 不存在: {vault}", file=sys.stderr)
        return 2

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = Path(args.backup_dir).expanduser() if args.backup_dir else (
        Path.home() / "Documents" / "renovation-budget-backups" / f"2026-11-17-部分对账-{ts}"
    )

    print("POLICY:", DATA["policy"])
    print("vault:", vault)
    print("mode:", "APPLY" if apply else "DRY-RUN")
    print("files:", len(DATA["files"]))

    # 1) read live files and record signatures
    live = {}
    errors = []
    for spec in DATA["files"]:
        rel = spec["id"]
        path = vault / rel
        if not path.is_file():
            errors.append(f"{rel}: 文件不存在")
            continue
        try:
            text = read_text(path)
        except UnicodeDecodeError:
            errors.append(f"{rel}: 无法按 UTF-8 读取")
            continue
        sig = stat_sig(path)
        live[rel] = {"path": path, "text": text, "sig": sig, "spec": spec}

        if spec.get("bodyTruncated") or spec.get("require_live_longer_than_snapshot"):
            snap_chars = spec.get("snapshot_chars") or 0
            if snap_chars and len(text) <= snap_chars:
                errors.append(f"{rel}: 实况字数 {len(text)} 未长于截断快照 {snap_chars}，拒绝写入以免覆盖被截断")
        if spec.get("source_sha256"):
            if sha256_text(text) != spec["source_sha256"]:
                errors.append(f"{rel}: 实况 SHA256 与编稿快照不一致，拒绝写入以免覆盖并发修改")
        # never allow replacing a file with a truncated snapshot
        if spec.get("bodyTruncated") and spec.get("source_sha256"):
            errors.append(f"{rel}: 内部错误：截断文件不得带 source_sha256")

    if errors:
        print("PRECHECK FAILED (read):")
        for e in errors:
            print(" -", e)
        return 3

    # 2) simulate all replacements, no writes
    planned = {}
    already = []
    for rel, item in live.items():
        spec = item["spec"]
        text = item["text"]
        reps = spec["replacements"]
        if already_applied(text, reps):
            already.append(rel)
            planned[rel] = text
            print(f"ALREADY APPLIED: {rel}")
            continue
        out, errs = simulate(text, reps)
        if errs:
            errors.append(f"{rel}: " + "; ".join(errs))
            continue
        if spec.get("bodyTruncated") or spec.get("require_live_longer_than_snapshot"):
            if len(out) < len(text):
                errors.append(f"{rel}: 结果比原文更短，截断文件拒绝缩短")
        link_errs = check_links(text, out, spec)
        amt_errs = check_amounts(out, spec)
        if link_errs or amt_errs:
            errors.append(f"{rel}: " + "; ".join(link_errs + amt_errs))
            continue
        planned[rel] = out

    # 3) parent-child sums from expected (and parsed when possible)
    rollup = DATA.get("expected_rollups") or {}
    for name, spec_sum in rollup.items():
        b = Decimal(str(spec_sum["budget"]))
        p = Decimal(str(spec_sum["paid"]))
        u = Decimal(str(spec_sum["unpaid"]))
        if not money_eq(b, p + u):
            errors.append(f"rollup {name}: budget!=paid+unpaid")
        child_b = sum(Decimal(str(x)) for x in spec_sum.get("child_budgets") or [])
        child_p = sum(Decimal(str(x)) for x in spec_sum.get("child_paids") or [])
        child_u = sum(Decimal(str(x)) for x in spec_sum.get("child_unpaids") or [])
        if spec_sum.get("child_budgets") and not money_eq(b, child_b):
            errors.append(f"rollup {name}: parent budget {b} != children {child_b}")
        if spec_sum.get("child_paids") and not money_eq(p, child_p):
            errors.append(f"rollup {name}: parent paid {p} != children {child_p}")
        if spec_sum.get("child_unpaids") and not money_eq(u, child_u):
            errors.append(f"rollup {name}: parent unpaid {u} != children {child_u}")

    if errors:
        print("PRECHECK FAILED (simulate):")
        for e in errors:
            print(" -", e)
        return 4

    print("PRECHECK OK. planned writes:", len(planned) - len(already), "already:", len(already))
    for rel, item in live.items():
        print(f"  {rel}: {item['sig']['sha256'][:12]}… {item['sig']['size']} bytes")

    if not apply:
        print("Dry-run 完成，未写入。真正执行请加 --apply。")
        return 0

    backup_dir.mkdir(parents=True, exist_ok=True)
    print("backup_dir:", backup_dir)

    # 4) re-check signatures immediately before write
    for rel, item in live.items():
        now = stat_sig(item["path"])
        if now["sha256"] != item["sig"]["sha256"] or now["mtime_ns"] != item["sig"]["mtime_ns"]:
            print(f"ERROR: {rel} 在校验后、写入前发生变化，中止。", file=sys.stderr)
            return 5

    # 5) backup complete live files
    backups = {}
    try:
        for rel, item in live.items():
            dest = backup_dir / rel.replace("/", "__")
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item["path"], dest)
            backups[rel] = dest
            meta = dest.with_suffix(dest.suffix + ".meta.json")
            meta.write_text(json.dumps(item["sig"], ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as e:
        print(f"ERROR: 备份失败，未写入原文件: {e}", file=sys.stderr)
        return 6

    written = []
    try:
        for rel, item in live.items():
            if rel in already:
                continue
            write_text_atomic(item["path"], planned[rel])
            written.append(rel)
        # 6) post-verify
        post_errs = []
        for rel, item in live.items():
            result = read_text(item["path"])
            expected = planned[rel]
            if result != expected:
                post_errs.append(f"{rel}: 写入后内容与预期不一致")
                continue
            post_errs.extend(f"{rel}: {e}" for e in check_links(item["text"], result, item["spec"]))
            post_errs.extend(f"{rel}: {e}" for e in check_amounts(result, item["spec"]))
        if post_errs:
            raise RuntimeError("post-check failed: " + " | ".join(post_errs))
    except Exception as e:
        print(f"ERROR: 写入或校验失败，开始整批恢复: {e}", file=sys.stderr)
        restore_errs = []
        for rel, dest in backups.items():
            try:
                shutil.copy2(dest, live[rel]["path"])
            except Exception as re:
                restore_errs.append(f"{rel}: {re}")
        if restore_errs:
            print("RESTORE INCOMPLETE:", restore_errs, file=sys.stderr)
            return 8
        print("已从备份整批恢复，未留下部分写入。")
        return 7

    print("APPLY OK. written:", len(written), "backed up to", backup_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
