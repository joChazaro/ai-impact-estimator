"""
Integration tests for report generation.

Tests verify end-to-end report generation workflow.
"""

from pathlib import Path

import pytest


class TestReportGeneration:
    """Integration tests for report generation workflow."""

    def test_report_generation_on_session_end(self, tmp_path: Path) -> None:
        """Test report generated automatically when session ends (T055)."""
        from src.core.models.config import Configuration
        from src.core.tracking.session_manager import SessionManager

        reports_dir = tmp_path / "reports"
        reports_dir.mkdir(parents=True)

        config = Configuration()
        config.auto_generate_report = True
        config.reports_path = str(reports_dir)

        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        # End session should trigger report generation
        manager.end_session(session_id)

        # Verify report file was created
        report_files = list(reports_dir.glob("session-*.md"))
        assert len(report_files) == 1, "Expected exactly one report file"

        # Verify report has content
        report_content = report_files[0].read_text()
        assert len(report_content) > 100, "Report should have meaningful content"
        assert "# AI Impact Report" in report_content

    def test_report_saved_to_correct_directory(self, tmp_path: Path) -> None:
        """Test report saved to .ai-impact/reports/ with correct filename (T057)."""
        from src.core.models.config import Configuration
        from src.core.reporting.generator import ReportGenerator
        from src.core.tracking.session_manager import SessionManager

        reports_dir = tmp_path / ".ai-impact" / "reports"
        reports_dir.mkdir(parents=True)

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        generator = ReportGenerator(reports_dir=reports_dir)
        report_path = generator.generate_report(manager.active_session)

        # Verify file saved to correct location
        assert report_path.parent == reports_dir
        assert report_path.exists()

        # Verify filename follows pattern
        assert report_path.name.startswith("session-")
        assert report_path.name.endswith(".md")
        assert "-" in report_path.stem  # Should have date separators

    def test_report_includes_all_required_sections(self, tmp_path: Path) -> None:
        """Test report includes summary, details, and breakdown sections (T059)."""
        from src.core.models.config import Configuration
        from src.core.reporting.generator import ReportGenerator
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        reports_dir = tmp_path / "reports"
        reports_dir.mkdir()

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        # Add some interactions to make report interesting
        capture = InteractionCapture(session_manager=manager)
        for i in range(5):
            capture.capture(
                session_id=session_id,
                model="gpt-4-turbo",
                vendor="openai",
                interaction_type="completion",
                prompt_tokens=100 * (i + 1),
                completion_tokens=50 * (i + 1),
                file_path=f"/test/file{i}.py",
            )

        manager.end_session(session_id)

        generator = ReportGenerator(reports_dir=reports_dir)
        report_path = generator.generate_report(manager.get_session(session_id))

        report_content = report_path.read_text()

        # Verify all required sections present
        required_sections = [
            "# AI Impact Report",
            "## 📊 Summary",
            "### Total Impact",
            "### Contextual Comparisons",
            "## 📋 Session Details",
        ]

        for section in required_sections:
            assert (
                section in report_content
            ), f"Missing required section: {section}"

    def test_multiple_reports_dont_overwrite(self, tmp_path: Path) -> None:
        """Test multiple reports saved with unique filenames."""
        import time

        from src.core.models.config import Configuration
        from src.core.reporting.generator import ReportGenerator
        from src.core.tracking.session_manager import SessionManager

        reports_dir = tmp_path / "reports"
        reports_dir.mkdir()

        config = Configuration()
        generator = ReportGenerator(reports_dir=reports_dir)

        # Generate first report
        manager1 = SessionManager(config=config)
        session_id1 = manager1.start_session(
            project_name="test-1", project_path="/path/1"
        )
        manager1.end_session(session_id1)
        report1_path = generator.generate_report(manager1.get_session(session_id1))

        # Wait briefly to ensure different timestamp
        time.sleep(0.1)

        # Generate second report
        manager2 = SessionManager(config=config)
        session_id2 = manager2.start_session(
            project_name="test-2", project_path="/path/2"
        )
        manager2.end_session(session_id2)
        report2_path = generator.generate_report(manager2.get_session(session_id2))

        # Verify both files exist with different names
        assert report1_path.exists()
        assert report2_path.exists()
        assert report1_path != report2_path

        # Verify both have content
        assert len(report1_path.read_text()) > 100
        assert len(report2_path.read_text()) > 100

    def test_report_generation_with_interactions(self, tmp_path: Path) -> None:
        """Test report accurately reflects session with multiple interactions."""
        from src.core.models.config import Configuration
        from src.core.reporting.generator import ReportGenerator
        from src.core.tracking.capture import InteractionCapture
        from src.core.tracking.session_manager import SessionManager

        reports_dir = tmp_path / "reports"
        reports_dir.mkdir()

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )

        capture = InteractionCapture(session_manager=manager)

        # Add 10 interactions with varying token counts
        for i in range(10):
            capture.capture(
                session_id=session_id,
                model="gpt-4-turbo",
                vendor="openai",
                interaction_type="completion",
                prompt_tokens=100 + (i * 10),
                completion_tokens=50 + (i * 5),
                file_path=f"/test/file{i}.py",
            )

        manager.end_session(session_id)

        generator = ReportGenerator(reports_dir=reports_dir)
        report_path = generator.generate_report(manager.get_session(session_id))

        report_content = report_path.read_text()

        # Verify report reflects actual data
        assert "10" in report_content  # 10 interactions
        assert "$" in report_content  # Cost should be present
        assert "kWh" in report_content  # Energy should be present
        assert "kg CO₂e" in report_content or "kg CO2e" in report_content  # Carbon
        assert "L" in report_content  # Water (liters)

        # Verify metrics are non-zero
        metrics = manager.get_session_metrics(session_id)
        assert metrics["total_cost_usd"] > 0
        assert metrics["total_energy_kwh"] > 0
        assert metrics["total_carbon_kg_co2e"] > 0
        assert metrics["total_water_liters"] > 0

    def test_report_generation_handles_empty_session(self, tmp_path: Path) -> None:
        """Test report generation succeeds for session with no interactions."""
        from src.core.models.config import Configuration
        from src.core.reporting.generator import ReportGenerator
        from src.core.tracking.session_manager import SessionManager

        reports_dir = tmp_path / "reports"
        reports_dir.mkdir()

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="empty-session", project_path="/path/to/project"
        )
        manager.end_session(session_id)

        generator = ReportGenerator(reports_dir=reports_dir)
        report_path = generator.generate_report(manager.get_session(session_id))

        # Should generate report successfully
        assert report_path.exists()

        report_content = report_path.read_text()

        # Should indicate zero activity
        assert "0" in report_content or "No interactions" in report_content

    def test_report_preserves_session_metadata(self, tmp_path: Path) -> None:
        """Test report includes session metadata like project name and branch."""
        from src.core.models.config import Configuration
        from src.core.reporting.generator import ReportGenerator
        from src.core.tracking.session_manager import SessionManager

        reports_dir = tmp_path / "reports"
        reports_dir.mkdir()

        config = Configuration()
        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="ai-impact-estimator",
            project_path="/path/to/project",
            git_branch="feature/001-report-generation",
        )
        manager.end_session(session_id)

        generator = ReportGenerator(reports_dir=reports_dir)
        report_path = generator.generate_report(manager.get_session(session_id))

        report_content = report_path.read_text()

        # Verify metadata present
        assert "ai-impact-estimator" in report_content
        assert "feature/001-report-generation" in report_content

    def test_report_generation_respects_config_settings(self, tmp_path: Path) -> None:
        """Test report generation uses configuration settings."""
        from src.core.models.config import Configuration
        from src.core.reporting.generator import ReportGenerator
        from src.core.tracking.session_manager import SessionManager

        reports_dir = tmp_path / "reports"
        reports_dir.mkdir()

        config = Configuration()
        # Use custom carbon intensity
        config.carbon_intensity_g_per_kwh = 600.0
        config.carbon_intensity_source = "Test Region High Carbon"

        manager = SessionManager(config=config)
        session_id = manager.start_session(
            project_name="test-project", project_path="/path/to/project"
        )
        manager.end_session(session_id)

        generator = ReportGenerator(reports_dir=reports_dir)
        report_path = generator.generate_report(manager.get_session(session_id))

        report_content = report_path.read_text()

        # Verify configuration reflected in report
        assert "600" in report_content or "600.0" in report_content
        assert "Test Region" in report_content or "carbon" in report_content.lower()
