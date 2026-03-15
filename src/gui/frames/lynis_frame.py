"""
DV ShieldPi - Lynis Audit Frame
"""

import customtkinter as ctk
import threading
from src.utils.constants import COLORS
from src.core.lynis_runner import LynisParser
from src.services.database_service import save_audit


class LynisFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg_primary"], corner_radius=0)
        self.app = app
        self.parser = LynisParser()
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Title
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="ew")
        bar.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(bar, text="🔍  Lynis Audit",
                     font=("Consolas", 18, "bold"), text_color=COLORS["text_primary"]
                     ).grid(row=0, column=0, sticky="w")

        # Control panel
        ctrl = ctk.CTkFrame(self, fg_color=COLORS["bg_secondary"],
                            corner_radius=10, border_width=1,
                            border_color=COLORS["border"])
        ctrl.grid(row=1, column=0, padx=20, pady=12, sticky="ew")

        ctk.CTkLabel(ctrl, text="Lynis Control",
                     font=("Consolas", 12, "bold"), text_color=COLORS["accent"]
                     ).grid(row=0, column=0, padx=14, pady=(10, 4), sticky="w", columnspan=6)

        # Status indicator
        self.lynis_status = ctk.CTkLabel(ctrl, text="● Status unknown",
                                         font=("Consolas", 11),
                                         text_color=COLORS["text_dim"])
        self.lynis_status.grid(row=1, column=0, padx=14, pady=(0, 10), sticky="w")

        # Password field (needed for sudo)
        ctk.CTkLabel(ctrl, text="Sudo Password:",
                     font=("Consolas", 11), text_color=COLORS["text_secondary"]
                     ).grid(row=1, column=1, padx=8, pady=(0, 10))
        self.sudo_entry = ctk.CTkEntry(ctrl, show="*", width=160,
                                       font=("Consolas", 11), height=32,
                                       fg_color=COLORS["bg_tertiary"],
                                       border_color=COLORS["border"],
                                       text_color=COLORS["text_primary"],
                                       placeholder_text="sudo password")
        self.sudo_entry.grid(row=1, column=2, padx=6, pady=(0, 10))

        btns = [
            ("Check Lynis", self._check_lynis, COLORS["info"]),
            ("Install Lynis", self._install_lynis, COLORS["warning"]),
            ("Quick Audit", self._run_quick, COLORS["accent"]),
            ("Full Audit", self._run_full, COLORS["ok"]),
        ]
        for i, (label, cmd, color) in enumerate(btns):
            ctk.CTkButton(ctrl, text=label, height=32, width=120,
                          font=("Consolas", 10, "bold"),
                          fg_color=COLORS["bg_card"],
                          hover_color=COLORS["bg_hover"],
                          text_color=color,
                          border_width=1, border_color=color,
                          command=cmd
                          ).grid(row=1, column=3 + i, padx=4, pady=(0, 10))

        ctrl.grid_columnconfigure(0, weight=1)

        # Results area
        self.grid_rowconfigure(2, weight=1)
        results_area = ctk.CTkFrame(self, fg_color="transparent")
        results_area.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        results_area.grid_columnconfigure(0, weight=1)
        results_area.grid_columnconfigure(1, weight=1)
        results_area.grid_rowconfigure(0, weight=1)

        # Summary panel
        summary_frame = ctk.CTkFrame(results_area, fg_color=COLORS["bg_secondary"],
                                     corner_radius=10, border_width=1,
                                     border_color=COLORS["border"])
        summary_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        summary_frame.grid_rowconfigure(1, weight=1)
        summary_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(summary_frame, text="Audit Summary",
                     font=("Consolas", 12, "bold"), text_color=COLORS["accent"]
                     ).grid(row=0, column=0, padx=14, pady=(12, 6), sticky="w")

        self.summary_scroll = ctk.CTkScrollableFrame(
            summary_frame, fg_color=COLORS["bg_tertiary"], corner_radius=6
        )
        self.summary_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Raw output
        raw_frame = ctk.CTkFrame(results_area, fg_color=COLORS["bg_secondary"],
                                 corner_radius=10, border_width=1,
                                 border_color=COLORS["border"])
        raw_frame.grid(row=0, column=1, sticky="nsew")
        raw_frame.grid_rowconfigure(1, weight=1)
        raw_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(raw_frame, text="Raw Output",
                     font=("Consolas", 12, "bold"), text_color=COLORS["accent"]
                     ).grid(row=0, column=0, padx=14, pady=(12, 6), sticky="w")

        self.raw_output = ctk.CTkTextbox(
            raw_frame, font=("Courier New", 10),
            fg_color=COLORS["bg_tertiary"], text_color=COLORS["text_secondary"],
            corner_radius=6, state="disabled"
        )
        self.raw_output.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        self._set_placeholder()

    def _set_placeholder(self):
        for w in self.summary_scroll.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.summary_scroll,
                     text="Run a Lynis audit to see results.",
                     font=("Consolas", 11), text_color=COLORS["text_dim"]
                     ).pack(pady=20)

    def _set_status(self, text, color):
        self.lynis_status.configure(text=text, text_color=color)

    def _check_lynis(self):
        if not self.app.ssh.connected:
            self.app.show_toast("Not connected", "error"); return

        def check():
            installed = self.app.ssh.check_lynis()
            msg = "● Lynis installed" if installed else "● Lynis NOT installed"
            color = COLORS["ok"] if installed else COLORS["critical"]
            self.after(0, lambda: self._set_status(msg, color))

        threading.Thread(target=check, daemon=True).start()

    def _install_lynis(self):
        if not self.app.ssh.connected:
            self.app.show_toast("Not connected", "error"); return
        pwd = self.sudo_entry.get()
        if not pwd:
            self.app.show_toast("Enter sudo password", "warning"); return

        self._set_status("● Installing Lynis...", COLORS["info"])

        def install():
            out, err = self.app.ssh.install_lynis(pwd)
            ok = "lynis" in out.lower() or not err
            msg = "● Lynis installed successfully" if ok else f"● Install failed: {err[:50]}"
            color = COLORS["ok"] if ok else COLORS["critical"]
            self.after(0, lambda: self._set_status(msg, color))

        threading.Thread(target=install, daemon=True).start()

    def _run_quick(self):
        self._run_audit(quick=True)

    def _run_full(self):
        self._run_audit(quick=False)

    def _run_audit(self, quick=True):
        if not self.app.ssh.connected:
            self.app.show_toast("Not connected", "error"); return
        pwd = self.sudo_entry.get()
        if not pwd:
            self.app.show_toast("Enter sudo password to run Lynis", "warning"); return

        label = "Quick" if quick else "Full"
        self._set_status(f"● Running {label} Lynis audit...", COLORS["info"])
        self._set_raw("Running Lynis audit, please wait...")

        def run():
            if quick:
                raw, dur = self.app.ssh.run_lynis_quick(pwd)
            else:
                raw, dur = self.app.ssh.run_lynis_full(pwd)
            parsed = self.parser.parse(raw)
            self.app.lynis_results = parsed
            self.after(0, lambda: self._display_results(parsed, raw, dur))

        threading.Thread(target=run, daemon=True).start()

    def _display_results(self, parsed, raw, dur):
        for w in self.summary_scroll.winfo_children():
            w.destroy()

        hi = parsed.get("hardening_index")
        grade = self.parser.get_score_from_index(hi)
        color = COLORS["ok"] if hi and hi >= 65 else COLORS["warning"] if hi and hi >= 40 else COLORS["critical"]

        if hi is not None:
            self._set_status(f"● Audit complete — Hardening Index: {hi}/100 (Grade {grade})", color)
            score_card = ctk.CTkFrame(self.summary_scroll, fg_color=COLORS["bg_card"],
                                      corner_radius=8, border_width=1,
                                      border_color=color)
            score_card.pack(fill="x", pady=4)
            ctk.CTkLabel(score_card, text=f"Lynis Score: {hi}/100   Grade: {grade}",
                         font=("Consolas", 14, "bold"), text_color=color
                         ).pack(padx=12, pady=10)
        else:
            self._set_status("● Audit complete", COLORS["ok"])

        # Warnings
        warnings = parsed.get("warnings", [])
        if warnings:
            ctk.CTkLabel(self.summary_scroll,
                         text=f"⚠  Warnings ({len(warnings)})",
                         font=("Consolas", 12, "bold"), text_color=COLORS["critical"]
                         ).pack(padx=8, pady=(8, 2), anchor="w")
            for w in warnings:
                card = ctk.CTkFrame(self.summary_scroll, fg_color=COLORS["bg_card"],
                                    corner_radius=6, border_width=1,
                                    border_color=COLORS["critical"])
                card.pack(fill="x", pady=2)
                ctk.CTkLabel(card, text=f"! {w['text']}", font=("Consolas", 10),
                             text_color=COLORS["critical"], wraplength=380,
                             anchor="w", justify="left"
                             ).pack(padx=10, pady=6, anchor="w")

        # Suggestions
        suggestions = parsed.get("suggestions", [])
        if suggestions:
            ctk.CTkLabel(self.summary_scroll,
                         text=f"★  Suggestions ({len(suggestions)})",
                         font=("Consolas", 12, "bold"), text_color=COLORS["warning"]
                         ).pack(padx=8, pady=(10, 2), anchor="w")
            for s in suggestions[:25]:
                card = ctk.CTkFrame(self.summary_scroll, fg_color=COLORS["bg_card"],
                                    corner_radius=6)
                card.pack(fill="x", pady=2)
                txt = s["text"]
                if s.get("test_id"):
                    txt = f"[{s['test_id']}] {txt}"
                ctk.CTkLabel(card, text=f"* {txt}", font=("Consolas", 10),
                             text_color=COLORS["warning"], wraplength=380,
                             anchor="w", justify="left"
                             ).pack(padx=10, pady=5, anchor="w")

        self._set_raw(raw)

        # Save audit
        if self.app.session_id:
            save_audit(self.app.session_id, "lynis",
                       {"hardening_index": hi, "warnings": warnings, "suggestions": suggestions},
                       hi or 0, "Lynis Audit")
        self.app.show_toast("Lynis audit complete!", "ok")

    def _set_raw(self, text):
        self.raw_output.configure(state="normal")
        self.raw_output.delete("1.0", "end")
        self.raw_output.insert("end", text)
        self.raw_output.configure(state="disabled")
