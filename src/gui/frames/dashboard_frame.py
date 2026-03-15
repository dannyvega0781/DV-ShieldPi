"""
DV ShieldPi - Dashboard Frame
Main overview screen showing connection status and security score
"""

import customtkinter as ctk
import tkinter as tk
from src.utils.constants import COLORS, FONTS


class DashboardFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg_primary"], corner_radius=0)
        self.app = app
        self._build()

    def _build(self):
        self.grid_columnconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ── Page title ─────────────────────────────────────────────────────
        title_bar = ctk.CTkFrame(self, fg_color="transparent")
        title_bar.grid(row=0, column=0, columnspan=3, padx=20, pady=(20, 0), sticky="ew")

        ctk.CTkLabel(
            title_bar, text="Dashboard",
            font=("Consolas", 20, "bold"), text_color=COLORS["text_primary"]
        ).pack(side="left")

        ctk.CTkLabel(
            title_bar, text="System overview & quick actions",
            font=("Consolas", 11), text_color=COLORS["text_dim"]
        ).pack(side="left", padx=14)

        ctk.CTkButton(
            title_bar, text="↻  Refresh",
            font=("Consolas", 11), width=100, height=30,
            corner_radius=6,
            fg_color=COLORS["bg_card"], text_color=COLORS["accent"],
            hover_color=COLORS["bg_hover"],
            command=self.refresh
        ).pack(side="right")

        # ── Status cards ───────────────────────────────────────────────────
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.grid(row=1, column=0, columnspan=3, padx=20, pady=14, sticky="ew")
        cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.card_widgets = {}
        card_defs = [
            ("status",   "Connection", "●  Offline",    COLORS["critical"]),
            ("score",    "Security Score", "—",         COLORS["text_dim"]),
            ("host",     "Target Host", "—",            COLORS["text_secondary"]),
            ("uptime",   "Uptime", "—",                 COLORS["text_secondary"]),
        ]
        for i, (cid, title, default, color) in enumerate(card_defs):
            card = self._make_card(cards_frame, title, default, color)
            card.grid(row=0, column=i, padx=6, pady=0, sticky="ew")
            self.card_widgets[cid] = card

        # ── System info + Quick actions ────────────────────────────────────
        self.grid_rowconfigure(2, weight=1)

        left = ctk.CTkFrame(self, fg_color=COLORS["bg_secondary"],
                            corner_radius=10, border_width=1,
                            border_color=COLORS["border"])
        left.grid(row=2, column=0, columnspan=2, padx=(20, 8), pady=(0, 20), sticky="nsew")

        ctk.CTkLabel(
            left, text="System Information",
            font=("Consolas", 13, "bold"), text_color=COLORS["accent"]
        ).pack(padx=16, pady=(14, 6), anchor="w")

        self.sysinfo_text = ctk.CTkTextbox(
            left, font=("Courier New", 11),
            fg_color=COLORS["bg_tertiary"], text_color=COLORS["text_primary"],
            wrap="word", state="disabled"
        )
        self.sysinfo_text.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        # Right: Quick actions
        right = ctk.CTkFrame(self, fg_color=COLORS["bg_secondary"],
                             corner_radius=10, border_width=1,
                             border_color=COLORS["border"])
        right.grid(row=2, column=2, padx=(8, 20), pady=(0, 20), sticky="nsew")

        ctk.CTkLabel(
            right, text="Quick Actions",
            font=("Consolas", 13, "bold"), text_color=COLORS["accent"]
        ).pack(padx=16, pady=(14, 10), anchor="w")

        quick_actions = [
            ("⚡  Connect SSH",      lambda: self.app.go_to("ssh")),
            ("🛡  Run Security Checks", lambda: self.app.go_to("checks")),
            ("🔍  Launch Lynis",     lambda: self.app.go_to("lynis")),
            ("⌨  Open Terminal",    lambda: self.app.go_to("terminal")),
            ("⇄  Compare Results",  lambda: self.app.go_to("compare")),
            ("📄  Generate Report",  lambda: self.app.go_to("reports")),
        ]

        for label, cmd in quick_actions:
            ctk.CTkButton(
                right, text=label, anchor="w",
                font=("Consolas", 12), height=38,
                corner_radius=7,
                fg_color=COLORS["bg_card"],
                hover_color=COLORS["bg_hover"],
                text_color=COLORS["text_primary"],
                border_width=1, border_color=COLORS["border"],
                command=cmd
            ).pack(fill="x", padx=14, pady=4)

        self._set_sysinfo("Connect to a Raspberry Pi to see system information here.\n\nGo to ⚡ Connection to get started.")

    def _make_card(self, parent, title, default_val, color):
        card = ctk.CTkFrame(
            parent, fg_color=COLORS["bg_card"],
            corner_radius=10, border_width=1,
            border_color=COLORS["border"]
        )
        ctk.CTkLabel(
            card, text=title,
            font=("Consolas", 10), text_color=COLORS["text_dim"]
        ).pack(padx=14, pady=(12, 2), anchor="w")

        val_label = ctk.CTkLabel(
            card, text=default_val,
            font=("Consolas", 16, "bold"), text_color=color
        )
        val_label.pack(padx=14, pady=(0, 12), anchor="w")
        card._val_label = val_label
        return card

    def _set_card(self, card_id, text, color=None):
        if card_id in self.card_widgets:
            lbl = self.card_widgets[card_id]._val_label
            lbl.configure(text=text)
            if color:
                lbl.configure(text_color=color)

    def _set_sysinfo(self, text):
        self.sysinfo_text.configure(state="normal")
        self.sysinfo_text.delete("1.0", "end")
        self.sysinfo_text.insert("end", text)
        self.sysinfo_text.configure(state="disabled")

    def refresh(self):
        if not self.app.ssh.connected:
            self._set_card("status", "●  Offline", COLORS["critical"])
            self._set_card("score", "—", COLORS["text_dim"])
            self._set_card("host", "—", COLORS["text_secondary"])
            self._set_card("uptime", "—", COLORS["text_secondary"])
            self._set_sysinfo("Not connected.\n\nGo to ⚡ Connection to connect to your Raspberry Pi.")
            return

        # Connected
        self._set_card("status", "●  Connected", COLORS["ok"])
        self._set_card("host", self.app.current_host_display, COLORS["info"])

        # Score
        if self.app.current_audit_results:
            from src.core.security_checks import SecurityChecker
            checker = SecurityChecker(self.app.ssh)
            score = checker.calculate_score(self.app.current_audit_results)
            color = COLORS["ok"] if score >= 70 else COLORS["warning"] if score >= 50 else COLORS["critical"]
            self._set_card("score", f"{score}/100", color)
        else:
            self._set_card("score", "Run audit", COLORS["text_dim"])

        # Fetch system info in background
        def fetch():
            info = self.app.ssh.get_system_info()
            self.after(0, lambda: self._display_sysinfo(info))

        import threading
        threading.Thread(target=fetch, daemon=True).start()

    def _display_sysinfo(self, info):
        self._set_card("uptime", info.get("uptime", "N/A"), COLORS["text_primary"])

        lines = [
            f"  Hostname    :  {info.get('hostname', 'N/A')}",
            f"  OS          :  {info.get('os', 'N/A')}",
            f"  Kernel      :  {info.get('kernel', 'N/A')}",
            f"  IP Address  :  {info.get('ip', 'N/A')}",
            f"  Uptime      :  {info.get('uptime', 'N/A')}",
            f"  CPU Usage   :  {info.get('cpu_usage', 'N/A')}%",
            f"  RAM Usage   :  {info.get('ram', 'N/A')}",
            f"  Disk Usage  :  {info.get('disk', 'N/A')}",
            f"  Temperature :  {info.get('temperature', 'N/A')}",
        ]
        self._set_sysinfo("\n".join(lines))

    def on_show(self):
        self.refresh()
