"""
DV ShieldPi - Before/After Comparison Frame
"""

import customtkinter as ctk
from src.utils.constants import COLORS, SEVERITY
from src.core.security_checks import SecurityChecker


class CompareFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg_primary"], corner_radius=0)
        self.app = app
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Title
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="ew")
        bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(bar, text="⇄  Before / After Comparison",
                     font=("Consolas", 18, "bold"), text_color=COLORS["text_primary"]
                     ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(bar, text="↻  Refresh Comparison", height=36,
                      font=("Consolas", 11),
                      fg_color=COLORS["accent"], hover_color=COLORS["accent_dim"],
                      text_color=COLORS["bg_primary"],
                      command=self._compare
                      ).grid(row=0, column=1, sticky="e")

        # Info cards
        self.grid_rowconfigure(1, weight=0)
        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.grid(row=1, column=0, padx=20, pady=12, sticky="ew")
        cards.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.card_before = self._make_info_card(cards, "Before Score", "—", COLORS["critical"])
        self.card_before.grid(row=0, column=0, padx=4, sticky="ew")
        self.card_after = self._make_info_card(cards, "After Score", "—", COLORS["ok"])
        self.card_after.grid(row=0, column=1, padx=4, sticky="ew")
        self.card_improved = self._make_info_card(cards, "Improved", "—", COLORS["ok"])
        self.card_improved.grid(row=0, column=2, padx=4, sticky="ew")
        self.card_remaining = self._make_info_card(cards, "Still Critical", "—", COLORS["critical"])
        self.card_remaining.grid(row=0, column=3, padx=4, sticky="ew")

        # Table
        self.grid_rowconfigure(2, weight=1)
        table_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_secondary"],
                                   corner_radius=10, border_width=1,
                                   border_color=COLORS["border"])
        table_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        table_frame.grid_rowconfigure(1, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Header
        hdr = ctk.CTkFrame(table_frame, fg_color=COLORS["bg_tertiary"], corner_radius=0)
        hdr.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        hdr.grid_columnconfigure(1, weight=1)

        for i, (text, w) in enumerate([("Status", 80), ("Check", 0), ("Category", 100),
                                        ("Before", 90), ("After", 90)]):
            ctk.CTkLabel(hdr, text=text, font=("Consolas", 11, "bold"),
                         text_color=COLORS["accent"], width=w
                         ).grid(row=0, column=i, padx=10, pady=8, sticky="w")

        self.table_scroll = ctk.CTkScrollableFrame(
            table_frame, fg_color="transparent", corner_radius=0
        )
        self.table_scroll.grid(row=1, column=0, sticky="nsew", padx=6, pady=6)

        self._show_placeholder()

    def _make_info_card(self, parent, title, val, color):
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"],
                            corner_radius=8, border_width=1,
                            border_color=COLORS["border"])
        ctk.CTkLabel(card, text=title, font=("Consolas", 10),
                     text_color=COLORS["text_dim"]).pack(padx=14, pady=(10, 2), anchor="w")
        lbl = ctk.CTkLabel(card, text=val, font=("Consolas", 18, "bold"),
                           text_color=color)
        lbl.pack(padx=14, pady=(0, 10), anchor="w")
        card._lbl = lbl
        card._color = color
        return card

    def _show_placeholder(self):
        for w in self.table_scroll.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.table_scroll,
                     text=(
                         "To use Before/After:\n\n"
                         "1. Run Security Checks before hardening\n"
                         "2. Click 'Save as Baseline' in the Security tab\n"
                         "3. Apply your hardening changes\n"
                         "4. Run Security Checks again\n"
                         "5. Come back here to compare results"
                     ),
                     font=("Consolas", 12), text_color=COLORS["text_dim"],
                     justify="left"
                     ).pack(pady=30, padx=20, anchor="w")

    def _compare(self):
        before = self.app.baseline_results
        after = self.app.current_audit_results

        if not before or not after:
            self.app.show_toast("Need both baseline and current results", "warning")
            return

        checker = SecurityChecker(self.app.ssh)
        comparison = checker.compare_audits(before, after)

        score_before = checker.calculate_score(before)
        score_after = checker.calculate_score(after)
        improved = sum(1 for c in comparison if c["status"] == "IMPROVED")
        remaining = sum(1 for c in comparison if c["after_severity"] == "CRITICAL")

        # Update cards
        c_b = COLORS["ok"] if score_before >= 70 else COLORS["warning"] if score_before >= 50 else COLORS["critical"]
        c_a = COLORS["ok"] if score_after >= 70 else COLORS["warning"] if score_after >= 50 else COLORS["critical"]
        self.card_before._lbl.configure(text=f"{score_before}/100", text_color=c_b)
        self.card_after._lbl.configure(text=f"{score_after}/100", text_color=c_a)
        self.card_improved._lbl.configure(text=str(improved), text_color=COLORS["ok"])
        self.card_remaining._lbl.configure(text=str(remaining),
                                           text_color=COLORS["critical"] if remaining > 0 else COLORS["ok"])

        # Store for report
        self.app._last_comparison = comparison

        # Fill table
        for w in self.table_scroll.winfo_children():
            w.destroy()

        for item in comparison:
            self._add_row(item)

    def _add_row(self, item):
        status = item.get("status", "UNCHANGED")
        status_colors = {
            "IMPROVED": COLORS["ok"],
            "REGRESSED": COLORS["critical"],
            "UNCHANGED": COLORS["text_dim"]
        }
        status_icons = {
            "IMPROVED": "▲ Better",
            "REGRESSED": "▼ Worse",
            "UNCHANGED": "— Same"
        }
        s_color = status_colors.get(status, COLORS["text_dim"])

        row = ctk.CTkFrame(self.table_scroll, fg_color=COLORS["bg_card"],
                           corner_radius=6)
        row.pack(fill="x", pady=2)
        row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row, text=status_icons.get(status, status),
                     font=("Consolas", 10, "bold"), text_color=s_color, width=80
                     ).grid(row=0, column=0, padx=8, pady=8, sticky="w")

        ctk.CTkLabel(row, text=item.get("name", ""),
                     font=("Consolas", 11), text_color=COLORS["text_primary"], anchor="w"
                     ).grid(row=0, column=1, padx=4, sticky="w")

        ctk.CTkLabel(row, text=item.get("category", ""),
                     font=("Consolas", 10), text_color=COLORS["text_dim"], width=100
                     ).grid(row=0, column=2, padx=4)

        for col, sev_key in [(3, "before_severity"), (4, "after_severity")]:
            sev = item.get(sev_key, "N/A")
            color = SEVERITY.get(sev, {}).get("color", COLORS["text_dim"])
            ctk.CTkLabel(row, text=sev, font=("Consolas", 10, "bold"),
                         text_color=color, width=90
                         ).grid(row=0, column=col, padx=6)

    def on_show(self):
        if self.app.baseline_results and self.app.current_audit_results:
            self._compare()
