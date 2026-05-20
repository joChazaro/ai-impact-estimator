"""
Contract tests for session report format.

Tests verify generated reports comply with session-report-format.md contract.
"""

import re
from pathlib import Path

import pytest


class TestSessionReportFormat:
    """Contract tests for session report markdown format."""

    def test_report_has_required_header_fields(self) -> None:
        """Test report includes all required header fields (T054)."""
        from src.core.models.report import SessionReport
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project", project_path="/path/to/project"
        )

        report = SessionReport.from_session(session)

        # Verify required fields present
        assert report.session_id is not None
        assert report.project_name == "test-project"
        assert report.start_time is not None
        assert report.duration_seconds >= 0
        assert report.status in ["active", "completed", "abandoned"]

    def test_report_has_summary_section_with_metrics_table(self) -> None:
        """Test report includes summary section with impact metrics table."""
        from src.core.models.report import SessionReport
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project", project_path="/path/to/project"
        )

        report = SessionReport.from_session(session)
        markdown = report.to_markdown()

        # Verify summary section exists
        assert "## 📊 Summary" in markdown

        # Verify metrics table with required columns
        assert "| Metric | Value | Contextual Comparison |" in markdown
        assert "💰 **Cost**" in markdown
        assert "⚡ **Energy**" in markdown
        assert "🌍 **Carbon**" in markdown
        assert "💧 **Water**" in markdown
        assert "🪙 **Tokens**" in markdown

    def test_report_includes_contextual_comparisons(self) -> None:
        """Test report includes human-readable contextual comparisons."""
        from src.core.models.report import SessionReport
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project", project_path="/path/to/project"
        )

        # Add some metrics to make comparisons meaningful
        session.aggregated_metrics.total_cost_usd = 5.0
        session.aggregated_metrics.total_energy_kwh = 2.0
        session.aggregated_metrics.total_carbon_kg_co2e = 1.0
        session.aggregated_metrics.total_water_liters = 4.0

        report = SessionReport.from_session(session)
        markdown = report.to_markdown()

        # Verify contextual comparisons section
        assert "### Contextual Comparisons" in markdown

        # Verify at least one comparison for each metric
        # (Should include relatable real-world equivalents)
        lines = markdown.split("\n")
        comparison_section = False
        found_comparisons = {
            "cost": False,
            "energy": False,
            "carbon": False,
            "water": False,
        }

        for line in lines:
            if "### Contextual Comparisons" in line:
                comparison_section = True
            if comparison_section:
                if "💰 **Cost**" in line or "**Cost**:" in line:
                    found_comparisons["cost"] = True
                if "⚡ **Energy**" in line or "**Energy**:" in line:
                    found_comparisons["energy"] = True
                if "🌍 **Carbon**" in line or "**Carbon**:" in line:
                    found_comparisons["carbon"] = True
                if "💧 **Water**" in line or "**Water**:" in line:
                    found_comparisons["water"] = True

        assert found_comparisons["cost"], "Missing cost comparison"
        assert found_comparisons["energy"], "Missing energy comparison"
        assert found_comparisons["carbon"], "Missing carbon comparison"
        assert found_comparisons["water"], "Missing water comparison"

    def test_report_includes_session_details(self) -> None:
        """Test report includes configuration and session details section."""
        from src.core.models.report import SessionReport
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project", project_path="/path/to/project"
        )

        report = SessionReport.from_session(session)
        markdown = report.to_markdown()

        # Verify session details section exists
        assert "## 📋 Session Details" in markdown

        # Verify configuration details
        assert "**Configuration**:" in markdown
        assert "Carbon Intensity:" in markdown
        assert "Datacenter PUE:" in markdown
        assert "Water Rate:" in markdown

    def test_report_format_is_valid_markdown(self) -> None:
        """Test generated report is valid markdown syntax."""
        from src.core.models.report import SessionReport
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project", project_path="/path/to/project"
        )

        report = SessionReport.from_session(session)
        markdown = report.to_markdown()

        # Basic markdown syntax validation
        # Verify headers use proper markdown syntax
        header_pattern = re.compile(r"^#{1,3} .+$", re.MULTILINE)
        headers = header_pattern.findall(markdown)
        assert len(headers) > 0, "Report should have at least one header"

        # Verify tables are properly formatted (if present)
        if "|" in markdown:
            # Find table rows
            table_lines = [line for line in markdown.split("\n") if "|" in line]
            if len(table_lines) > 0:
                # All table rows should have same number of columns
                column_counts = [line.count("|") for line in table_lines]
                # Allow for header separator row to have different count
                # (often uses |-----|-----|)
                assert (
                    len(set(column_counts)) <= 2
                ), "Inconsistent table column counts"

        # Verify no broken markdown syntax
        assert "]()" not in markdown, "Found empty markdown link"
        assert "**" in markdown, "Report should use bold formatting"

    def test_report_filename_follows_convention(self) -> None:
        """Test report filename follows session-{YYYY-MM-DD-HHmmss}.md pattern."""
        from src.core.models.report import SessionReport
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project", project_path="/path/to/project"
        )

        report = SessionReport.from_session(session)
        filename = report.get_filename()

        # Verify filename pattern
        pattern = r"^session-\d{4}-\d{2}-\d{2}-\d{6}\.md$"
        assert re.match(
            pattern, filename
        ), f"Filename '{filename}' doesn't match pattern 'session-YYYY-MM-DD-HHmmss.md'"

    def test_report_includes_metadata_footer(self) -> None:
        """Test report includes generated timestamp and version info."""
        from src.core.models.report import SessionReport
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project", project_path="/path/to/project"
        )

        report = SessionReport.from_session(session)
        markdown = report.to_markdown()

        # Verify report includes generation timestamp
        assert "Generated:" in markdown

        # Verify footer with tool info
        assert "AI Impact Estimator" in markdown

    def test_report_handles_empty_session_gracefully(self) -> None:
        """Test report generation works for session with no interactions."""
        from src.core.models.report import SessionReport
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project", project_path="/path/to/project"
        )

        # Session with zero interactions
        assert len(session.interactions) == 0

        report = SessionReport.from_session(session)
        markdown = report.to_markdown()

        # Should still generate valid report
        assert "# AI Impact Report" in markdown
        assert "0" in markdown  # Should show zero interactions somewhere

    def test_report_phase_breakdown_section_optional(self) -> None:
        """Test phase breakdown section only included if phase data available."""
        from src.core.models.report import SessionReport
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project", project_path="/path/to/project"
        )

        report = SessionReport.from_session(session)
        markdown = report.to_markdown()

        # For session with no phase data, breakdown section should be absent or minimal
        # (Implementation may vary - either omit section or show "No phase data")
        if "## 📈 Breakdown by Development Phase" in markdown:
            # If section exists, should indicate no data
            assert (
                "No phase data" in markdown or "not detected" in markdown.lower()
            ), "Phase breakdown should indicate no data for empty session"

    def test_report_duration_formatted_correctly(self) -> None:
        """Test duration formatted as human-readable string."""
        from src.core.models.report import SessionReport
        from src.core.models.session import DevelopmentSession

        session = DevelopmentSession(
            project_name="test-project", project_path="/path/to/project"
        )

        # Complete session to get duration
        session.complete_session()

        report = SessionReport.from_session(session)
        markdown = report.to_markdown()

        # Should have duration in header
        assert "**Duration**:" in markdown

        # Duration should be formatted (e.g., "2h 30m" or "45m 23s")
        duration_pattern = re.compile(r"\d+[hms]\s?\d*[ms]?")
        assert duration_pattern.search(
            markdown
        ), "Duration should be formatted as human-readable"
