"""
Script to automatically open the latest HTML test report
"""

import os
import webbrowser
from pathlib import Path


def open_main_report():
    """Open the main IoT automation HTML report"""

    report_path = Path("reports/iot_automation_report.html")
    if not report_path.exists():
        print("ERROR: Main report file not found!")
        print("Run tests first to generate the report.")
        return None

    # Open in default browser
    absolute_path = report_path.absolute()
    print(f"Opening IoT Automation Report")
    print(f"File: {report_path.name}")
    print(f"Full path: {absolute_path}")

    # Open in browser
    webbrowser.open(f"file://{absolute_path}")

    return absolute_path


if __name__ == "__main__":
    print("IoT Automation - Opening Main Report")
    print("=" * 50)
    open_main_report()
