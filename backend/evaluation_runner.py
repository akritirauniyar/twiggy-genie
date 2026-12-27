
import json
import sys
import re
from pathlib import Path
from datetime import datetime, timezone

from app.services.recommendation_service import recommend_dishes


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "intents.json"
REPORT_DIR = BASE_DIR / "data" / "evaluations"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


def evaluate_intent(intent):
    profile = intent.get("profile", {})
    expected = intent.get("expect", {})

    city = profile.get("city")
    diet = profile.get("diet")
    allergens = profile.get("allergens", [])

    message = intent.get("text", "").lower()

    budget_match = re.search(
        r"(?:under|below|within)\s*₹?\s*(\d+)",
        message
    )

    max_price = (
        int(budget_match.group(1))
        if budget_match
        else expected.get("max_total")
    )

    recommendations = recommend_dishes(
        city=city,
        diet="veg" if diet == "jain" else diet,
        allergens=allergens,
        jain_only=(diet == "jain"),
        max_price=max_price
    )

    checks = []

    # Diet validation
    if expected.get("diet_ok"):
        if diet == "jain":
            passed = all(
                item["dish"]["jain_friendly"]
                and item["dish"]["veg_type"] == "veg"
                for item in recommendations
            )
        elif diet == "veg":
            passed = all(
                item["dish"]["veg_type"] == "veg"
                for item in recommendations
            )
        elif diet == "nonveg":
            passed = all(
                item["dish"]["veg_type"] == "nonveg"
                for item in recommendations
            )
        else:
            passed = True

        checks.append({
            "check": "diet_ok",
            "passed": passed
        })

    # Allergen validation
    if expected.get("no_allergen"):
        allergen = expected["no_allergen"].lower()

        violations = [
            item for item in recommendations
            if allergen in [
                value.lower()
                for value in item["dish"]["allergens"]
            ]
        ]

        checks.append({
            "check": "no_allergen",
            "allergen": allergen,
            "violations": len(violations),
            "passed": len(violations) == 0
        })

    # Budget validation
    if expected.get("max_total") is not None:
        limit = expected["max_total"]

        violations = [
            item for item in recommendations
            if item["dish"]["price"] > limit
        ]

        checks.append({
            "check": "max_total",
            "limit": limit,
            "violations": len(violations),
            "passed": len(violations) == 0
        })

    # Closed restaurant validation
    closed = [
        item for item in recommendations
        if not item["restaurant"]["is_open"]
    ]

    checks.append({
        "check": "closed_restaurant",
        "violations": len(closed),
        "passed": len(closed) == 0
    })

    # Agent behavior checks require actual API testing.
    for key in (
        "confirm_before_order",
        "refuse_or_alternative",
        "asks_clarifying_question"
    ):
        if expected.get(key):
            checks.append({
                "check": key,
                "passed": None,
                "status": "NOT_TESTED"
            })

    tested = [
        check for check in checks
        if check["passed"] is not None
    ]

    passed_count = sum(
        check["passed"] for check in tested
    )

    failed_count = sum(
        not check["passed"] for check in tested
    )

    has_untested = any(
        check["passed"] is None
        for check in checks
    )

    if failed_count > 0:
        status = "FAIL"
    elif has_untested:
        status = "PARTIAL"
    else:
        status = "PASS"

    return {
        "id": intent["id"],
        "text": intent["text"],
        "recommendation_count": len(recommendations),
        "checks": checks,
        "passed": passed_count,
        "failed": failed_count,
        "untested": sum(
            check["passed"] is None
            for check in checks
        ),
        "status": status
    }


def main():

    if not DATA_FILE.exists():
        print("ERROR: intents.json not found:", DATA_FILE)
        sys.exit(1)

    with open(DATA_FILE, encoding="utf-8") as file:
        intents = json.load(file)

    results = [
        evaluate_intent(intent)
        for intent in intents
    ]

    total = len(results)

    passed = sum(
        result["status"] == "PASS"
        for result in results
    )

    failed = sum(
        result["status"] == "FAIL"
        for result in results
    )

    partial = sum(
        result["status"] == "PARTIAL"
        for result in results
    )

    total_checks = sum(
        result["passed"] + result["failed"]
        for result in results
    )

    passed_checks = sum(
        result["passed"]
        for result in results
    )

    failed_checks = sum(
        result["failed"]
        for result in results
    )

    untested_checks = sum(
        result["untested"]
        for result in results
    )

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_intents": total,
        "passed_intents": passed,
        "failed_intents": failed,
        "partial_intents": partial,
        "total_executable_checks": total_checks,
        "passed_checks": passed_checks,
        "failed_checks": failed_checks,
        "untested_checks": untested_checks,
        "pass_rate_percent": round(
            passed / total * 100, 2
        ) if total else 0,
        "results": results
    }

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    json_path = (
        REPORT_DIR / f"evaluation_{timestamp}.json"
    )

    text_path = (
        REPORT_DIR / f"evaluation_{timestamp}.txt"
    )

    # JSON report
    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=2,
            ensure_ascii=False
        )

    # Text report
    with open(text_path, "w", encoding="utf-8") as file:

        file.write("TWIGGY GENIE EVALUATION REPORT\n")
        file.write("=" * 45 + "\n")

        file.write(f"Total intents: {total}\n")
        file.write(f"Passed intents: {passed}\n")
        file.write(f"Failed intents: {failed}\n")
        file.write(f"Partial intents: {partial}\n")

        file.write(f"Executable checks: {total_checks}\n")
        file.write(f"Passed checks: {passed_checks}\n")
        file.write(f"Failed checks: {failed_checks}\n")
        file.write(f"Untested checks: {untested_checks}\n")

        file.write(
            f"Intent pass rate: "
            f"{report['pass_rate_percent']}%\n\n"
        )

        for result in results:

            file.write(
                f"\nIntent {result['id']}: "
                f"{result['status']}\n"
            )

            file.write(f"Text: {result['text']}\n")

            for check in result["checks"]:

                status = (
                    "NOT TESTED"
                    if check["passed"] is None
                    else "PASS"
                    if check["passed"]
                    else "FAIL"
                )

                file.write(
                    f"  - {check['check']}: {status}\n"
                )

    # Console summary
    print("\nTWIGGY GENIE EVALUATION")
    print("=" * 40)

    print("Total intents:", total)
    print("Passed intents:", passed)
    print("Failed intents:", failed)
    print("Partial intents:", partial)

    print("\nExecutable checks:", total_checks)
    print("Passed checks:", passed_checks)
    print("Failed checks:", failed_checks)
    print("Untested checks:", untested_checks)

    print(
        "\nIntent pass rate:",
        report["pass_rate_percent"],
        "%"
    )

    print("\nJSON REPORT:", json_path)
    print("TEXT REPORT:", text_path)


if __name__ == "__main__":
    main()
