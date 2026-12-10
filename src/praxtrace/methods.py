"""Select guidance and safety checks for the task at hand."""

import argparse
from pathlib import Path

LEVELS = {
    "L0": "frame",
    "L1": "frame plan evidence review",
    "L2": "frame audience plan evidence model cause scenario structure explain prioritize visual review learn",
    "L3": "frame audience plan evidence model cause design decide scenario structure explain prioritize visual review learn",
}


def catalog():
    sections = Path(__file__).with_name("METHODS.md").read_text(encoding="utf-8").split("\n## ")
    return {section.split(" | ", 1)[0]: section.strip() for section in sections[1:]}


def select(level, risk, extra=()):
    keys = LEVELS[level].split()
    if risk == "high":
        keys.extend(["evidence", "scenario", "review"])
    return list(dict.fromkeys([*keys, *extra]))


def main():
    methods = catalog()
    parser = argparse.ArgumentParser(description="Select optional methods by complexity and independent risk.")
    parser.add_argument("--level", choices=LEVELS, help="L0 direct, L1 factual, L2 complex, L3 design or decision")
    parser.add_argument("--risk", choices=("normal", "high"), default="normal")
    parser.add_argument("--include", action="append", choices=methods, default=[])
    args = parser.parse_args()
    if not args.level and not args.include and args.risk == "normal":
        print("\n".join(section.splitlines()[0] for section in methods.values()))
        return 0
    keys = select(args.level or "L0", args.risk, args.include)
    if not args.level and args.risk == "normal":
        keys = list(dict.fromkeys(args.include))
    print("Adapt or skip methods as needed. Reopen analysis when checks reveal gaps.")
    if args.risk == "high":
        print("Seek independent review and disclose outstanding uncertainty before relying on the result.")
    for key in keys:
        print("\n## " + methods[key])
    return 0


FIELDS = {
    "assumptions": ("basis", "recheck"),
    "decisions": ("options", "reason", "reconsider", "status"),
    "scenarios": ("initial", "event", "expected", "status"),
    "reviews": ("dimension", "finding", "source", "status"),
    "feedback": ("method", "source", "observation", "next_step"),
}
STATES = {
    "decisions": ("open", "proposed", "approved", "rejected"),
    "scenarios": ("untested", "matched", "mismatch"),
    "reviews": ("clear", "gap", "resolved"),
}


def assess(value, task_ids, delivery, filled, errors):
    """Validate optional task-linked notes. Return whether coverage is limited."""
    if not isinstance(value, dict):
        errors.append("assessment must be an object")
        return False
    limited = False

    def need(row, key, path):
        if not filled(row.get(key)):
            errors.append(f"{path}.{key} needs text")

    for key in ("objective", "audience"):
        need(value, key, "assessment")
    if delivery and not value.get("reviews"):
        errors.append("assessment.reviews needs a delivery review")
    for group, fields in FIELDS.items():
        rows = value.get(group, [])
        if not isinstance(rows, list):
            errors.append(f"assessment.{group} must be a list")
            continue
        for index, row in enumerate(rows):
            path = f"assessment.{group}[{index}]"
            if not isinstance(row, dict):
                errors.append(f"{path} must be an object")
                continue
            task = row.get("task_id")
            if not isinstance(task, str) or task not in task_ids:
                errors.append(f"{path}.task_id must reference a task")
            for field in fields:
                need(row, field, path)
            status = row.get("status")
            if group in STATES and status not in STATES[group]:
                errors.append(f"{path}.status must be one of {STATES[group]}")
            if group == "decisions" and status in ("approved", "rejected"):
                need(row, "authority", path)
            if group == "scenarios" and status in ("matched", "mismatch"):
                need(row, "observed", path)
            if group == "reviews" and status == "resolved":
                need(row, "resolution", path)
            if (group == "reviews" and status == "gap") or (
                group == "scenarios" and status in ("untested", "mismatch")
            ):
                limited = True
    return limited
