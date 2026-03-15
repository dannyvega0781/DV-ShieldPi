"""
DV ShieldPi - Reports Frame
"""

import customtkinter as ctk
import threading
import os
from tkinter import filedialog
from src.utils.constants import COLORS
from src.core.report_generator import ReportGenerator
from src.services.database_service import get_setting


class ReportsFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg_primary"], corner_radius=0)
        self.app = app
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="ew")
        ctk.CTkLabel(bar, text="📄  Reports",
                     font=("Consolas", 18, "bold"), text_color=COLORS["text_primary"]
                     ).pack(side="left")

        # Main
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=1, column=0, padx=20, pady=14, sticky="nsew")
        main.grid_columnconfigure(0, weight=1)
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(0, weight=1)

        # Left: report config
        left = ctk.CTkFrame(main, fg_color=COLORS["bg_secondary"],
                            corner_radius=10, border_width=1,
                            border_color=COLORS["border"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ctk.CTkLabel(left, text="Generate Report",
                     font=("Consolas", 13, "bold"), text_color=COLORS["accent"]
                     ).pack(padx=16, pady=(14, 8), anchor="w")

        ctk.CTkLabel(left, text="Report Title",
                     font=("Consolas", 11), text_color=COLORS["text_secondary"]
                     ).pack(padx=16, anchor="w")
        self.e_title = ctk.CTkEntry(left, placeholder_text="Security Audit Report",
                                    font=("Consolas", 11), height=36,
                                    fg_color=COLORS["bg_tertiary"],
                                    border_color=COLORS["border"],
                                    text_color=COLORS["text_primary"])
        self.e_title.pack(fill="x", padx=16, pady=(2, 8))
        self.e_title.insert(0, "Security Audit Report")

        ctk.CTkLabel(left, text="Analyst Notes",
                     font=("Consolas", 11), text_color=COLORS["text_secondary"]
                     ).pack(padx=16, anchor="w")
        self.notes_box = ctk.CTkTextbox(left, height=120,
                                        font=("Consolas", 11),
                                        fg_color=COLORS["bg_tertiary"],
                                        text_color=COLORS["text_primary"],
                                        border_width=1, border_color=COLORS["border"])
        self.notes_box.pack(fill="x", padx=16, pady=(2, 10))

        # Include options
        ctk.CTkLabel(left, text="Include in report:",
                     font=("Consolas", 11), text_color=COLORS["text_secondary"]
                     ).pack(padx=16, anchor="w")

        self.incl_checks = ctk.CTkCheckBox(left, text="Security Checks",
                                           font=("Consolas", 11),
                                           text_color=COLORS["text_primary"],
                                           fg_color=COLORS["accent"])
        self.incl_checks.pack(padx=20, anchor="w", pady=2)
        self.incl_checks.select()

        self.incl_lynis = ctk.CTkCheckBox(left, text="Lynis Results",
                                          font=("Consolas", 11),
                                          text_color=COLORS["text_primary"],
                                          fg_color=COLORS["accent"])
        self.incl_lynis.pack(padx=20, anchor="w", pady=2)
        self.incl_lynis.select()

        self.incl_compare = ctk.CTkCheckBox(left, text="Before/After Comparison",
                                            font=("Consolas", 11),
                                            text_color=COLORS["text_primary"],
                                            fg_color=COLORS["accent"])
        self.incl_compare.pack(padx=20, anchor="w", pady=2)
        self.incl_compare.select()

        # Buttons
        btns = ctk.CTkFrame(left, fg_color="transparent")
        btns.pack(fill="x", padx=16, pady=14)

        ctk.CTkButton(btns, text="📄  Generate PDF", height=40,
                      font=("Consolas", 12, "bold"),
                      fg_color=COLORS["accent"], hover_color=COLORS["accent_dim"],
                      text_color=COLORS["bg_primary"],
                      command=self._gen_pdf).pack(fill="x", pady=(0, 6))

        ctk.CTkButton(btns, text="📝  Generate DOCX", height=36,
                      font=("Consolas", 11),
                      fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
                      text_color=COLORS["info"],
                      border_width=1, border_color=COLORS["info"],
                      command=self._gen_docx).pack(fill="x", pady=(0, 6))

        ctk.CTkButton(btns, text="📋  Export Command Log", height=36,
                      font=("Consolas", 11),
                      fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
                      text_color=COLORS["text_secondary"],
                      border_width=1, border_color=COLORS["border"],
                      command=self._export_txt).pack(fill="x")

        # Right: recent reports
        right = ctk.CTkFrame(main, fg_color=COLORS["bg_secondary"],
                             corner_radius=10, border_width=1,
                             border_color=COLORS["border"])
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        header_r = ctk.CTkFrame(right, fg_color="transparent")
        header_r.grid(row=0, column=0, padx=16, pady=(14, 8), sticky="ew")

        ctk.CTkLabel(header_r, text="Recent Reports",
                     font=("Consolas", 13, "bold"), text_color=COLORS["accent"]
                     ).pack(side="left")

        ctk.CTkButton(header_r, text="Open Folder", width=100, height=28,
                      font=("Consolas", 10),
                      fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
                      text_color=COLORS["text_secondary"],
                      command=self._open_folder).pack(side="right")

        self.files_scroll = ctk.CTkScrollableFrame(
            right, fg_color=COLORS["bg_tertiary"], corner_radius=6
        )
        self.files_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 14))

        self.status_lbl = ctk.CTkLabel(self, text="",
                                       font=("Consolas", 11),
                                       text_color=COLORS["text_secondary"])
        self.status_lbl.grid(row=2, column=0, padx=20, pady=(0, 10))

        self._refresh_files()

    def _get_reporter(self):
        export_path = get_setting("export_path", "data/reports")
        analyst = get_setting("analyst_name", "Analyst")
        return ReportGenerator(export_path, analyst)

    def _get_notes(self):
        return self.notes_box.get("1.0", "end").strip()

    def _gen_pdf(self):
        host = self.app.current_host_display
        checks = self.app.current_audit_results if self.incl_checks.get() else None
        lynis = self.app.lynis_results if self.incl_lynis.get() else None
        comp = getattr(self.app, "_last_comparison", None) if self.incl_compare.get() else None

        self.status_lbl.configure(text="⏳ Generating PDF...", text_color=COLORS["info"])

        def gen():
            rep = self._get_reporter()
            path, err = rep.generate_pdf(
                host, {}, checks, lynis, comp,
                notes=self._get_notes(),
                label=self.e_title.get()
            )
            self.after(0, lambda: self._on_generated(path, err))

        threading.Thread(target=gen, daemon=True).start()

    def _gen_docx(self):
        host = self.app.current_host_display
        checks = self.app.current_audit_results if self.incl_checks.get() else None

        self.status_lbl.configure(text="⏳ Generating DOCX...", text_color=COLORS["info"])

        def gen():
            rep = self._get_reporter()
            path, err = rep.generate_docx(host, checks, notes=self._get_notes(),
                                          label=self.e_title.get())
            self.after(0, lambda: self._on_generated(path, err))

        threading.Thread(target=gen, daemon=True).start()

    def _export_txt(self):
        from src.services.database_service import get_commands_for_session
        if not self.app.session_id:
            self.app.show_toast("No active session", "warning"); return
        cmds = get_commands_for_session(self.app.session_id)
        rep = self._get_reporter()
        path = rep.export_txt(self.app.current_host_display, cmds, self._get_notes())
        self._on_generated(path, None)

    def _on_generated(self, path, err):
        if err:
            self.status_lbl.configure(text=f"✗ {err}", text_color=COLORS["critical"])
            self.app.show_toast(f"Error: {err}", "error")
        else:
            fname = os.path.basename(path)
            self.status_lbl.configure(text=f"✓ Saved: {fname}", text_color=COLORS["ok"])
            self.app.show_toast(f"Report saved: {fname}", "ok")
            self._refresh_files()

    def _refresh_files(self):
        for w in self.files_scroll.winfo_children():
            w.destroy()

        export_path = get_setting("export_path", "data/reports")
        if not os.path.exists(export_path):
            ctk.CTkLabel(self.files_scroll, text="No reports yet.",
                         font=("Consolas", 11), text_color=COLORS["text_dim"]).pack(pady=10)
            return

        files = sorted(
            [f for f in os.listdir(export_path) if f.startswith("DV_")],
            reverse=True
        )[:20]

        if not files:
            ctk.CTkLabel(self.files_scroll, text="No reports yet.",
                         font=("Consolas", 11), text_color=COLORS["text_dim"]).pack(pady=10)
            return

        for fname in files:
            ext = fname.split(".")[-1].upper()
            color = COLORS["accent"] if ext == "PDF" else COLORS["info"] if ext == "DOCX" else COLORS["text_dim"]
            row = ctk.CTkFrame(self.files_scroll, fg_color=COLORS["bg_card"], corner_radius=6)
            row.pack(fill="x", pady=2)
            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(row, text=ext, font=("Consolas", 9, "bold"),
                         text_color=color, width=40).grid(row=0, column=0, padx=8, pady=8)
            ctk.CTkLabel(row, text=fname, font=("Consolas", 10),
                         text_color=COLORS["text_primary"], anchor="w"
                         ).grid(row=0, column=1, padx=4, sticky="w")

    def _open_folder(self):
        path = get_setting("export_path", "data/reports")
        if os.path.exists(path):
            os.startfile(path) if os.name == "nt" else os.system(f"xdg-open '{path}'")

    def on_show(self):
        self._refresh_files()
