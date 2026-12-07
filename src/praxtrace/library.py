"""Host-local question, answer, evidence and learning archive."""

import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path

from .case_records import (
    IDENTIFIER, build_index, digest, local_path, now, read_json, render_index,
    search, validate_case, write_json,
)
from .execution_record import check_record


@contextmanager
def writer(root):
    directory = local_path(root, ".local/praxtrace-library", exists=False)
    directory.mkdir(parents=True, exist_ok=True)
    lock = directory / "writing"
    try:
        lock.mkdir()
    except FileExistsError as exc:
        raise ValueError("Archive busy. After an interrupted writer, verify it stopped before removing " + str(lock)) from exc
    try:
        yield directory
    finally:
        lock.rmdir()


def save_once(path, content):
    from tempfile import NamedTemporaryFile
    import os

    if path.exists():
        if path.read_bytes() != content:
            raise ValueError(f"Different content already exists: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(content)
            stream.close()
            os.link(temporary, path)
        finally:
            stream.close()
            temporary.unlink(missing_ok=True)


def refresh(root, directory, extra=()):
    config = directory / "roots.json"
    scans = read_json(config) if config.exists() else []
    for value in extra:
        folder = local_path(root, value, exists=False)
        if not folder.is_dir() or ".local" in folder.relative_to(root).parts:
            raise ValueError(f"Choose a visible case directory: {value}")
        name = folder.relative_to(root).as_posix()
        if not any(folder.is_relative_to(root / previous) for previous in scans):
            scans.append(name)
    scans = [s for s in scans if not any(s != other and (root / s).is_relative_to(root / other) for other in scans)]
    if not scans:
        raise ValueError("Supply --scan for the initial catalog or begin a question")
    available = [s for s in scans if local_path(root, s, exists=False).is_dir()]
    index = build_index(root, available)
    index["issues"].extend({"path": s, "error": "registered scan root missing"}
                           for s in scans if s not in available)
    write_json(config, scans)
    corrections = {}
    decisions = {}
    for entry in index["entries"]:
        for relation in entry.get("relations") or []:
            if isinstance(relation, dict) and relation.get("kind") == "correction":
                corrections.setdefault(str(relation.get("case_id")), []).append(entry["case_id"])
            if isinstance(relation, dict) and relation.get("kind") == "decision":
                decisions.setdefault(str(relation.get("case_id")), []).append(entry["case_id"])
    queue = []
    for entry in index["entries"]:
        cid = entry["case_id"]
        reasons = []
        if not entry["valid"]:
            reasons.append("repair references or review changed evidence")
        entry["decisions"] = decisions.get(cid, [])
        if cid in corrections:
            entry["corrections"] = corrections[cid]
            reasons.append("read correction " + ", ".join(corrections[cid]))
        if any(isinstance(run, dict) and run.get("status") == "in_progress"
               for run in entry.get("runs") or []):
            reasons.append("unfinished")
        if not any(isinstance(a, dict) and a.get("kind") == "final_answer"
                   for a in entry.get("artifacts") or []):
            reasons.append("full answer unconfirmed")
        if any(c["status"] != "supported" for c in entry.get("candidates", [])):
            reasons.append("unresolved claims")
        if not entry.get("claim_review") and not entry.get("review_not_applicable"):
            reasons.append("review missing")
        if reasons:
            queue.append({"case": cid, "reasons": reasons})
        entry["review_reasons"] = reasons
    index["attention"] = queue
    page = directory / "index.md"
    body = render_index(index, root, page) + "\n## Review queue\n\n"
    for issue in index["issues"]:
        body += "- " + str(issue.get("path", issue.get("case_id", ""))) + " — " + issue["error"] + "\n"
    for item in queue:
        body += "- " + item["case"] + " — " + ", ".join(item["reasons"]) + "\n"
    write_json(directory / "index.json", index)
    staging = page.with_suffix(".md.pending")
    staging.write_text(body, encoding="utf-8")
    staging.replace(page)
    return index


def begin(root, directory, args):
    if not IDENTIFIER.fullmatch(args.id):
        raise ValueError("Invalid case ID")
    folder = local_path(root, args.folder, exists=False)
    from .case_records import SKIP
    if args.id in SKIP or set(folder.relative_to(root).parts) & SKIP:
        raise ValueError("Choose a folder and ID outside scan exclusions")
    folder.mkdir(parents=True, exist_ok=True)
    index = refresh(root, directory, [args.folder])
    path = local_path(root, (folder / args.id / "case.json").relative_to(root).as_posix(), exists=False)
    relative = path.relative_to(root).as_posix()
    relations = []
    if args.parent:
        parents = [e for e in index["entries"] if e["case_id"] == args.parent]
        if len(parents) != 1:
            raise ValueError("Parent must identify one indexed case")
        relations.append({"case_id": args.parent, "kind": args.kind, "basis": args.question})
    elif args.kind != "follow_up":
        raise ValueError("Specify --parent for this relation")
    matches = [e for e in index["entries"] if e["case_id"] == args.id]
    if any(e["path"] != relative for e in matches):
        raise ValueError("Case ID already used in another directory")
    fields = dict(case_id=args.id, question=args.question, title=args.title or args.question,
                  scope=args.scope, tags=args.tag, relations=relations)
    if path.exists():
        previous = read_json(path)
        if any(previous.get(k) != v for k, v in fields.items()):
            raise ValueError("Changed question or scope needs a new linked ID")
    else:
        stamp = now()
        record = dict(fields, schema_version=1, registered_at=stamp, retention="retain",
                      runs=[dict(id="R1", origin="native", recorded_at=stamp, status="in_progress",
                                 summary="Question registered", execution=None)],
                      artifacts=[], learning=[], reuse=[])
        checked = validate_case(record, root, "plan")
        if not checked["ok"]:
            raise ValueError(checked["errors"])
        write_json(path, record, new=True)
    hits = search(index, args.query or args.question)
    prior = [dict(case_id=e["case_id"], path=e["path"], scope=e["scope"],
                  corrections=e.get("corrections", []), decisions=e.get("decisions", []),
                  review_reasons=e.get("review_reasons", []), gaps=e.get("gaps", []))
             for e in hits if e["case_id"] != args.id]
    # A linked turn must surface its parent even when wording or validation differs.
    if args.parent and not any(item["case_id"] == args.parent for item in prior):
        parent = parents[0]
        prior.insert(0, {key: parent.get(key) for key in
                         ("case_id", "path", "scope", "corrections", "decisions", "review_reasons", "gaps")})
    return relative, {"prior": prior,
                      "instruction": "Check scope, corrections, evidence versions and observation dates before reuse."}


def close(root, path, args):
    data = read_json(path)
    answer = local_path(root, args.answer).read_bytes()
    if not answer.decode("utf-8-sig").strip():
        raise ValueError("Provide the full nonempty UTF-8 reply")
    fingerprint = hashlib.sha256(answer).hexdigest()
    run = next(r for r in data["runs"] if r["id"] == args.run)
    key = "reply-" + args.run
    target = (path.parent / (key + ".md")).relative_to(root).as_posix()
    snapshot = local_path(root, target, exists=False)
    existing = next((a for a in data["artifacts"] if a["id"] == key), None)
    if existing:
        learning = next(item for item in data["learning"] if item["id"] == key)
        if (run["summary"] != args.summary or run["status"] != args.status
                or learning["decision"] != ("reuse" if args.method else "none")
                or learning["reason"] != (args.method or args.no_method)
                or data.get("claim_review") != args.review
                or data.get("review_not_applicable") != args.no_review):
            raise ValueError("Changed close metadata needs a linked revision")
        if existing["sha256"] != fingerprint or existing["path"] != target:
            raise ValueError("Preserve prior replies. Register a linked correction.")
        return
    for execution_run in data["runs"]:
        if not execution_run.get("execution"):
            continue
        checked = check_record(read_json(local_path(root, execution_run["execution"])), root)
        if checked["errors"]:
            raise ValueError(checked["errors"])
    if not (args.method or args.no_method or "").strip():
        raise ValueError("Provide a learning decision")
    if args.review:
        if data.get("review_not_applicable"):
            raise ValueError("Resolve conflicting review exemption")
        if data.get("claim_review") not in (None, args.review):
            raise ValueError("Keep previous evidence. Register a linked revision.")
        data["claim_review"] = args.review
    else:
        if data.get("claim_review"):
            raise ValueError("Keep the case review")
        data["review_not_applicable"] = args.no_review
    if snapshot.exists() and snapshot.read_bytes() != answer:
        raise ValueError("Preserve the existing reply and use a new case for revisions")
    # Validate the proposed record against the supplied bytes before creating a snapshot.
    source = local_path(root, args.answer).relative_to(root).as_posix()
    data["artifacts"].append(dict(
        id=key, run_id=args.run, kind="final_answer", version=args.run,
        path=source, sha256=fingerprint, captured_at=now(), task_ids=[],
        delivery_status="ready", approval_status="not_requested", supersedes=None))
    run.update(status=args.status, summary=args.summary)
    data["learning"].append(dict(
        id=key, run_id=args.run, layer="method" if args.method else "case",
        decision="reuse" if args.method else "none", status="proposed",
        reason=args.method or args.no_method, validation=args.summary,
        evidence=[source], target=source))
    checked = validate_case(data, root)
    if not checked["ok"]:
        raise ValueError(checked["errors"])
    if snapshot != path.parent / (key + ".md"):
        raise ValueError("Invalid snapshot destination")
    save_once(snapshot, answer)
    data["artifacts"][-1]["path"] = target
    data["learning"][-1].update(evidence=[target], target=target)
    write_json(path, data)


def restore(root, path, args):
    data = read_json(path)
    item = next(a for a in data["artifacts"] if a["id"] == args.artifact)
    field = "source" if args.original else "path"
    expected = item["source_sha256" if args.original else "sha256"]
    destination = local_path(root, item[field], exists=False)
    if any(part in {".git", ".local"} for part in destination.relative_to(root).parts):
        raise ValueError("Protected metadata directory")
    if destination.name in {"case.json", "execution.json"}:
        raise ValueError("Cannot restore over record metadata")
    content = local_path(root, args.from_file).read_bytes()
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError("Recovery copy does not match recorded SHA-256")
    if destination != root / item[field]:
        raise ValueError("Recovery destination must be a direct workspace path")
    if destination.exists() and digest(destination) != expected:
        raise ValueError("Refusing to overwrite a changed file")
    if args.apply:
        save_once(destination, content)
    return {"destination": item[field], "applied": args.apply}


def recovery_plan(root, scans, backups):
    """Locate byte-identical copies within explicitly selected backup folders."""
    from collections import defaultdict
    from .case_records import discover

    missing = []
    errors = []
    copies = defaultdict(list)
    for path in discover(root, scans):
        if path.name != "case.json":
            continue
        try:
            case = read_json(local_path(root, path.relative_to(root).as_posix()))
            for item in case["artifacts"]:
                for field, checksum in (("path", "sha256"), ("source", "source_sha256")):
                    if not item.get(field) or not item.get(checksum):
                        continue
                    target = local_path(root, item[field], exists=False)
                    if target.is_file():
                        continue
                    expected = item[checksum]
                    missing.append(dict(case=path.relative_to(root).as_posix(),
                                        artifact=item["id"], original=field == "source",
                                        destination=item[field], copies=copies[expected]))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            errors.append(str(exc))
    for name in backups:
        folder = local_path(root, name, exists=False)
        if not folder.is_dir():
            raise ValueError("Choose a backup directory")
        for path in folder.rglob("*"):
            if not path.is_file() or path.is_symlink() or ".git" in path.parts:
                continue
            relative = path.relative_to(root).as_posix()
            try:
                checked = local_path(root, relative)
                if checked != path:
                    continue
                checksum = digest(checked)
                if checksum in copies and relative not in copies[checksum]:
                    copies[checksum].append(relative)
            except (OSError, ValueError) as exc:
                errors.append(str(exc))
    return dict(missing=missing, errors=errors,
                recoverable=sum(bool(item["copies"]) for item in missing))


def coverage(root, index, manifest):
    """Compare an authorized host inventory with stable turn IDs and reply bytes."""
    turns = read_json(local_path(root, manifest))
    if not isinstance(turns, list):
        raise ValueError("Expected a list of eligible host turns")
    cases = {}
    for entry in index["entries"]:
        if entry["record_type"] == "case":
            cases.setdefault(entry["case_id"], []).append(entry)
    seen = set()
    gaps = []
    registered = available = matched = 0
    for turn in turns:
        cid = turn["case_id"]
        if not IDENTIFIER.fullmatch(cid) or cid in seen:
            raise ValueError("Expected a unique case_id per eligible turn")
        seen.add(cid)
        records = cases.get(cid, [])
        if len(records) != 1:
            gaps.append(dict(case_id=cid, reason="duplicate" if records else "missing registration"))
            continue
        registered += 1
        entry = records[0]
        if not entry["valid"]:
            gaps.append(dict(case_id=cid, reason="case needs review"))
        hashes = set()
        for artifact in entry.get("artifacts") or []:
            if not isinstance(artifact, dict) or artifact.get("kind") != "final_answer":
                continue
            try:
                actual = digest(local_path(root, artifact["path"]))
            except (KeyError, ValueError, OSError):
                continue
            if actual == artifact.get("sha256"):
                hashes.add(actual)
        if not hashes:
            gaps.append(dict(case_id=cid, reason="missing verified reply"))
            continue
        available += 1
        expected = turn.get("sent_sha256")
        if expected in hashes:
            matched += 1
        else:
            gaps.append(dict(case_id=cid, reason="reply differs" if expected else "sent hash unknown"))
    return dict(eligible=len(seen), registered=registered, recoverable=available,
                matching_sent_hash=matched, gaps=gaps)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="action", required=True)
    start = commands.add_parser("begin")
    start.add_argument("--folder", default="cases")
    for key in ("id", "question", "scope"):
        start.add_argument("--" + key, required=True)
    start.add_argument("--title")
    start.add_argument("--tag", action="append", default=[])
    start.add_argument("--query")
    start.add_argument("--parent")
    start.add_argument("--kind", choices=["follow_up", "correction", "decision", "rerun", "related"], default="follow_up")
    end = commands.add_parser("close")
    for key in ("case", "answer", "summary"):
        end.add_argument("--" + key, required=True)
    end.add_argument("--run", default="R1")
    end.add_argument("--status", choices=["complete", "partial", "blocked"], default="complete")
    for positive, negative in [("review", "no-review"), ("method", "no-method")]:
        group = end.add_mutually_exclusive_group(required=True)
        group.add_argument("--" + positive)
        group.add_argument("--" + negative)
    rebuild = commands.add_parser("refresh")
    rebuild.add_argument("--scan", action="append", default=[])
    find = commands.add_parser("find")
    find.add_argument("query", nargs="?", default="")
    find.add_argument("--tag")
    find.add_argument("--source", help="Exact workspace-relative evidence path for impact review")
    compare = commands.add_parser("coverage")
    compare.add_argument("--turns", required=True)
    locate = commands.add_parser("locate", help="Preview matching backup copies without writing")
    locate.add_argument("--scan", action="append", required=True)
    locate.add_argument("--backup", action="append", required=True)
    repair = commands.add_parser("restore")
    repair.add_argument("--case", required=True)
    repair.add_argument("--artifact", required=True)
    repair.add_argument("--from-file", required=True)
    repair.add_argument("--original", action="store_true")
    repair.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        if args.action == "locate":
            result = recovery_plan(root, args.scan, args.backup)
            print(json.dumps(result, indent=2))
            return int(bool(result["errors"]))
        if args.action == "restore" and not args.apply:
            print(json.dumps(restore(root, local_path(root, args.case), args), indent=2))
            return 0
        with writer(root) as directory:
            result = {}
            case = None
            scans = args.scan if args.action == "refresh" else []
            if args.action == "begin":
                case, result = begin(root, directory, args)
            elif args.action in ("close", "restore"):
                path = local_path(root, args.case)
                case = path.relative_to(root).as_posix()
                scans = [path.parent.relative_to(root).as_posix()]
                if args.action == "close":
                    close(root, path, args)
                else:
                    result = restore(root, path, args)
            index = refresh(root, directory, scans)
            if args.action == "coverage":
                result = coverage(root, index, args.turns)
            if args.action == "find":
                if args.source:
                    result["affected"] = [
                        {"case": e["path"], "claim": c["id"], "valid": e["valid"]}
                        for e in index["entries"] for c in e.get("candidates", [])
                        if args.source in c["sources"]]
                else:
                    result["matches"] = search(index, args.query, args.tag)
            result.update(index=str(directory / "index.md"), entries=len(index["entries"]),
                          issues=len(index["issues"]), attention=len(index["attention"]))
            if case:
                result["case"] = case
                matches = [e for e in index["entries"] if e["path"] == case]
                if len(matches) != 1 or not matches[0]["valid"]:
                    result["needs_review"] = [e["gaps"] for e in matches]
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return int("needs_review" in result or bool(result.get("gaps")))
    except (OSError, ValueError, KeyError, TypeError, StopIteration) as exc:
        parser.error(str(exc) or "Unknown run or artifact ID")
