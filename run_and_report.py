"""
Run tests and automatically open the HTML report
Each run generates a timestamped report file and updates the main report file.

Usage:
    python run_and_report.py [test_path] [--no-cleanup]

Examples:
    python run_and_report.py                          # Run default login test
    python run_and_report.py tests/ui/test_login.py   # Run all login tests
    python run_and_report.py tests/ui/ --no-cleanup   # Run all UI tests, keep old reports

Reports are saved in the 'reports/' directory with timestamps.
The main 'iot_automation_report.html' file is always updated with the latest results.
"""

import subprocess
import sys
import os
from pathlib import Path
import webbrowser
from datetime import datetime


def cleanup_old_reports(days_to_keep=7):
    """Clean up old report files"""
    reports_dir = Path("reports")
    if not reports_dir.exists():
        return

    current_time = datetime.now()
    deleted_count = 0

    # Clean up HTML reports
    for report_file in reports_dir.glob("*.html"):
        if report_file.name.startswith("iot_automation_report"):
            # Check if it's older than days_to_keep
            file_age = current_time - datetime.fromtimestamp(report_file.stat().st_mtime)
            if file_age.days > days_to_keep:
                report_file.unlink()
                deleted_count += 1
                print(f"Cleaned up old report: {report_file.name}")

    # Clean up JUnit XML files
    for xml_file in reports_dir.glob("*.xml"):
        file_age = current_time - datetime.fromtimestamp(xml_file.stat().st_mtime)
        if file_age.days > days_to_keep:
            xml_file.unlink()
            deleted_count += 1
            print(f"Cleaned up old XML report: {xml_file.name}")

    if deleted_count > 0:
        print(f"Cleaned up {deleted_count} old report files")


def get_latest_report():
    """Get the path to the latest HTML report"""
    reports_dir = Path("reports")
    if not reports_dir.exists():
        return None

    html_files = list(reports_dir.glob("iot_automation_report*.html"))
    if not html_files:
        return None

    # Sort by modification time (newest first)
    html_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    return html_files[0]


def inject_theme_switcher(report_path):
    """Inject theme switcher HTML and JavaScript into the report"""
    try:
        with open(report_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Create theme switcher HTML
        theme_switcher_html = r'''
        <!-- Theme Switcher -->
        <div class="theme-switcher">
            <button class="theme-button active" data-theme="default" title="Default IoT Theme">
                <span style="font-size: 10px;">🔗</span>
            </button>
            <button class="theme-button" data-theme="ocean" title="Ocean Theme">
                <span style="font-size: 10px;">🌊</span>
            </button>
            <button class="theme-button" data-theme="forest" title="Forest Theme">
                <span style="font-size: 10px;">🌲</span>
            </button>
            <button class="theme-button" data-theme="sunset" title="Sunset Theme">
                <span style="font-size: 10px;">🌅</span>
            </button>
            <button class="theme-button" data-theme="tech" title="Tech Theme">
                <span style="font-size: 10px;">💻</span>
            </button>
            <button class="theme-button" data-theme="minimal" title="Minimal Theme">
                <span style="font-size: 10px;">⚪</span>
            </button>
            <button class="theme-button" data-theme="corporate" title="Corporate Theme">
                <span style="font-size: 10px;">🏢</span>
            </button>
        </div>

        <script>
        // Theme Switcher Functionality
        document.addEventListener('DOMContentLoaded', function() {
            const themeButtons = document.querySelectorAll('.theme-button');
            const body = document.body;

            // Load saved theme
            const savedTheme = localStorage.getItem('iot-report-theme') || 'default';
            if (savedTheme !== 'default') {
                body.classList.add(`theme-${savedTheme}`);
            }
            document.querySelector(`[data-theme="${savedTheme}"]`)?.classList.add('active');

            // Theme switcher functionality
            themeButtons.forEach(button => {
                button.addEventListener('click', function() {
                    const theme = this.dataset.theme;

                    // Remove all theme classes
                    body.className = body.className.replace(/theme-\w+/g, '').trim();

                    // Remove active class from all buttons
                    themeButtons.forEach(btn => btn.classList.remove('active'));

                    // Apply new theme
                    if (theme !== 'default') {
                        body.classList.add(`theme-${theme}`);
                    }

                    // Set active class
                    this.classList.add('active');

                    // Save theme preference
                    localStorage.setItem('iot-report-theme', theme);
                });
            });
        });
        </script>
        '''

        # Insert before closing body tag
        content = content.replace('</body>', theme_switcher_html + '</body>')

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(content)

    except Exception as e:
        print(f"Warning: Could not inject theme switcher: {e}")


def run_tests_and_open_report(test_path="tests/ui/test_login.py::TestLogin::test_valid_login", cleanup_old=True):
    """Run tests and open the generated HTML report"""

    print("IoT Automation - Running Tests & Opening Report")
    print("=" * 55)

    # Clean up old reports if requested
    if cleanup_old:
        cleanup_old_reports()

    # Generate timestamped report filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_filename = f"iot_automation_report_{timestamp}.html"
    xml_filename = f"junit_{timestamp}.xml"

    report_path = Path("reports") / report_filename
    xml_path = Path("reports") / xml_filename

    # Ensure reports directory exists
    Path("reports").mkdir(exist_ok=True)

    # Run the tests with proper configuration
    print(f"Running test: {test_path}")
    print(f"Report will be saved as: {report_filename}")

    cmd = [
        "pytest", test_path,
        f"--html={report_path}",
        "--self-contained-html",
        "--css=report_styles.css",
        f"--junitxml={xml_path}",
        "--tb=short",
        "-v"
    ]
    result = subprocess.run(cmd, capture_output=False, text=True, cwd=os.getcwd())

    if result.returncode == 0:
        print("SUCCESS: Tests completed successfully!")
    else:
        print("FAILED: Tests failed!")

    # Inject theme switcher into the report
    inject_theme_switcher(report_path)

    # Also create/update the main report file for easy access
    main_report_path = Path("reports/iot_automation_report.html")
    try:
        # Copy the timestamped report to the main filename
        import shutil
        shutil.copy2(report_path, main_report_path)
        inject_theme_switcher(main_report_path)
        print(f"Updated main report: iot_automation_report.html")
    except Exception as e:
        print(f"Warning: Could not update main report file: {e}")

    # Check if report exists and open it
    if report_path.exists():
        print(f"\nOpening report: {report_path}")
        absolute_path = report_path.absolute()
        webbrowser.open(f"file://{absolute_path}")
        print("Report opened in browser!")
    else:
        print("ERROR: Report file not found!")

    return result.returncode == 0


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Run IoT automation tests and generate reports')
    parser.add_argument('test_path', nargs='?', default="tests/ui/test_login.py::TestLogin::test_valid_login",
                       help='Test path to run (default: login test)')
    parser.add_argument('--no-cleanup', action='store_true',
                       help='Disable cleanup of old report files')

    args = parser.parse_args()

    cleanup_old = not args.no_cleanup
    run_tests_and_open_report(args.test_path, cleanup_old)
