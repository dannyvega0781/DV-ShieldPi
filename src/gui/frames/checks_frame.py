"""
DV ShieldPi - Security Checks Frame
"""

import customtkinter as ctk
import threading
from src.utils.constants import COLORS, SEVERITY, RECOMMENDATIONS
from src.core.security_checks import SecurityChecker
from src.services.database_service import save_audit


class ChecksFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg_primary"], corner_radius=0)
        self.app = app
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Title bar
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="ew")
        bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(bar, text="🛡  Security Checks",
                     font=("Consolas", 18, "bold"), text_color=COLORS["text_primary"]
                     ).grid(row=0, column=0, sticky="w")

        btn_row = ctk.CTkFrame(bar, fg_color="transparent")
        btn_row.grid(row=0, column=1, sticky="e")

        self.run_btn = ctk.CTkButton(
            btn_row, text="▶  Run All Checks", height=36,
            font=("Consolas", 12, "bold"),
            fg_color=COLORS["accent"], hover_color=COLORS["accent_dim"],
            text_color=COLORS["bg_primary"],
            command=self._run_all
        )
        self.run_btn.pack(side="left", padx=4)

        ctk.CTkButton(
            btn_row, text="Save as Baseline", height=36,
            font=("Consolas", 11),
            fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
            text_color=COLORS["info"],
            border_width=1, border_color=COLORS["info"],
            command=self._save_baseline
        ).pack(side="left", padx=4)

        # Score row
        score_row = ctk.CTkFrame(self, fg_color="transparent")
        score_row.grid(row=1, column=0, padx=20, pady=8, sticky="ew")
        score_row.grid_columnconfigure(4, weight=1)

        self.score_lbl = ctk.CTkLabel(score_row, text="Score: —",
                                      font=("Consolas", 16, "bold"),
                                      text_color=COLORS["text_dim"])
        self.score_lbl.grid(row=0, column=0, padx=(0, 20))

        self.sev_labels = {}
        for i, sev in enumerate(["OK", "WARNING", "CRITICAL"]):
            color = SEVERITY[sev]["color"]
            lbl = ctk.CTkLabel(score_row, text=f"{sev}: 0",
                               font=("Consolas", 11, "bold"), text_color=color)
            lbl.grid(row=0, column=i + 1, padx=10)
            self.sev_labels[sev] = lbl

        # Progress
        self.progress = ctk.CTkProgressBar(score_row, height=6,
                                           fg_color=COLORS["bg_card"],
                                           progress_color=COLORS["accent"])
        self.progress.grid(row=0, column=4, padx=10, sticky="ew")
        self.progress.set(0)

        # Main: results + recommendations
        self.grid_rowconfigure(2, weight=1)
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        main.grid_columnconfigure(0, weight=2)
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(0, weight=1)

        # Results scrollable
        res_frame = ctk.CTkFrame(main, fg_color=COLORS["bg_secondary"],
                                 corner_radius=10, border_width=1,
                                 border_color=COLORS["border"])
        res_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        res_frame.grid_rowconfigure(1, weight=1)
        res_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(res_frame, text="Check Results",
                     font=("Consolas", 12, "bold"), text_color=COLORS["accent"]
                     ).grid(row=0, column=0, padx=14, pady=10, sticky="w")

        self.results_scroll = ctk.CTkScrollableFrame(
            res_frame, fg_color=COLORS["bg_tertiary"], corner_radius=6
        )
        self.results_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Recommendations panel
        rec_frame = ctk.CTkFrame(main, fg_color=COLORS["bg_secondary"],
                                 corner_radius=10, border_width=1,
                                 border_color=COLORS["border"])
        rec_frame.grid(row=0, column=1, sticky="nsew")
        rec_frame.grid_rowconfigure(1, weight=1)
        rec_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(rec_frame, text="Recommendations",
                     font=("Consolas", 12, "bold"), text_color=COLORS["accent"]
                     ).grid(row=0, column=0, padx=14, pady=10, sticky="w")

        self.rec_scroll = ctk.CTkScrollableFrame(
            rec_frame, fg_color=COLORS["bg_tertiary"], corner_radius=6
        )
        self.rec_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        self._show_placeholder()

    def _show_placeholder(self):
        for w in self.results_scroll.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.results_scroll,
                     text="Run security checks to see results here.",
                     font=("Consolas", 11), text_color=COLORS["text_dim"]
                     ).pack(pady=20)

    def _run_all(self):
        if not self.app.ssh.connected:
            self.app.show_toast("Not connected", "error")
            return

        self.run_btn.configure(state="disabled", text="Running...")
        for w in self.results_scroll.winfo_children():
            w.destroy()
        for w in self.rec_scroll.winfo_children():
            w.destroy()

        checker = SecurityChecker(self.app.ssh)
        results = {}

        def run():
            def on_check(done, total, name, result):
                pct = done / total
                self.after(0, lambda: self._on_check_done(result, pct))

            r = checker.run_all_checks(callback=on_check)
            self.after(0, lambda: self._on_all_done(r))

        threading.Thread(target=run, daemon=True).start()

    def _on_check_done(self, result, pct):
        self.progress.set(pct)
        self._add_result_row(result)

    def _add_result_row(self, r):
        sev = r.get("severity", "INFO")
        color = SEVERITY.get(sev, {}).get("color", COLORS["text_secondary"])
        icon = SEVERITY.get(sev, {}).get("icon", "?")

        row = ctk.CTkFrame(self.results_scroll, fg_color=COLORS["bg_card"],
                           corner_radius=6)
        row.pack(fill="x", pady=2)
        row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row, text=icon, font=("Consolas", 14, "bold"),
                     text_color=color, width=30).grid(row=0, column=0, padx=8, pady=6)

        ctk.CTkLabel(row, text=r.get("name", ""),
                     font=("Consolas", 11, "bold"), text_color=COLORS["text_primary"],
                     anchor="w").grid(row=0, column=1, sticky="w", padx=4)

        out = str(r.get("output", ""))[:80]
        ctk.CTkLabel(row, text=out, font=("Courier New", 10),
                     text_color=COLORS["text_secondary"], anchor="w",
                     wraplength=400).grid(row=1, column=1, sticky="w", padx=4, pady=(0, 6))

        cat = r.get("category", "")
        ctk.CTkLabel(row, text=cat, font=("Consolas", 9),
                     text_color=COLORS["text_dim"]).grid(row=0, column=2, padx=8)

    def _on_all_done(self, results):
        self.app.current_audit_results = results
        self.run_btn.configure(state="normal", text="▶  Run All Checks")
        self.progress.set(1)

        checker = SecurityChecker(self.app.ssh)
        score = checker.calculate_score(results)
        summary = checker.get_summary(results)

        color = COLORS["ok"] if score >= 70 else COLORS["warning"] if score >= 50 else COLORS["critical"]
        self.score_lbl.configure(text=f"Score: {score}/100", text_color=color)

        for sev, lbl in self.sev_labels.items():
            lbl.configure(text=f"{sev}: {summary.get(sev, 0)}")

        # Save to DB
        if self.app.session_id:
            save_audit(self.app.session_id, "security_checks", results, score, "Security Checks")

        # Build recommendations
        self._build_recommendations(results)
        self.app.show_toast(f"Checks complete. Score: {score}/100",
                            "ok" if score >= 70 else "warning")

    def _build_recommendations(self, results):
        for w in self.rec_scroll.winfo_children():
            w.destroy()

        shown = 0
        for rec_id, rec in RECOMMENDATIONS.items():
            sev = rec["severity"]
            color = SEVERITY.get(sev, {}).get("color", COLORS["warning"])

            card = ctk.CTkFrame(self.rec_scroll, fg_color=COLORS["bg_card"],
                                corner_radius=6, border_width=1,
                                border_color=color)
            card.pack(fill="x", pady=3)

            ctk.CTkLabel(card, text=rec["title"],
                         font=("Consolas", 11, "bold"), text_color=color
                         ).pack(padx=10, pady=(8, 2), anchor="w")
            ctk.CTkLabel(card, text=rec["desc"],
                         font=("Consolas", 10), text_color=COLORS["text_secondary"],
                         wraplength=280, anchor="w", justify="left"
                         ).pack(padx=10, pady=(0, 4), anchor="w")

            fix_frame = ctk.CTkFrame(card, fg_color=COLORS["bg_tertiary"], corner_radius=4)
            fix_frame.pack(fill="x", padx=10, pady=(0, 6))
            ctk.CTkLabel(fix_frame, text=rec["fix"],
                         font=("Courier New", 9), text_color=COLORS["ok"],
                         wraplength=260, justify="left"
                         ).pack(padx=8, pady=4, anchor="w")
            shown += 1

        if shown == 0:
            ctk.CTkLabel(self.rec_scroll, text="✓ No recommendations at this time.",
                         font=("Consolas", 11), text_color=COLORS["ok"]).pack(pady=20)

    def _save_baseline(self):
        if not self.app.current_audit_results:
            self.app.show_toast("Run checks first", "warning")
            return
        self.app.baseline_results = dict(self.app.current_audit_results)
        self.app.show_toast("✓ Baseline saved! Apply hardening then run checks again.", "ok")

    def on_show(self):
        pass
