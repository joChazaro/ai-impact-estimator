"""
Report template for markdown generation.

Provides utilities for generating properly formatted markdown.
"""


class ReportTemplate:
    """Markdown template generator."""

    def generate_header(self, text: str, level: int = 1) -> str:
        """
        Generate markdown header.

        Args:
            text: Header text
            level: Header level (1-6)

        Returns:
            Formatted header string
        """
        return f"{'#' * level} {text}"

    def bold(self, text: str) -> str:
        """
        Wrap text in bold formatting.

        Args:
            text: Text to make bold

        Returns:
            Bold formatted text
        """
        return f"**{text}**"

    def generate_table(self, headers: list[str], rows: list[list[str]]) -> str:
        """
        Generate markdown table.

        Args:
            headers: List of column headers
            rows: List of row data (each row is list of values)

        Returns:
            Formatted markdown table
        """
        lines = []

        # Header row
        header_line = "| " + " | ".join(headers) + " |"
        lines.append(header_line)

        # Separator row
        separator = "| " + " | ".join(["---" for _ in headers]) + " |"
        lines.append(separator)

        # Data rows
        for row in rows:
            row_line = "| " + " | ".join(str(cell) for cell in row) + " |"
            lines.append(row_line)

        return "\n".join(lines)

    def generate_list(self, items: list[str], numbered: bool = False) -> str:
        """
        Generate markdown list.

        Args:
            items: List items
            numbered: Use numbered list if True, bullet list if False

        Returns:
            Formatted markdown list
        """
        lines = []
        for i, item in enumerate(items, 1):
            if numbered:
                lines.append(f"{i}. {item}")
            else:
                lines.append(f"- {item}")
        return "\n".join(lines)

    def generate_code_block(self, code: str, language: str = "") -> str:
        """
        Generate code block with syntax highlighting hint.

        Args:
            code: Code content
            language: Language hint for syntax highlighting

        Returns:
            Formatted code block
        """
        return f"```{language}\n{code}\n```"

    def escape_markdown(self, text: str) -> str:
        """
        Escape special markdown characters if needed.

        Args:
            text: Text to escape

        Returns:
            Text with markdown-safe formatting

        Note:
            Most characters ($, &, %) are safe in markdown body text.
            Only escape when necessary (e.g., inside links).
        """
        # In body text, most chars are safe
        # Only escape asterisks and underscores if they might cause formatting issues
        return text

    def format_duration(self, seconds: int) -> str:
        """
        Format duration as human-readable string.

        Args:
            seconds: Duration in seconds

        Returns:
            Formatted duration (e.g., "2h 30m", "45m 23s")
        """
        if seconds < 60:
            return f"{seconds}s"

        minutes = seconds // 60
        remaining_seconds = seconds % 60

        if minutes < 60:
            if remaining_seconds > 0:
                return f"{minutes}m {remaining_seconds}s"
            return f"{minutes}m"

        hours = minutes // 60
        remaining_minutes = minutes % 60

        if remaining_minutes > 0:
            return f"{hours}h {remaining_minutes}m"
        return f"{hours}h"

    def format_number(self, number: int | float) -> str:
        """
        Format large numbers with thousands separators.

        Args:
            number: Number to format

        Returns:
            Formatted number with commas
        """
        if isinstance(number, float):
            # For floats, format with 2 decimal places first
            return f"{number:,.2f}".rstrip('0').rstrip('.')
        return f"{number:,}"

    def format_currency(self, amount: float) -> str:
        """
        Format currency value.

        Args:
            amount: Amount in USD

        Returns:
            Formatted currency string (e.g., "$12.45")
        """
        return f"${amount:.2f}"
