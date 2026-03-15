"""
DV ShieldPi - Settings Frame
"""

import customtkinter as ctk
import os
from tkinter import filedialog
from src.utils.constants import COLORS
from src.services.database_service import get_setting, set_setting


class SettingsFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg_primary"], corner_radius=0)
        self.app = app
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="ew")
        ctk.CTkLabel(bar, text="⚙  Settings",
                     font=("Consolas", 18, "bold"), text_color=COLORS["text_primary"]
                     ).pack(side="left")

        # Scrollable content
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent", corner_radius=0
        )
        scroll.grid(row=1, column=0, padx=20, pady=14, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        # ── Analyst Profile ───────────────────────────────────────────────
        self._section(scroll, "Analyst Profile")

        self._label(scroll, "Analyst Name")
        self.e_analyst = self._entry(scroll, "Security Analyst",
                                     get_setting("analyst_name", "Security Analyst"))

        # ── Paths ─────────────────────────────────────────────────────────
        self._section(scroll, "Export Settings")

        self._label(scroll, "Reports Export Folder")
        path_row = ctk.CTkFrame(scroll, fg_color="transparent")
        path_row.pack(fill="x", padx=0, pady=(2, 10))
        path_row.grid_columnconfigure(0, weight=1)

        self.e_export = ctk.CTkEntry(path_row, font=("Consolas", 11), height=36,
                                     fg_color=COLORS["bg_tertiary"],
                                     border_color=COLORS["border"],
                                     text_color=COLORS["text_primary"])
        self.e_export.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.e_export.insert(0, get_setting("export_path", "data/reports"))

        ctk.CTkButton(path_row, text="Browse", width=80, height=36,
                      font=("Consolas", 10),
                      fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
                      text_color=COLORS["accent"],
                      command=self._browse_export).grid(row=0, column=1)

        # ── Preferences ───────────────────────────────────────────────────
        self._section(scroll, "Preferences")

        self._label(scroll, "Font Size (Terminal)")
        saved_size = int(get_setting("font_size", "11"))
        self.font_size_var = ctk.DoubleVar(value=float(saved_size))
        font_slider = ctk.CTkSlider(scroll, from_=9, to=16, number_of_steps=7,
                                    variable=self.font_size_var,
                                    button_color=COLORS["accent"],
                                    button_hover_color=COLORS["accent_dim"],
                                    progress_color=COLORS["accent"])
        font_slider.pack(fill="x", pady=(2, 4))

        self.font_size_lbl = ctk.CTkLabel(scroll, text=f"Size: {saved_size}",
                                          font=("Consolas", 10),
                                          text_color=COLORS["text_secondary"])
        self.font_size_lbl.pack(anchor="w", pady=(0, 10))
        font_slider.configure(command=lambda v: self.font_size_lbl.configure(
            text=f"Size: {int(float(v))}"))

        self.auto_save_var = ctk.BooleanVar(value=get_setting("auto_save", "1") == "1")
        ctk.CTkCheckBox(scroll, text="Auto-save commands to history",
                        variable=self.auto_save_var,
                        font=("Consolas", 11), text_color=COLORS["text_primary"],
                        fg_color=COLORS["accent"]).pack(anchor="w", pady=4)

        # ── About ─────────────────────────────────────────────────────────
        self._section(scroll, "About")

        about_card = ctk.CTkFrame(scroll, fg_color=COLORS["bg_card"],
                                  corner_radius=8, border_width=1,
                                  border_color=COLORS["border"])
        about_card.pack(fill="x", pady=4)

        info_lines = [
            ("Application",   "DV ShieldPi"),
            ("Version",       "1.0.0"),
            ("Purpose",       "Raspberry Pi Security Hardening Assistant"),
            ("Type",          "Defensive Security Tool"),
            ("Built with",    "Python · CustomTkinter · Paramiko · FPDF2"),
        ]
        for label, val in info_lines:
            row = ctk.CTkFrame(about_card, fg_color="transparent")
            row.pack(fill="x", padx=14, pady=2)
            ctk.CTkLabel(row, text=f"{label}:",
                         font=("Consolas", 11), text_color=COLORS["text_dim"],
                         width=120).pack(side="left")
            ctk.CTkLabel(row, text=val,
                         font=("Consolas", 11), text_color=COLORS["text_primary"]
                         ).pack(side="left")

        disclaimer = ctk.CTkFrame(scroll, fg_color=COLORS["bg_tertiary"],
                                  corner_radius=8, border_width=1,
                                  border_color=COLORS["warning"])
        disclaimer.pack(fill="x", pady=(10, 4))
        ctk.CTkLabel(disclaimer,
                     text=(
                         "⚠  Ethical Use Disclaimer\n\n"
                         "This tool is designed exclusively for defensive security auditing\n"
                         "on systems you own or have explicit written authorization to test.\n"
                         "Unauthorized access to computer systems is illegal."
                     ),
                     font=("Consolas", 10), text_color=COLORS["warning"],
                     justify="center"
                     ).pack(padx=14, pady=12)

        # Save button
        ctk.CTkButton(scroll, text="💾  Save Settings", height=40,
                      font=("Consolas", 12, "bold"),
                      fg_color=COLORS["accent"], hover_color=COLORS["accent_dim"],
                      text_color=COLORS["bg_primary"],
                      command=self._save).pack(fill="x", pady=14)

        self.status_lbl = ctk.CTkLabel(scroll, text="",
                                       font=("Consolas", 11),
                                       text_color=COLORS["text_secondary"])
        self.status_lbl.pack()

    def _section(self, parent, title):
        ctk.CTkLabel(parent, text=title,
                     font=("Consolas", 13, "bold"), text_color=COLORS["accent"]
                     ).pack(anchor="w", pady=(16, 4))
        ctk.CTkFrame(parent, height=1, fg_color=COLORS["border"]).pack(fill="x", pady=(0, 8))

    def _label(self, parent, text):
        ctk.CTkLabel(parent, text=text,
                     font=("Consolas", 11), text_color=COLORS["text_secondary"]
                     ).pack(anchor="w")

    def _entry(self, parent, placeholder, default=""):
        e = ctk.CTkEntry(parent, placeholder_text=placeholder,
                         font=("Consolas", 11), height=36,
                         fg_color=COLORS["bg_tertiary"],
                         border_color=COLORS["border"],
                         text_color=COLORS["text_primary"])
        e.pack(fill="x", pady=(2, 10))
        if default:
            e.insert(0, default)
        return e

    def _browse_export(self):
        path = filedialog.askdirectory(title="Select Export Folder")
        if path:
            self.e_export.delete(0, "end")
            self.e_export.insert(0, path)

    def _save(self):
        set_setting("analyst_name", self.e_analyst.get().strip() or "Analyst")
        set_setting("export_path", self.e_export.get().strip() or "data/reports")
        set_setting("font_size", str(int(float(self.font_size_var.get()))))
        set_setting("auto_save", "1" if self.auto_save_var.get() else "0")

        self.status_lbl.configure(text="✓ Settings saved.", text_color=COLORS["ok"])
        self.app.update_analyst_label()
        self.app.show_toast("Settings saved", "ok")

    def on_show(self):
        self.e_analyst.delete(0, "end")
        self.e_analyst.insert(0, get_setting("analyst_name", "Security Analyst"))
        self.e_export.delete(0, "end")
        self.e_export.insert(0, get_setting("export_path", "data/reports"))
