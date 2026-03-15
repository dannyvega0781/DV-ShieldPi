"""
DV ShieldPi - Report Generator
Generates PDF and DOCX reports
"""

import os
from datetime import datetime

try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False

try:
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False


SEVERITY_COLORS = {
    "OK":       (63, 185, 80),
    "INFO":     (88, 166, 255),
    "WARNING":  (210, 153, 34),
    "CRITICAL": (248, 81, 73),
}


class ReportGenerator:
    def __init__(self, export_path, analyst_name="Security Analyst"):
        self.export_path = export_path
        self.analyst_name = analyst_name
        os.makedirs(export_path, exist_ok=True)

    def _filename(self, host, suffix, ext):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_host = host.replace(".", "_").replace(":", "_")
        return os.path.join(self.export_path, f"DV_ShieldPi_{safe_host}_{suffix}_{ts}.{ext}")

    # ─── PDF ─────────────────────────────────────────────────────────────────

    def generate_pdf(self, host, session_data, audit_results, lynis_data=None,
                     comparison=None, notes="", label="Security Audit Report"):
        if not FPDF_AVAILABLE:
            return None, "fpdf2 not installed. Run: pip install fpdf2"

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        # ── Cover ──────────────────────────────────────────────────────────
        pdf.set_fill_color(13, 17, 23)
        pdf.rect(0, 0, 210, 297, 'F')

        pdf.set_text_color(0, 217, 255)
        pdf.set_font("Courier", "B", 24)
        pdf.set_xy(10, 20)
        pdf.cell(190, 12, "DV ShieldPi", align="C", ln=True)

        pdf.set_font("Courier", "", 14)
        pdf.set_text_color(139, 148, 158)
        pdf.cell(190, 8, "Raspberry Pi Security Hardening Report", align="C", ln=True)

        pdf.set_draw_color(0, 217, 255)
        pdf.set_line_width(0.5)
        pdf.line(20, 45, 190, 45)

        pdf.set_y(55)
        pdf.set_font("Courier", "B", 12)
        pdf.set_text_color(230, 237, 243)
        info_rows = [
            ("Target Host", host),
            ("Report Type", label),
            ("Analyst", self.analyst_name),
            ("Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ]
        for k, v in info_rows:
            pdf.set_text_color(0, 217, 255)
            pdf.cell(50, 8, f"{k}:", ln=False)
            pdf.set_text_color(230, 237, 243)
            pdf.cell(140, 8, str(v), ln=True)

        # Score badge
        if audit_results:
            score = self._calc_score(audit_results)
            pdf.set_y(120)
            pdf.set_font("Courier", "B", 40)
            color = (63, 185, 80) if score >= 70 else (210, 153, 34) if score >= 50 else (248, 81, 73)
            pdf.set_text_color(*color)
            pdf.cell(190, 20, f"Security Score: {score}/100", align="C", ln=True)

        pdf.add_page()
        pdf.set_fill_color(13, 17, 23)
        pdf.rect(0, 0, 210, 297, 'F')

        # ── Executive Summary ──────────────────────────────────────────────
        self._pdf_section_header(pdf, "Executive Summary")
        if audit_results:
            summary = {"OK": 0, "INFO": 0, "WARNING": 0, "CRITICAL": 0}
            for r in audit_results.values():
                s = r.get("severity", "INFO")
                summary[s] = summary.get(s, 0) + 1

            pdf.set_font("Courier", "", 11)
            for sev, count in summary.items():
                color = SEVERITY_COLORS.get(sev, (230, 237, 243))
                pdf.set_text_color(*color)
                icon = {"OK": "[OK]", "INFO": "[INFO]", "WARNING": "[WARN]", "CRITICAL": "[CRIT]"}.get(sev, sev)
                pdf.cell(190, 7, f"  {icon}  {count} checks", ln=True)

        if notes:
            self._pdf_section_header(pdf, "Analyst Notes")
            pdf.set_font("Courier", "", 10)
            pdf.set_text_color(230, 237, 243)
            pdf.multi_cell(190, 6, notes)

        # ── Security Checks ────────────────────────────────────────────────
        if audit_results:
            self._pdf_section_header(pdf, "Security Check Results")
            pdf.set_font("Courier", "", 9)

            by_category = {}
            for cid, r in audit_results.items():
                cat = r.get("category", "Other")
                by_category.setdefault(cat, []).append((cid, r))

            for cat, checks in sorted(by_category.items()):
                pdf.set_text_color(0, 217, 255)
                pdf.set_font("Courier", "B", 10)
                pdf.cell(190, 8, f"  ► {cat}", ln=True)
                pdf.set_font("Courier", "", 9)

                for cid, r in checks:
                    sev = r.get("severity", "INFO")
                    color = SEVERITY_COLORS.get(sev, (230, 237, 243))
                    pdf.set_text_color(*color)
                    icon = {"OK": "[✓]", "WARNING": "[!]", "CRITICAL": "[✗]", "INFO": "[i]"}.get(sev, "[?]")
                    name = r.get("name", cid)
                    out = str(r.get("output", ""))[:80]
                    pdf.cell(10, 6, icon, ln=False)
                    pdf.set_text_color(230, 237, 243)
                    pdf.cell(90, 6, name[:40], ln=False)
                    pdf.set_text_color(139, 148, 158)
                    pdf.cell(90, 6, out, ln=True)

        # ── Lynis ──────────────────────────────────────────────────────────
        if lynis_data:
            self._pdf_section_header(pdf, "Lynis Audit Results")
            pdf.set_font("Courier", "", 10)
            pdf.set_text_color(230, 237, 243)

            hi = lynis_data.get("hardening_index")
            if hi is not None:
                pdf.set_text_color(0, 217, 255)
                pdf.cell(190, 7, f"  Lynis Hardening Index: {hi}/100", ln=True)

            if lynis_data.get("warnings"):
                pdf.set_text_color(248, 81, 73)
                pdf.set_font("Courier", "B", 10)
                pdf.cell(190, 7, f"  Warnings ({len(lynis_data['warnings'])}):", ln=True)
                pdf.set_font("Courier", "", 9)
                for w in lynis_data["warnings"][:15]:
                    pdf.set_text_color(248, 81, 73)
                    pdf.cell(10, 5, "!", ln=False)
                    pdf.set_text_color(230, 237, 243)
                    pdf.multi_cell(180, 5, str(w.get("text", ""))[:120])

            if lynis_data.get("suggestions"):
                pdf.set_text_color(210, 153, 34)
                pdf.set_font("Courier", "B", 10)
                pdf.cell(190, 7, f"  Suggestions ({len(lynis_data['suggestions'])}):", ln=True)
                pdf.set_font("Courier", "", 9)
                for s in lynis_data["suggestions"][:20]:
                    pdf.set_text_color(210, 153, 34)
                    pdf.cell(10, 5, "*", ln=False)
                    pdf.set_text_color(230, 237, 243)
                    pdf.multi_cell(180, 5, str(s.get("text", ""))[:120])

        # ── Before/After ───────────────────────────────────────────────────
        if comparison:
            self._pdf_section_header(pdf, "Before / After Comparison")
            pdf.set_font("Courier", "B", 9)
            pdf.set_text_color(0, 217, 255)
            pdf.cell(80, 7, "Check", ln=False)
            pdf.cell(30, 7, "Before", ln=False)
            pdf.cell(30, 7, "After", ln=False)
            pdf.cell(50, 7, "Status", ln=True)

            pdf.set_font("Courier", "", 9)
            for item in comparison[:30]:
                status = item.get("status", "")
                color = (63, 185, 80) if status == "IMPROVED" else (248, 81, 73) if status == "REGRESSED" else (139, 148, 158)
                pdf.set_text_color(230, 237, 243)
                pdf.cell(80, 6, str(item.get("name", ""))[:35], ln=False)
                sev_b = item.get("before_severity", "N/A")
                sev_a = item.get("after_severity", "N/A")
                pdf.set_text_color(*SEVERITY_COLORS.get(sev_b, (139, 148, 158)))
                pdf.cell(30, 6, sev_b, ln=False)
                pdf.set_text_color(*SEVERITY_COLORS.get(sev_a, (139, 148, 158)))
                pdf.cell(30, 6, sev_a, ln=False)
                pdf.set_text_color(*color)
                pdf.cell(50, 6, status, ln=True)

        filepath = self._filename(host, "report", "pdf")
        pdf.output(filepath)
        return filepath, None

    def _pdf_section_header(self, pdf, title):
        pdf.set_y(pdf.get_y() + 5)
        pdf.set_font("Courier", "B", 13)
        pdf.set_text_color(0, 217, 255)
        pdf.cell(190, 9, f"  {title}", ln=True)
        pdf.set_draw_color(0, 217, 255)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.set_y(pdf.get_y() + 3)

    def _calc_score(self, results):
        score = 100
        for r in results.values():
            sev = r.get("severity", "INFO")
            if sev == "WARNING":
                score -= 5
            elif sev == "CRITICAL":
                score -= 15
        return max(0, min(100, score))

    # ─── DOCX ────────────────────────────────────────────────────────────────

    def generate_docx(self, host, audit_results, notes="", label="Security Audit Report"):
        if not DOCX_AVAILABLE:
            return None, "python-docx not installed. Run: pip install python-docx"

        doc = Document()

        # Title
        title = doc.add_heading("DV ShieldPi", 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        subtitle = doc.add_paragraph(label)
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

        doc.add_paragraph(f"Host: {host}")
        doc.add_paragraph(f"Analyst: {self.analyst_name}")
        doc.add_paragraph(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        doc.add_paragraph("")

        if notes:
            doc.add_heading("Analyst Notes", 2)
            doc.add_paragraph(notes)

        if audit_results:
            doc.add_heading("Security Check Results", 1)
            table = doc.add_table(rows=1, cols=4)
            table.style = "Table Grid"
            hdr = table.rows[0].cells
            hdr[0].text = "Check"
            hdr[1].text = "Category"
            hdr[2].text = "Result"
            hdr[3].text = "Severity"

            for cid, r in audit_results.items():
                row = table.add_row().cells
                row[0].text = r.get("name", cid)
                row[1].text = r.get("category", "")
                row[2].text = str(r.get("output", ""))[:80]
                row[3].text = r.get("severity", "INFO")

        filepath = self._filename(host, "report", "docx")
        doc.save(filepath)
        return filepath, None

    def export_txt(self, host, commands, notes=""):
        """Export command log as plain text."""
        filepath = self._filename(host, "commands", "txt")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"DV ShieldPi - Command Log\n")
            f.write(f"Host: {host}\n")
            f.write(f"Analyst: {self.analyst_name}\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            for cmd in commands:
                f.write(f"[{cmd.get('executed_at', '')}] $ {cmd.get('command', '')}\n")
                f.write(f"{cmd.get('output', '')}\n")
                f.write("-" * 40 + "\n")
            if notes:
                f.write("\n\nNOTES:\n" + notes)
        return filepath
