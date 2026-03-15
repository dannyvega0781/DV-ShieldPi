"""
DV ShieldPi - Remote Terminal Frame
"""

import customtkinter as ctk
import threading
import time
from tkinter import filedialog
from src.utils.constants import COLORS, QUICK_COMMANDS
from src.services.database_service import save_command


class TerminalFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg_primary"], corner_radius=0)
        self.app = app
        self._history = []
        self._hist_idx = -1
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Title
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="ew")
        bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(bar, text="⌨  Remote Terminal",
                     font=("Consolas", 18, "bold"), text_color=COLORS["text_primary"]
                     ).grid(row=0, column=0, sticky="w")

        btn_frame = ctk.CTkFrame(bar, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")

        ctk.CTkButton(btn_frame, text="Clear", width=70, height=30,
                      font=("Consolas", 10), fg_color=COLORS["bg_card"],
                      hover_color=COLORS["bg_hover"], text_color=COLORS["text_secondary"],
                      command=self._clear).pack(side="left", padx=4)
        ctk.CTkButton(btn_frame, text="Export", width=70, height=30,
                      font=("Consolas", 10), fg_color=COLORS["bg_card"],
                      hover_color=COLORS["bg_hover"], text_color=COLORS["accent"],
                      command=self._export).pack(side="left", padx=4)

        # Main area
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=1, column=0, padx=20, pady=14, sticky="nsew")
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(0, weight=1)

        # Terminal output
        self.output = ctk.CTkTextbox(
            main, font=("Courier New", 11),
            fg_color=COLORS["bg_secondary"], text_color="#00FF88",
            corner_radius=8, wrap="word",
            border_width=1, border_color=COLORS["border"],
            state="disabled"
        )
        self.output.grid(row=0, column=0, sticky="nsew", pady=(0, 8))

        # Quick commands sidebar
        quick = ctk.CTkFrame(main, fg_color=COLORS["bg_secondary"],
                             corner_radius=8, border_width=1,
                             border_color=COLORS["border"], width=180)
        quick.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 8))
        quick.grid_propagate(False)

        ctk.CTkLabel(quick, text="Quick Commands",
                     font=("Consolas", 11, "bold"), text_color=COLORS["accent"]
                     ).pack(padx=10, pady=(10, 6), anchor="w")

        for cmd, label in QUICK_COMMANDS:
            ctk.CTkButton(quick, text=label, anchor="w",
                          font=("Consolas", 10), height=30,
                          corner_radius=6,
                          fg_color="transparent", hover_color=COLORS["bg_hover"],
                          text_color=COLORS["text_secondary"],
                          command=lambda c=cmd: self._run_quick(c)
                          ).pack(fill="x", padx=8, pady=1)

        # Command input row
        input_row = ctk.CTkFrame(main, fg_color=COLORS["bg_secondary"],
                                 corner_radius=8, border_width=1,
                                 border_color=COLORS["accent_dim"])
        input_row.grid(row=1, column=0, columnspan=2, sticky="ew")
        input_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(input_row, text="$", font=("Courier New", 14, "bold"),
                     text_color=COLORS["accent"]).grid(row=0, column=0, padx=12)

        self.cmd_entry = ctk.CTkEntry(
            input_row, placeholder_text="Enter command...",
            font=("Courier New", 12), height=40,
            fg_color="transparent", border_width=0,
            text_color=COLORS["text_primary"]
        )
        self.cmd_entry.grid(row=0, column=1, sticky="ew", pady=4)
        self.cmd_entry.bind("<Return>", lambda e: self._run_command())
        self.cmd_entry.bind("<Up>", self._history_up)
        self.cmd_entry.bind("<Down>", self._history_down)

        ctk.CTkButton(input_row, text="Run ↵", width=80, height=40,
                      font=("Consolas", 11, "bold"),
                      fg_color=COLORS["accent"], hover_color=COLORS["accent_dim"],
                      text_color=COLORS["bg_primary"],
                      corner_radius=6,
                      command=self._run_command).grid(row=0, column=2, padx=8)

        self._print_banner()

    def _print_banner(self):
        banner = (
            "DV ShieldPi - Remote Terminal\n"
            "─────────────────────────────────────────────────────\n"
            "  Connect to a Raspberry Pi and run commands here.\n"
            "  Use ↑↓ to navigate command history.\n"
            "─────────────────────────────────────────────────────\n\n"
        )
        self._append(banner, color=COLORS["text_dim"])

    def _append(self, text, color=None, prefix=""):
        self.output.configure(state="normal")
        if prefix:
            self.output.insert("end", prefix)
        self.output.insert("end", text + "\n")
        self.output.configure(state="disabled")
        self.output.see("end")

    def _run_command(self):
        cmd = self.cmd_entry.get().strip()
        if not cmd:
            return
        self.cmd_entry.delete(0, "end")

        if not self.app.ssh.connected:
            self._append("✗ Not connected. Go to ⚡ Connection first.", color=COLORS["critical"])
            return

        self._history.append(cmd)
        self._hist_idx = len(self._history)
        self._append(f"$ {cmd}", prefix="")

        def run():
            start = time.time()
            out, err, dur = self.app.ssh.execute(cmd)
            self.after(0, lambda: self._show_output(cmd, out, err, dur))

        threading.Thread(target=run, daemon=True).start()

    def _show_output(self, cmd, out, err, dur):
        if out:
            self._append(out)
        if err:
            self._append(f"[stderr] {err}", color=COLORS["warning"])
        self._append(f"  [{dur}ms]\n")

        if self.app.session_id:
            save_command(self.app.session_id, cmd, out or err, dur)

    def _run_quick(self, cmd):
        if not self.app.ssh.connected:
            self.app.show_toast("Not connected", "error")
            return
        self.cmd_entry.delete(0, "end")
        self.cmd_entry.insert(0, cmd)
        self._run_command()

    def _history_up(self, event):
        if self._history and self._hist_idx > 0:
            self._hist_idx -= 1
            self.cmd_entry.delete(0, "end")
            self.cmd_entry.insert(0, self._history[self._hist_idx])

    def _history_down(self, event):
        if self._hist_idx < len(self._history) - 1:
            self._hist_idx += 1
            self.cmd_entry.delete(0, "end")
            self.cmd_entry.insert(0, self._history[self._hist_idx])
        else:
            self._hist_idx = len(self._history)
            self.cmd_entry.delete(0, "end")

    def _clear(self):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.configure(state="disabled")
        self._print_banner()

    def _export(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=f"terminal_log.txt"
        )
        if path:
            content = self.output.get("1.0", "end")
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            self.app.show_toast(f"Exported to {path}", "ok")
