"""Offline case review. Synthetic IDs stand in for Graph GUIDs."""
import argparse
import json
from pathlib import Path

PLAN = "EXCHANGE_S_ENTERPRISE"


def review(row):
    user = row["user"]
    if user.get("accountEnabled") is False:
        return "IDENTITY", "Confirm account status with the identity owner."
    if user.get("accountEnabled") is not True:
        return "UNKNOWN", "Request account status."
    states = user.get("licenseAssignmentStates")
    details = row.get("licenseDetails")
    if not isinstance(states, list) or not isinstance(details, list):
        return "UNKNOWN", "Refresh both license views."
    plans = [plan.get("provisioningStatus")
             for sku in details for plan in sku.get("servicePlans", [])
             if plan.get("servicePlanName") == PLAN]
    # One working product can coexist with a failed assignment.
    if "Success" in plans:
        return "VERIFY", "Test Outlook on the web with the user. Check mailbox and service health if it fails."
    errors = [a for a in states if a["skuId"] == row["expectedSku"]
              and a.get("state") in ("Error", "ActiveWithError")]
    if errors:
        reasons = []
        for a in errors:
            source = a["assignedByGroup"] or "direct"
            reasons.append(f"{source}: {a.get('error') or 'unspecified'}")
        return "LICENSE", ", ".join(sorted(reasons)) + ". Review with licensing admin."
    if plans and all(status == "Disabled" for status in plans):
        return "PLAN", "Review Exchange plan settings against the approved request."
    if any(str(status).startswith("Pending") for status in plans):
        return "PENDING", "Record the time and recheck provisioning before changing assignments."
    return "UNKNOWN", "Confirm expected product, plan and snapshot completeness."


def report(rows):
    for row in rows:
        stage, action = review(row)
        print(f"{row['id']}  {stage:8}  {action}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", nargs="?", type=Path,
                        default=Path(__file__).with_name("cases.json"))
    args = parser.parse_args()
    try:
        report(json.loads(args.snapshot.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(f"Cannot read lab snapshot: {exc}")
