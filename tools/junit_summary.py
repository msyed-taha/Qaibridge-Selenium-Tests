"""Turn pytest's JUnit XML into a small HTML table for the Jenkins result email.

Usage: python tools/junit_summary.py <junit.xml> <summary.html>
"""

import html
import sys
import xml.etree.ElementTree as ET


def main(source: str, target: str) -> None:
    try:
        root = ET.parse(source).getroot()
    except (OSError, ET.ParseError) as error:
        body = f"<p>No test results could be read: {html.escape(str(error))}</p>"
    else:
        rows, counts = [], {"passed": 0, "failed": 0, "skipped": 0}
        for case in root.iter("testcase"):
            problem = case.find("failure")
            if problem is None:
                problem = case.find("error")
            if problem is not None:
                outcome, colour = "failed", "#b42318"
                detail = (problem.get("message") or "").splitlines()[0][:200] if problem.get("message") else ""
            elif case.find("skipped") is not None:
                outcome, colour, detail = "skipped", "#8a6d00", ""
            else:
                outcome, colour, detail = "passed", "#067647", ""
            counts[outcome] += 1
            module = case.get("classname", "").rsplit(".", 1)[-1]
            rows.append(
                f"<tr><td>{html.escape(module)}</td><td>{html.escape(case.get('name', ''))}</td>"
                f"<td style='color:{colour};font-weight:bold'>{outcome.upper()}</td>"
                f"<td>{float(case.get('time', 0)):.2f}s</td><td>{html.escape(detail)}</td></tr>"
            )
        total = sum(counts.values())
        body = (
            f"<p><b>{counts['passed']}/{total} Selenium tests passed</b> "
            f"({counts['failed']} failed, {counts['skipped']} skipped).</p>"
            "<table border='1' cellpadding='5' cellspacing='0' style='border-collapse:collapse;font-family:sans-serif;font-size:13px'>"
            "<tr style='background:#eef2f6'><th>Module</th><th>Test case</th><th>Result</th><th>Time</th><th>Details</th></tr>"
            + "".join(rows)
            + "</table>"
        )
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(body)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
