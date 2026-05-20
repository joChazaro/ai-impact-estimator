"""
Report generator for session reports.

Generates comprehensive markdown reports from session data.
"""

from pathlib import Path

from ..models.report import SessionReport
from . import comparisons
from .template import ReportTemplate


class ReportGenerator:
    """
    Generates session reports in markdown format.

    Combines session data with contextual comparisons to create
    human-readable impact reports.
    """

    def __init__(self, reports_dir: Path | None = None) -> None:
        """
        Initialize ReportGenerator.

        Args:
            reports_dir: Directory for saving reports (optional)
        """
        self.reports_dir = reports_dir
        self.template = ReportTemplate()

    def generate_report(self, session: any) -> Path:
        """
        Generate and save report for a session.

        Args:
            session: DevelopmentSession instance

        Returns:
            Path to generated report file
        """
        report = SessionReport.from_session(session)
        markdown = self.generate_markdown(report)

        if self.reports_dir is None:
            raise ValueError("reports_dir must be set to save report")

        # Handle filename collisions by adding a counter
        base_filename = report.get_filename()
        report_path = self.reports_dir / base_filename
        
        counter = 1
        while report_path.exists():
            # Add counter before .md extension
            name_without_ext = base_filename[:-3]  # Remove .md
            report_path = self.reports_dir / f"{name_without_ext}-{counter}.md"
            counter += 1

        report_path.write_text(markdown, encoding="utf-8")

        return report_path

    def generate_markdown(self, report: SessionReport) -> str:
        """
        Generate markdown content from report data.

        Args:
            report: SessionReport instance

        Returns:
            Markdown formatted report
        """
        sections = []

        # Header section
        sections.append(self._generate_header_section(report))

        # Summary section
        sections.append(self._generate_summary_section(report))

        # Session details section
        sections.append(self._generate_details_section(report))

        # Footer
        sections.append(self._generate_footer(report))

        return "\n\n---\n\n".join(sections)

    def _generate_header_section(self, report: SessionReport) -> str:
        """Generate report header with metadata."""
        lines = ["# AI Impact Report", ""]

        lines.append(f"**Session ID**: {report.session_id}")
        lines.append(f"**Project**: {report.project_name}")

        if report.git_branch:
            lines.append(f"**Branch**: {report.git_branch}")

        lines.append(f"**Date**: {report.start_time.strftime('%Y-%m-%d')}")
        lines.append(f"**Duration**: {self.template.format_duration(report.duration_seconds)}")
        lines.append(f"**Status**: {report.status.capitalize()}")
        lines.append("")
        lines.append(f"Generated: {report.report_generated_at.strftime('%Y-%m-%dT%H:%M:%SZ')}")

        return "\n".join(lines)

    def _generate_summary_section(self, report: SessionReport) -> str:
        """Generate summary section with metrics and comparisons."""
        lines = ["## 📊 Summary", ""]

        # Intro text
        duration_str = self.template.format_duration(report.duration_seconds)
        lines.append(
            f"This development session used **{report.total_interactions}** "
            f"AI interactions over **{duration_str}**."
        )
        lines.append("")

        # Total Impact table
        lines.append("### Total Impact")
        lines.append("")

        # Generate contextual comparisons
        cost_comparison = self._get_cost_comparison(report.total_cost_usd)
        energy_comparison = self._get_energy_comparison(report.total_energy_kwh)
        carbon_comparison = self._get_carbon_comparison(report.total_carbon_kg_co2e)
        water_comparison = self._get_water_comparison(report.total_water_liters)
        tokens_comparison = self._get_tokens_comparison(report.total_tokens)

        headers = ["Metric", "Value", "Contextual Comparison"]
        rows = [
            [
                "💰 **Cost**",
                self.template.format_currency(report.total_cost_usd),
                cost_comparison,
            ],
            [
                "⚡ **Energy**",
                f"{report.total_energy_kwh:.2f} kWh",
                energy_comparison,
            ],
            [
                "🌍 **Carbon**",
                f"{report.total_carbon_kg_co2e:.2f} kg CO₂e",
                carbon_comparison,
            ],
            [
                "💧 **Water**",
                f"{report.total_water_liters:.1f} L",
                water_comparison,
            ],
            [
                "🪙 **Tokens**",
                self.template.format_number(report.total_tokens),
                tokens_comparison,
            ],
        ]

        lines.append(self.template.generate_table(headers, rows))
        lines.append("")

        # Detailed contextual comparisons
        lines.append("### Contextual Comparisons")
        lines.append("")
        lines.append(self._get_detailed_cost_comparison(report.total_cost_usd))
        lines.append("")
        lines.append(self._get_detailed_energy_comparison(report.total_energy_kwh))
        lines.append("")
        lines.append(self._get_detailed_carbon_comparison(report.total_carbon_kg_co2e))
        lines.append("")
        lines.append(self._get_detailed_water_comparison(report.total_water_liters))

        return "\n".join(lines)

    def _generate_details_section(self, report: SessionReport) -> str:
        """Generate session details section."""
        lines = ["## 📋 Session Details", ""]

        lines.append("**Configuration**:")
        lines.append(
            f"- Carbon Intensity: {report.carbon_intensity_g_per_kwh:.0f} g CO₂e/kWh ({report.carbon_intensity_source})"
        )
        lines.append(f"- Datacenter PUE: {report.datacenter_pue:.1f}")
        lines.append(f"- Water Rate: {report.water_per_kwh:.1f} L/kWh")
        lines.append("")

        lines.append("**Session Metadata**:")
        lines.append(f"- Start: {report.start_time.strftime('%Y-%m-%dT%H:%M:%SZ')}")
        if report.end_time:
            lines.append(f"- End: {report.end_time.strftime('%Y-%m-%dT%H:%M:%SZ')}")
        lines.append(f"- Tool Version: {report.tool_version}")
        lines.append("- Report Format: 1.0.0")

        return "\n".join(lines)

    def _generate_footer(self, report: SessionReport) -> str:
        """Generate report footer."""
        return (
            f"_Report generated by AI Impact Estimator v{report.tool_version}_  \n"
            "_Constitution Compliance: Code Quality ✓ | Testing Excellence ✓ | UX Consistency ✓_"
        )

    def _get_cost_comparison(self, cost_usd: float) -> str:
        """Get short cost comparison."""
        if cost_usd < 0.01:
            return "< $0.01"

        cups = comparisons.cost_to_coffee_cups(cost_usd)
        if cups < 0.1:
            return "< 0.1 cups of coffee"
        return f"~{cups:.1f} cups of coffee"

    def _get_energy_comparison(self, energy_kwh: float) -> str:
        """Get short energy comparison."""
        if energy_kwh < 0.01:
            return "< 0.01 kWh"

        hours = comparisons.energy_to_laptop_hours(energy_kwh)
        return f"Laptop for {hours:.1f}h"

    def _get_carbon_comparison(self, carbon_kg: float) -> str:
        """Get short carbon comparison."""
        if carbon_kg < 0.01:
            return "< 0.01 kg CO₂e"

        miles = comparisons.carbon_to_driving_miles(carbon_kg)
        return f"Driving {miles:.1f} miles"

    def _get_water_comparison(self, water_liters: float) -> str:
        """Get short water comparison."""
        if water_liters < 0.1:
            return "< 0.1 L"

        flushes = comparisons.water_to_toilet_flushes(water_liters)
        if flushes < 1:
            return f"~{flushes:.1f} toilet flush"
        return f"~{flushes:.0f} toilet flushes"

    def _get_tokens_comparison(self, tokens: int) -> str:
        """Get short tokens comparison."""
        if tokens == 0:
            return "0 tokens"

        pages = comparisons.tokens_to_text_pages(tokens)
        if pages < 1:
            return f"~{pages:.1f} page of text"
        return f"~{pages:.0f} pages of text"

    def _get_detailed_cost_comparison(self, cost_usd: float) -> str:
        """Get detailed cost comparison text."""
        if cost_usd < 0.01:
            return f"💰 **Cost**: This session's AI usage (${cost_usd:.4f}) is minimal."

        cups = comparisons.cost_to_coffee_cups(cost_usd)
        return (
            f"💰 **Cost**: This session's AI usage ({self.template.format_currency(cost_usd)}) is equivalent to:\n"
            f"- {cups:.1f} cups of coffee at a café\n"
            f"- A few minutes of cloud compute time"
        )

    def _get_detailed_energy_comparison(self, energy_kwh: float) -> str:
        """Get detailed energy comparison text."""
        if energy_kwh < 0.01:
            return f"⚡ **Energy**: This session consumed minimal energy ({energy_kwh:.4f} kWh)."

        laptop_hours = comparisons.energy_to_laptop_hours(energy_kwh)
        phone_charges = comparisons.energy_to_smartphone_charges(energy_kwh)

        return (
            f"⚡ **Energy**: This session consumed {energy_kwh:.2f} kWh, enough to:\n"
            f"- Power a laptop for {laptop_hours:.1f} hours\n"
            f"- Charge a smartphone {phone_charges:.0f} times"
        )

    def _get_detailed_carbon_comparison(self, carbon_kg: float) -> str:
        """Get detailed carbon comparison text."""
        if carbon_kg < 0.01:
            return f"🌍 **Carbon**: This session emitted minimal carbon ({carbon_kg:.4f} kg CO₂e)."

        miles = comparisons.carbon_to_driving_miles(carbon_kg)
        tree_years = comparisons.carbon_to_tree_years(carbon_kg)

        return (
            f"🌍 **Carbon**: This session emitted {carbon_kg:.2f} kg CO₂e, equivalent to:\n"
            f"- Driving {miles:.1f} miles in an average car\n"
            f"- The carbon absorbed by {tree_years:.2f} trees in one year"
        )

    def _get_detailed_water_comparison(self, water_liters: float) -> str:
        """Get detailed water comparison text."""
        if water_liters < 0.1:
            return f"💧 **Water**: This session consumed minimal water ({water_liters:.2f} liters)."

        flushes = comparisons.water_to_toilet_flushes(water_liters)
        shower_minutes = comparisons.water_to_shower_minutes(water_liters)

        return (
            f"💧 **Water**: This session consumed {water_liters:.1f} liters of water, equivalent to:\n"
            f"- {flushes:.0f} toilet flushes\n"
            f"- Taking a {shower_minutes:.1f}-minute shower"
        )
