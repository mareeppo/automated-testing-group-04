import json
import os
from collections import Counter
from pathlib import Path

REPORT = Path("report_json.json")
RISKS = {"3": "High", "2": "Medium", "1": "Low", "0": "Informational"}
initials = os.getenv("STUDENT_INITIALS", "NOT-SET")
summary_file = os.getenv("GITHUB_STEP_SUMMARY")

lines = [f"## DAST summary - {initials}", ""]

if not REPORT.exists():
    lines.append("No ZAP JSON report was produced.")
else:
    data = json.loads(REPORT.read_text(encoding="utf-8"))
    alerts = []
    for site in data.get("site", []):
        alerts.extend(site.get("alerts", []))

    counts = Counter(str(alert.get("riskcode", "0")) for alert in alerts)

    lines.append("| Risk | Alerts |")
    lines.append("| --- | ---: |")
    for code in ["3", "2", "1", "0"]:
        lines.append(f"| {RISKS[code]} | {counts.get(code, 0)} |")
    lines.append("")
    lines.append(f"Total alert types: {len(alerts)}")
    lines.append("")

    if alerts:
        lines.append("| Risk | Alert |")
        lines.append("| --- | --- |")
        ordered = sorted(alerts, key=lambda a: -int(str(a.get("riskcode", "0"))))
        for alert in ordered:
            risk = RISKS.get(str(alert.get("riskcode", "0")), "Unknown")
            name = alert.get("alert") or alert.get("name") or "Unnamed alert"
            lines.append(f"| {risk} | {name} |")

text = "\n".join(lines) + "\n"
print(text)

if summary_file:
    with open(summary_file, "a", encoding="utf-8") as handle:
        handle.write(text)
