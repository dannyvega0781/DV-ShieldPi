"""
DV ShieldPi - History / Evidence Frame
"""

import customtkinter as ctk
import json
from src.utils.constants import COLORS
from src.services.database_service import get_all_sessions, get_all_audits, get_all_commands


class HistoryFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg_primary"], corner_radius=0)
        self.app = app
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="ew")
        bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(bar, text="📋  History & Evidence",
                     font=("Consolas", 18, "bold"), text_color=COLORS["text_primary"]
                     ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(bar, text="↻ Refresh", height=32, width=90,
                      font=("Consolas", 11),
                      fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
                      text_color=COLORS["accent"],
                      command=self.on_show
                      ).grid(row=0, column=1, sticky="e")

        # Tabs
        self.tab_view = ctk.CTkTabview(
            self,
            fg_color=COLORS["bg_secondary"],
            segmented_button_fg_color=COLORS["bg_tertiary"],
            segmented_button_selected_color=COLORS["accent"],
            segmented_button_selected_hover_color=COLORS["accent_dim"],
            segmented_button_unselected_color=COLORS["bg_tertiary"],
            segmented_button_unselected_hover_color=COLORS["bg_hover"],
            text_color=COLORS["text_primary"],
            border_width=1, border_color=COLORS["border"],
            corner_radius=10
        )
        self.tab_view.grid(row=1, column=0, padx=20, pady=14, sticky="nsew")

        self.tab_view.add("Sessions")
        self.tab_view.add("Audits")
        self.tab_view.add("Commands")

        self._build_sessions_tab()
        self._build_audits_tab()
        self._build_commands_tab()

    def _build_sessions_tab(self):
        tab = self.tab_view.tab("Sessions")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        self.sessions_scroll = ctk.CTkScrollableFrame(
            tab, fg_color=COLORS["bg_tertiary"], corner_radius=6
        )
        self.sessions_scroll.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

    def _build_audits_tab(self):
        tab = self.tab_view.tab("Audits")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        self.audits_scroll = ctk.CTkScrollableFrame(
            tab, fg_color=COLORS["bg_tertiary"], corner_radius=6
        )
        self.audits_scroll.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

    def _build_commands_tab(self):
        tab = self.tab_view.tab("Commands")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        # Search bar
        search_row = ctk.CTkFrame(tab, fg_color="transparent")
        search_row.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 4))
        search_row.grid_columnconfigure(0, weight=1)

        self.cmd_search = ctk.CTkEntry(search_row, placeholder_text="Search commands...",
                                       font=("Consolas", 11), height=32,
                                       fg_color=COLORS["bg_tertiary"],
                                       border_color=COLORS["border"],
                                       text_color=COLORS["text_primary"])
        self.cmd_search.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.cmd_search.bind("<KeyRelease>", lambda e: self._filter_commands())

        ctk.CTkButton(search_row, text="Clear", width=60, height=32,
                      font=("Consolas", 10),
                      fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
                      text_color=COLORS["text_secondary"],
                      command=lambda: (self.cmd_search.delete(0, "end"), self._filter_commands())
                      ).grid(row=0, column=1)

        self.commands_scroll = ctk.CTkScrollableFrame(
            tab, fg_color=COLORS["bg_tertiary"], corner_radius=6
        )
        self.commands_scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))

        self._all_commands = []

    def _load_sessions(self):
        for w in self.sessions_scroll.winfo_children():
            w.destroy()
        sessions = get_all_sessions()
        if not sessions:
            ctk.CTkLabel(self.sessions_scroll, text="No sessions recorded yet.",
                         font=("Consolas", 11), text_color=COLORS["text_dim"]).pack(pady=20)
            return
        for s in sessions:
            card = ctk.CTkFrame(self.sessions_scroll, fg_color=COLORS["bg_card"],
                                corner_radius=8, border_width=1,
                                border_color=COLORS["border"])
            card.pack(fill="x", pady=3)
            card.grid_columnconfigure(0, weight=1)

            host = s.get("host_display", "Unknown")
            started = s.get("started_at", "")[:19].replace("T", "  ")
            ended = s.get("ended_at", "Active")
            if ended and ended != "Active":
                ended = ended[:19].replace("T", "  ")

            ctk.CTkLabel(card, text=host, font=("Consolas", 12, "bold"),
                         text_color=COLORS["text_primary"]).grid(row=0, column=0, padx=12, pady=(8, 2), sticky="w")
            ctk.CTkLabel(card, text=f"Started: {started}   |   Ended: {ended}",
                         font=("Consolas", 10), text_color=COLORS["text_dim"]
                         ).grid(row=1, column=0, padx=12, pady=(0, 6), sticky="w")

            analyst = s.get("analyst", "")
            if analyst:
                ctk.CTkLabel(card, text=f"Analyst: {analyst}",
                             font=("Consolas", 10), text_color=COLORS["text_secondary"]
                             ).grid(row=2, column=0, padx=12, pady=(0, 8), sticky="w")

    def _load_audits(self):
        for w in self.audits_scroll.winfo_children():
            w.destroy()
        audits = get_all_audits()
        if not audits:
            ctk.CTkLabel(self.audits_scroll, text="No audits recorded yet.",
                         font=("Consolas", 11), text_color=COLORS["text_dim"]).pack(pady=20)
            return
        for a in audits:
            score = a.get("score", 0)
            color = COLORS["ok"] if score >= 70 else COLORS["warning"] if score >= 50 else COLORS["critical"]
            card = ctk.CTkFrame(self.audits_scroll, fg_color=COLORS["bg_card"],
                                corner_radius=8, border_width=1,
                                border_color=COLORS["border"])
            card.pack(fill="x", pady=3)
            card.grid_columnconfigure(0, weight=1)

            label = a.get("label", a.get("audit_type", "Audit"))
            host = a.get("host_display", "Unknown")
            ts = a.get("created_at", "")[:19].replace("T", "  ")

            ctk.CTkLabel(card, text=label, font=("Consolas", 12, "bold"),
                         text_color=COLORS["text_primary"]).grid(row=0, column=0, padx=12, pady=(8, 2), sticky="w")
            ctk.CTkLabel(card, text=f"{host}  |  {ts}",
                         font=("Consolas", 10), text_color=COLORS["text_dim"]
                         ).grid(row=1, column=0, padx=12, pady=(0, 8), sticky="w")
            ctk.CTkLabel(card, text=f"Score: {score}",
                         font=("Consolas", 12, "bold"), text_color=color
                         ).grid(row=0, column=1, padx=14, pady=8)

    def _load_commands(self):
        self._all_commands = get_all_commands()
        self._render_commands(self._all_commands)

    def _render_commands(self, commands):
        for w in self.commands_scroll.winfo_children():
            w.destroy()
        if not commands:
            ctk.CTkLabel(self.commands_scroll, text="No commands recorded yet.",
                         font=("Consolas", 11), text_color=COLORS["text_dim"]).pack(pady=20)
            return
        for cmd in commands[:200]:
            row = ctk.CTkFrame(self.commands_scroll, fg_color=COLORS["bg_card"],
                               corner_radius=6)
            row.pack(fill="x", pady=2)
            row.grid_columnconfigure(1, weight=1)

            ts = cmd.get("executed_at", "")[:19].replace("T", " ")
            ctk.CTkLabel(row, text=ts, font=("Courier New", 9),
                         text_color=COLORS["text_dim"], width=140
                         ).grid(row=0, column=0, padx=8, pady=6)
            ctk.CTkLabel(row, text=f"$ {cmd.get('command', '')}",
                         font=("Courier New", 10, "bold"), text_color=COLORS["accent"],
                         anchor="w"
                         ).grid(row=0, column=1, padx=4, sticky="w")

            out = str(cmd.get("output", ""))[:100]
            if out:
                ctk.CTkLabel(row, text=out, font=("Courier New", 9),
                             text_color=COLORS["text_secondary"], anchor="w"
                             ).grid(row=1, column=1, padx=4, pady=(0, 6), sticky="w")

    def _filter_commands(self):
        query = self.cmd_search.get().strip().lower()
        if not query:
            self._render_commands(self._all_commands)
            return
        filtered = [c for c in self._all_commands
                    if query in c.get("command", "").lower()
                    or query in c.get("output", "").lower()]
        self._render_commands(filtered)

    def on_show(self):
        self._load_sessions()
        self._load_audits()
        self._load_commands()
