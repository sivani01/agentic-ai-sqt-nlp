import argparse
import json
import sys
from pathlib import Path

# Ensure repo root is on sys.path so `src` imports work from script execution.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.agent.universal import generate_and_run


def _contains_all(haystack: str, needles: list[str]) -> bool:
    text = (haystack or "").lower()
    return all(n.lower() in text for n in needles)


def _rows_to_text(rows) -> str:
    try:
        return json.dumps(rows, ensure_ascii=False).lower()
    except Exception:
        return str(rows).lower()


def evaluate_case(case: dict) -> tuple[bool, list[str], dict]:
    result = generate_and_run(case["query"])
    checks = []

    has_error = bool(result.get("error"))
    expected_status = case.get("expect_status", "success")

    if expected_status == "success":
        checks.append((not has_error, f"expected success, got error={result.get('error')}"))
    else:
        checks.append((has_error, "expected an error but query succeeded"))

    sql = result.get("sql", "")
    if case.get("expected_sql_contains") and not has_error:
        checks.append(
            (_contains_all(sql, case["expected_sql_contains"]), "expected SQL fragments not found")
        )

    rows = result.get("rows") or []
    if "expected_row_count_min" in case and not has_error:
        checks.append((len(rows) >= int(case["expected_row_count_min"]), f"row_count={len(rows)} below minimum"))

    if case.get("expected_row_contains") and not has_error:
        rows_text = _rows_to_text(rows)
        ok = all(token.lower() in rows_text for token in case["expected_row_contains"])
        checks.append((ok, "expected values not found in result rows"))

    failed_reasons = [reason for ok, reason in checks if not ok]
    return (len(failed_reasons) == 0), failed_reasons, result


def main():
    parser = argparse.ArgumentParser(description="Run NL->SQL eval suite")
    parser.add_argument("--cases", default="evals/nl_eval_cases.json", help="Path to eval cases json")
    args = parser.parse_args()

    case_path = Path(args.cases)
    cases = json.loads(case_path.read_text(encoding="utf-8"))

    total = len(cases)
    passed = 0

    print(f"Running {total} eval cases from {case_path}...")
    for case in cases:
        ok, reasons, result = evaluate_case(case)
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {case['id']}: {case['query']}")
        if not ok:
            for reason in reasons:
                print(f"  - {reason}")
            if result.get("error"):
                print(f"  - error: {result.get('error')}")
            if result.get("sql"):
                print(f"  - sql: {result.get('sql')}")
        else:
            passed += 1

    accuracy = (passed / total * 100.0) if total else 0.0
    print("\nSummary")
    print(f"Passed: {passed}/{total}")
    print(f"Accuracy: {accuracy:.1f}%")

    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
