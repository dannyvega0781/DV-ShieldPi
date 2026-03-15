"""
DV ShieldPi - Lynis Runner and Parser
"""

import re


class LynisParser:
    """Parse Lynis audit output into structured data."""

    def parse(self, raw_output):
        """Parse raw Lynis output into warnings, suggestions, and info."""
        warnings = []
        suggestions = []
        score = None
        hardening_index = None

        lines = raw_output.splitlines()
        current_section = None

        for line in lines:
            line_clean = line.strip()

            # Detect sections
            if "Warnings:" in line or "== Warnings ==" in line:
                current_section = "warnings"
            elif "Suggestions:" in line or "== Suggestions ==" in line:
                current_section = "suggestions"
            elif "Hardening index" in line:
                current_section = None
                match = re.search(r'(\d+)', line)
                if match:
                    hardening_index = int(match.group(1))

            # Parse warnings
            if current_section == "warnings" and line_clean.startswith("!"):
                text = line_clean.lstrip("! ").strip()
                if text and len(text) > 5:
                    warnings.append({
                        "text": text,
                        "severity": "CRITICAL",
                    })

            # Parse suggestions
            elif current_section == "suggestions" and line_clean.startswith("*"):
                text = line_clean.lstrip("* ").strip()
                if text and len(text) > 5:
                    # Extract test ID if present [TEST-1234]
                    test_id = ""
                    match = re.search(r'\[([A-Z]+-\d+)\]', text)
                    if match:
                        test_id = match.group(1)
                        text = text.replace(f"[{test_id}]", "").strip()
                    suggestions.append({
                        "text": text,
                        "test_id": test_id,
                        "severity": "WARNING",
                    })

        return {
            "warnings": warnings,
            "suggestions": suggestions,
            "hardening_index": hardening_index,
            "total_warnings": len(warnings),
            "total_suggestions": len(suggestions),
            "raw": raw_output,
        }

    def get_score_from_index(self, index):
        """Convert Lynis hardening index (0-100) to letter grade."""
        if index is None:
            return "N/A"
        if index >= 80:
            return "A"
        elif index >= 65:
            return "B"
        elif index >= 50:
            return "C"
        elif index >= 35:
            return "D"
        else:
            return "F"
