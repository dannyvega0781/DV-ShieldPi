"""
DV ShieldPi - Main Application Window
Modern dark UI with sidebar navigation
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import threading

from src.utils.constants import COLORS, FONTS, APP_NAME, APP_VERSION
from src.core.ssh_manager import SSHManager
from src.services.database_service import init_database, get_setting
from src.gui.frames.dashboard_frame import DashboardFrame
from src.gui.frames.ssh_frame import SSHFrame
from src.gui.frames.terminal_frame import TerminalFrame
from src.gui.frames.checks_frame import ChecksFrame
from src.gui.frames.lynis_frame import LynisFrame
from src.gui.frames.compare_frame import CompareFrame
from src.gui.frames.reports_frame import ReportsFrame
from src.gui.frames.history_frame import HistoryFrame
from src.gui.frames.settings_frame import SettingsFrame


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class DVShieldPiApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        init_database()

        self.ssh = SSHManager()
        self.session_id = None
        self.current_host_display = "Not connected"
        self.current_audit_results = {}
        self.baseline_results = {}
        self.lynis_results = {}

        self._setup_window()
        self._build_layout()
        self._build_topbar()
        self._build_sidebar()
        self._build_content()
        self._nav_to("dashboard")

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_window(self):
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1280x800")
        self.minsize(1100, 700)
        self.configure(fg_color=COLORS["bg_primary"])

        try:
            self.iconbitmap("assets/icon.ico")
        except Exception:
            pass

    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

    def _build_topbar(self):
        self.topbar = ctk.CTkFrame(
            self, height=50, corner_radius=0,
            fg_color=COLORS["bg_secondary"],
            border_width=1, border_color=COLORS["border"]
        )
        self.topbar.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.topbar.grid_propagate(False)
        self.topbar.grid_columnconfigure(1, weight=1)

        # Logo
        logo_frame = ctk.CTkFrame(self.topbar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=15, pady=8, sticky="w")

        ctk.CTkLabel(
            logo_frame, text="⬡", font=("Consolas", 22, "bold"),
            text_color=COLORS["accent"]
        ).pack(side="left", padx=(0, 6))

        ctk.CTkLabel(
            logo_frame, text="DV ShieldPi",
            font=("Consolas", 16, "bold"), text_color=COLORS["text_primary"]
        ).pack(side="left")

        ctk.CTkLabel(
            logo_frame, text=f"v{APP_VERSION}",
            font=("Consolas", 10), text_color=COLORS["text_dim"]
        ).pack(side="left", padx=(6, 0))

        # Status bar center
        self.status_frame = ctk.CTkFrame(self.topbar, fg_color="transparent")
        self.status_frame.grid(row=0, column=1, sticky="ew")

        self.conn_dot = ctk.CTkLabel(
            self.status_frame, text="●", font=("Consolas", 14),
            text_color=COLORS["critical"]
        )
        self.conn_dot.pack(side="left", padx=(0, 4))

        self.conn_label = ctk.CTkLabel(
            self.status_frame, text="Disconnected",
            font=("Consolas", 11), text_color=COLORS["text_secondary"]
        )
        self.conn_label.pack(side="left")

        # Right section
        right_frame = ctk.CTkFrame(self.topbar, fg_color="transparent")
        right_frame.grid(row=0, column=2, padx=15, pady=8, sticky="e")

        self.analyst_label = ctk.CTkLabel(
            right_frame,
            text=f"👤 {get_setting('analyst_name', 'Analyst')}",
            font=("Consolas", 11), text_color=COLORS["text_secondary"]
        )
        self.analyst_label.pack(side="left", padx=10)

    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self, width=200, corner_radius=0,
            fg_color=COLORS["sidebar"],
            border_width=1, border_color=COLORS["border"]
        )
        self.sidebar.grid(row=1, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # Nav items: (id, icon, label, section_header)
        self.nav_items = [
            ("dashboard",  "⬡", "Dashboard",    "OVERVIEW"),
            ("ssh",        "⚡", "Connection",   None),
            ("terminal",   "⌨", "Terminal",     "TOOLS"),
            ("checks",     "🛡", "Security",     None),
            ("lynis",      "🔍", "Lynis Audit",  None),
            ("compare",    "⇄", "Before/After", None),
            ("reports",    "📄", "Reports",      "OUTPUT"),
            ("history",    "📋", "History",      None),
            ("settings",   "⚙", "Settings",     "CONFIG"),
        ]

        self._nav_buttons = {}
        current_section = None

        ctk.CTkFrame(self.sidebar, height=12, fg_color="transparent").pack(fill="x")

        for nav_id, icon, label, section in self.nav_items:
            if section and section != current_section:
                current_section = section
                ctk.CTkLabel(
                    self.sidebar, text=section,
                    font=("Consolas", 9, "bold"),
                    text_color=COLORS["text_dim"]
                ).pack(padx=16, pady=(10, 2), anchor="w")

            btn = ctk.CTkButton(
                self.sidebar,
                text=f"  {icon}  {label}",
                anchor="w",
                font=("Consolas", 12),
                height=38,
                corner_radius=8,
                fg_color="transparent",
                text_color=COLORS["text_secondary"],
                hover_color=COLORS["bg_hover"],
                command=lambda nid=nav_id: self._nav_to(nid)
            )
            btn.pack(fill="x", padx=10, pady=2)
            self._nav_buttons[nav_id] = btn

        # Bottom: version
        ctk.CTkLabel(
            self.sidebar, text=f"DV ShieldPi {APP_VERSION}",
            font=("Consolas", 9), text_color=COLORS["text_dim"]
        ).pack(side="bottom", pady=10)

    def _build_content(self):
        self.content = ctk.CTkFrame(
            self, corner_radius=0,
            fg_color=COLORS["bg_primary"]
        )
        self.content.grid(row=1, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self._frames = {}
        frame_classes = {
            "dashboard": DashboardFrame,
            "ssh":       SSHFrame,
            "terminal":  TerminalFrame,
            "checks":    ChecksFrame,
            "lynis":     LynisFrame,
            "compare":   CompareFrame,
            "reports":   ReportsFrame,
            "history":   HistoryFrame,
            "settings":  SettingsFrame,
        }

        for fid, fclass in frame_classes.items():
            frame = fclass(self.content, app=self)
            frame.grid(row=0, column=0, sticky="nsew")
            self._frames[fid] = frame

    def _nav_to(self, frame_id):
        self._active_nav = frame_id

        # Update button styles
        for nid, btn in self._nav_buttons.items():
            if nid == frame_id:
                btn.configure(
                    fg_color=COLORS["accent_glow"],
                    text_color=COLORS["accent"],
                    border_width=1,
                    border_color=COLORS["accent_dim"]
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=COLORS["text_secondary"],
                    border_width=0
                )

        # Show frame
        for fid, frame in self._frames.items():
            if fid == frame_id:
                frame.tkraise()
                if hasattr(frame, "on_show"):
                    frame.on_show()

    # ─── Public API for frames ────────────────────────────────────────────────

    def update_connection_status(self, connected, host_display=""):
        self.current_host_display = host_display if connected else "Not connected"
        if connected:
            self.conn_dot.configure(text_color=COLORS["ok"])
            self.conn_label.configure(
                text=f"Connected  →  {host_display}",
                text_color=COLORS["ok"]
            )
        else:
            self.conn_dot.configure(text_color=COLORS["critical"])
            self.conn_label.configure(
                text="Disconnected", text_color=COLORS["text_secondary"]
            )
        # Refresh dashboard
        if "dashboard" in self._frames:
            self._frames["dashboard"].refresh()

    def update_analyst_label(self):
        name = get_setting("analyst_name", "Analyst")
        self.analyst_label.configure(text=f"👤 {name}")

    def go_to(self, frame_id):
        self._nav_to(frame_id)

    def show_toast(self, message, kind="info"):
        colors = {
            "info":    COLORS["info"],
            "ok":      COLORS["ok"],
            "warning": COLORS["warning"],
            "error":   COLORS["critical"],
        }
        color = colors.get(kind, COLORS["info"])

        toast = ctk.CTkFrame(
            self, corner_radius=8,
            fg_color=COLORS["bg_card"],
            border_width=1, border_color=color
        )
        toast.place(relx=0.5, rely=0.95, anchor="s")

        ctk.CTkLabel(
            toast, text=message,
            font=("Consolas", 11), text_color=color
        ).pack(padx=16, pady=8)

        self.after(3000, toast.destroy)

    def _on_close(self):
        if self.ssh.connected:
            self.ssh.disconnect()
        self.destroy()
