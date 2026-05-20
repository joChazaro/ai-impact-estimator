"""
Unit tests for reporting functionality.

Tests verify contextual comparisons and markdown generation.
"""

import pytest


class TestContextualComparisons:
    """Unit tests for contextual comparison calculations (T056)."""

    def test_cost_comparison_to_coffee(self) -> None:
        """Test cost converted to cups of coffee equivalent."""
        from src.core.reporting.comparisons import cost_to_coffee_cups

        # $5 ≈ 1 cup of coffee at a café
        cups = cost_to_coffee_cups(5.0)
        assert abs(cups - 1.0) < 0.2, f"Expected ~1 cup, got {cups}"

        cups = cost_to_coffee_cups(10.0)
        assert abs(cups - 2.0) < 0.2, f"Expected ~2 cups, got {cups}"

    def test_energy_comparison_to_laptop_hours(self) -> None:
        """Test energy converted to laptop runtime hours."""
        from src.core.reporting.comparisons import energy_to_laptop_hours

        # Typical laptop consumes ~30W = 0.03kW
        # 1 kWh = 33.3 hours of laptop runtime
        hours = energy_to_laptop_hours(1.0)
        assert 30 <= hours <= 40, f"Expected 30-40 hours, got {hours}"

        hours = energy_to_laptop_hours(2.0)
        assert 60 <= hours <= 80, f"Expected 60-80 hours, got {hours}"

    def test_energy_comparison_to_smartphone_charges(self) -> None:
        """Test energy converted to smartphone charge cycles."""
        from src.core.reporting.comparisons import energy_to_smartphone_charges

        # Smartphone battery ~15Wh = 0.015kWh
        # 1 kWh = ~67 full charges
        charges = energy_to_smartphone_charges(1.0)
        assert 60 <= charges <= 75, f"Expected 60-75 charges, got {charges}"

    def test_carbon_comparison_to_driving_miles(self) -> None:
        """Test carbon emissions converted to driving distance."""
        from src.core.reporting.comparisons import carbon_to_driving_miles

        # Average car: ~0.4 kg CO2e per mile
        # 1 kg CO2e = ~2.5 miles
        miles = carbon_to_driving_miles(1.0)
        assert 2.0 <= miles <= 3.0, f"Expected 2-3 miles, got {miles}"

        miles = carbon_to_driving_miles(0.5)
        assert 1.0 <= miles <= 1.5, f"Expected 1-1.5 miles, got {miles}"

    def test_carbon_comparison_to_tree_absorption(self) -> None:
        """Test carbon emissions converted to tree absorption years."""
        from src.core.reporting.comparisons import carbon_to_tree_years

        # One tree absorbs ~20 kg CO2 per year
        # 1 kg CO2e = 0.05 tree-years
        tree_years = carbon_to_tree_years(20.0)
        assert abs(tree_years - 1.0) < 0.1, f"Expected ~1 tree-year, got {tree_years}"

    def test_water_comparison_to_toilet_flushes(self) -> None:
        """Test water consumption converted to toilet flushes."""
        from src.core.reporting.comparisons import water_to_toilet_flushes

        # Modern toilet: ~6 liters per flush
        flushes = water_to_toilet_flushes(6.0)
        assert abs(flushes - 1.0) < 0.2, f"Expected ~1 flush, got {flushes}"

        flushes = water_to_toilet_flushes(12.0)
        assert abs(flushes - 2.0) < 0.2, f"Expected ~2 flushes, got {flushes}"

    def test_water_comparison_to_shower_minutes(self) -> None:
        """Test water consumption converted to shower duration."""
        from src.core.reporting.comparisons import water_to_shower_minutes

        # Typical shower: ~9 liters per minute
        minutes = water_to_shower_minutes(9.0)
        assert abs(minutes - 1.0) < 0.2, f"Expected ~1 minute, got {minutes}"

    def test_tokens_comparison_to_text_pages(self) -> None:
        """Test token count converted to text pages."""
        from src.core.reporting.comparisons import tokens_to_text_pages

        # ~750 words per page, ~1.3 tokens per word
        # ~1000 tokens per page
        pages = tokens_to_text_pages(1000)
        assert abs(pages - 1.0) < 0.2, f"Expected ~1 page, got {pages}"

        pages = tokens_to_text_pages(10000)
        assert abs(pages - 10.0) < 2.0, f"Expected ~10 pages, got {pages}"


class TestMarkdownGeneration:
    """Unit tests for markdown syntax generation (T058)."""

    def test_markdown_table_generation(self) -> None:
        """Test markdown table generation with proper alignment."""
        from src.core.reporting.template import ReportTemplate

        template = ReportTemplate()

        headers = ["Metric", "Value", "Comparison"]
        rows = [
            ["Cost", "$5.00", "1 cup of coffee"],
            ["Energy", "2.0 kWh", "6.7 hours of laptop use"],
        ]

        table_md = template.generate_table(headers, rows)

        # Verify table structure
        assert "| Metric | Value | Comparison |" in table_md
        assert "| Cost | $5.00 | 1 cup of coffee |" in table_md
        assert "| Energy | 2.0 kWh | 6.7 hours of laptop use |" in table_md

        # Verify separator row
        assert "|-----" in table_md or "| ---" in table_md

    def test_markdown_section_header_generation(self) -> None:
        """Test section header generation with proper markdown levels."""
        from src.core.reporting.template import ReportTemplate

        template = ReportTemplate()

        # Level 1 header
        header1 = template.generate_header("Summary", level=1)
        assert header1 == "# Summary"

        # Level 2 header
        header2 = template.generate_header("Details", level=2)
        assert header2 == "## Details"

        # Level 3 header
        header3 = template.generate_header("Subsection", level=3)
        assert header3 == "### Subsection"

    def test_markdown_bold_text_generation(self) -> None:
        """Test bold text wrapping."""
        from src.core.reporting.template import ReportTemplate

        template = ReportTemplate()

        bold_text = template.bold("Important")
        assert bold_text == "**Important**"

    def test_markdown_list_generation(self) -> None:
        """Test bullet list generation."""
        from src.core.reporting.template import ReportTemplate

        template = ReportTemplate()

        items = ["First item", "Second item", "Third item"]
        list_md = template.generate_list(items)

        assert "- First item" in list_md
        assert "- Second item" in list_md
        assert "- Third item" in list_md

    def test_markdown_code_block_generation(self) -> None:
        """Test code block wrapping with language hint."""
        from src.core.reporting.template import ReportTemplate

        template = ReportTemplate()

        code = "print('Hello, world!')"
        code_block = template.generate_code_block(code, language="python")

        assert "```python" in code_block
        assert "print('Hello, world!')" in code_block
        assert "```" in code_block

    def test_markdown_no_special_chars_escaped_incorrectly(self) -> None:
        """Test markdown doesn't double-escape special characters."""
        from src.core.reporting.template import ReportTemplate

        template = ReportTemplate()

        # Text with common special chars should not be corrupted
        text = "This costs $5.00 & includes 100% coverage"
        formatted = template.escape_markdown(text)

        # Should NOT escape these chars (they're safe in markdown body)
        assert "$" in formatted
        assert "&" in formatted
        assert "%" in formatted

    def test_duration_formatting(self) -> None:
        """Test duration formatting to human-readable string."""
        from src.core.reporting.template import ReportTemplate

        template = ReportTemplate()

        # 3 hours 24 minutes = 12240 seconds
        duration = template.format_duration(12240)
        assert "3h" in duration and "24m" in duration

        # 45 minutes 30 seconds = 2730 seconds
        duration = template.format_duration(2730)
        assert "45m" in duration and "30s" in duration

        # Just seconds
        duration = template.format_duration(30)
        assert "30s" in duration

    def test_number_formatting_with_thousands_separators(self) -> None:
        """Test large numbers formatted with commas."""
        from src.core.reporting.template import ReportTemplate

        template = ReportTemplate()

        formatted = template.format_number(1000000)
        assert formatted == "1,000,000"

        formatted = template.format_number(850000)
        assert formatted == "850,000"

    def test_currency_formatting(self) -> None:
        """Test currency values formatted correctly."""
        from src.core.reporting.template import ReportTemplate

        template = ReportTemplate()

        formatted = template.format_currency(12.456)
        assert formatted == "$12.46"

        formatted = template.format_currency(0.05)
        assert formatted == "$0.05"
