"""
DV ShieldPi - SSH Connection Frame
"""

import customtkinter as ctk
import threading
from tkinter import filedialog, messagebox
from src.utils.constants import COLORS
from src.services.database_service import (
    save_host, get_all_hosts, delete_host, update_host_last_used,
    create_session, get_setting
)


class SSHFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg_primary"], corner_radius=0)
        self.app = app
        self._build()

    def _build(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Title
        self._title_bar()

        # Left: connection form
        left = ctk.CTkFrame(
            self, fg_color=COLORS["bg_secondary"],
            corner_radius=10, border_width=1, border_color=COLORS["border"]
        )
        left.grid(row=1, column=0, padx=(20, 8), pady=(0, 20), sticky="nsew")
        self._build_form(left)

        # Right: saved hosts
        right = ctk.CTkFrame(
            self, fg_color=COLORS["bg_secondary"],
            corner_radius=10, border_width=1, border_color=COLORS["border"]
        )
        right.grid(row=1, column=1, padx=(8, 20), pady=(0, 20), sticky="nsew")
        self._build_hosts_panel(right)

    def _title_bar(self):
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="ew")
        ctk.CTkLabel(bar, text="⚡  SSH Connection",
                     font=("Consolas", 18, "bold"), text_color=COLORS["text_primary"]).pack(side="left")

    def _build_form(self, parent):
        parent.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(parent, text="New Connection",
                     font=("Consolas", 13, "bold"), text_color=COLORS["accent"]
                     ).pack(padx=16, pady=(14, 10), anchor="w")

        def field(label, placeholder, show=None):
            ctk.CTkLabel(parent, text=label, font=("Consolas", 11),
                         text_color=COLORS["text_secondary"]).pack(padx=16, anchor="w")
            e = ctk.CTkEntry(parent, placeholder_text=placeholder,
                             font=("Consolas", 11), height=36,
                             fg_color=COLORS["bg_tertiary"],
                             border_color=COLORS["border"],
                             text_color=COLORS["text_primary"],
                             show=show or "")
            e.pack(fill="x", padx=16, pady=(2, 8))
            return e

        self.e_name = field("Profile Name", "My Raspberry Pi")
        self.e_host = field("Hostname / IP", "192.168.1.100")

        # Port row
        ctk.CTkLabel(parent, text="Port", font=("Consolas", 11),
                     text_color=COLORS["text_secondary"]).pack(padx=16, anchor="w")
        self.e_port = ctk.CTkEntry(parent, placeholder_text="22",
                                   font=("Consolas", 11), height=36, width=80,
                                   fg_color=COLORS["bg_tertiary"],
                                   border_color=COLORS["border"],
                                   text_color=COLORS["text_primary"])
        self.e_port.pack(padx=16, pady=(2, 8), anchor="w")
        self.e_port.insert(0, "22")

        self.e_user = field("Username", "pi")

        # Auth type
        ctk.CTkLabel(parent, text="Authentication", font=("Consolas", 11),
                     text_color=COLORS["text_secondary"]).pack(padx=16, anchor="w")

        self.auth_var = ctk.StringVar(value="password")
        auth_row = ctk.CTkFrame(parent, fg_color="transparent")
        auth_row.pack(fill="x", padx=16, pady=(2, 8))
        ctk.CTkRadioButton(auth_row, text="Password", variable=self.auth_var,
                           value="password", command=self._toggle_auth,
                           font=("Consolas", 11),
                           text_color=COLORS["text_primary"],
                           fg_color=COLORS["accent"]).pack(side="left", padx=(0, 16))
        ctk.CTkRadioButton(auth_row, text="SSH Key", variable=self.auth_var,
                           value="key", command=self._toggle_auth,
                           font=("Consolas", 11),
                           text_color=COLORS["text_primary"],
                           fg_color=COLORS["accent"]).pack(side="left")

        self.e_password = field("Password", "••••••••", show="*")

        # Key path (hidden by default)
        self.key_frame = ctk.CTkFrame(parent, fg_color="transparent")
        self.key_frame.pack(fill="x", padx=16, pady=(0, 8))
        ctk.CTkLabel(self.key_frame, text="Key File", font=("Consolas", 11),
                     text_color=COLORS["text_secondary"]).pack(anchor="w")
        key_row = ctk.CTkFrame(self.key_frame, fg_color="transparent")
        key_row.pack(fill="x")
        key_row.grid_columnconfigure(0, weight=1)
        self.e_keypath = ctk.CTkEntry(key_row, placeholder_text="~/.ssh/id_rsa",
                                      font=("Consolas", 11), height=36,
                                      fg_color=COLORS["bg_tertiary"],
                                      border_color=COLORS["border"],
                                      text_color=COLORS["text_primary"])
        self.e_keypath.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkButton(key_row, text="Browse", width=70, height=36,
                      font=("Consolas", 10), fg_color=COLORS["bg_card"],
                      hover_color=COLORS["bg_hover"], text_color=COLORS["accent"],
                      command=self._browse_key).grid(row=0, column=1)
        self.key_frame.pack_forget()

        # Buttons
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(fill="x", padx=16, pady=(6, 16))

        self.connect_btn = ctk.CTkButton(
            btn_frame, text="⚡  Connect", height=40,
            font=("Consolas", 12, "bold"),
            fg_color=COLORS["accent"], hover_color=COLORS["accent_dim"],
            text_color=COLORS["bg_primary"],
            command=self._connect
        )
        self.connect_btn.pack(fill="x", pady=(0, 6))

        self.disconnect_btn = ctk.CTkButton(
            btn_frame, text="✕  Disconnect", height=36,
            font=("Consolas", 11),
            fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
            text_color=COLORS["critical"],
            border_width=1, border_color=COLORS["critical"],
            command=self._disconnect
        )
        self.disconnect_btn.pack(fill="x")

        # Status
        self.status_lbl = ctk.CTkLabel(
            parent, text="", font=("Consolas", 11),
            text_color=COLORS["text_secondary"]
        )
        self.status_lbl.pack(padx=16, pady=(4, 12))

    def _build_hosts_panel(self, parent):
        ctk.CTkLabel(parent, text="Saved Profiles",
                     font=("Consolas", 13, "bold"), text_color=COLORS["accent"]
                     ).pack(padx=16, pady=(14, 8), anchor="w")

        self.hosts_scroll = ctk.CTkScrollableFrame(
            parent, fg_color=COLORS["bg_tertiary"], corner_radius=8
        )
        self.hosts_scroll.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        self._refresh_hosts()

    def _refresh_hosts(self):
        for w in self.hosts_scroll.winfo_children():
            w.destroy()

        hosts = get_all_hosts()
        if not hosts:
            ctk.CTkLabel(self.hosts_scroll, text="No saved profiles yet.\nConnect and save one!",
                         font=("Consolas", 11), text_color=COLORS["text_dim"]).pack(pady=20)
            return

        for h in hosts:
            card = ctk.CTkFrame(self.hosts_scroll, fg_color=COLORS["bg_card"],
                                corner_radius=8, border_width=1, border_color=COLORS["border"])
            card.pack(fill="x", pady=4)
            card.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(card, text=h["name"], font=("Consolas", 12, "bold"),
                         text_color=COLORS["text_primary"]).grid(row=0, column=0, padx=12, pady=(8, 2), sticky="w")
            ctk.CTkLabel(card, text=f"{h['username']}@{h['hostname']}:{h['port']}",
                         font=("Consolas", 10), text_color=COLORS["text_dim"]).grid(row=1, column=0, padx=12, pady=(0, 6), sticky="w")

            btn_row = ctk.CTkFrame(card, fg_color="transparent")
            btn_row.grid(row=0, column=1, rowspan=2, padx=8, pady=6)

            ctk.CTkButton(btn_row, text="Load", width=55, height=28,
                          font=("Consolas", 10), fg_color=COLORS["accent_dim"],
                          hover_color=COLORS["accent"], text_color=COLORS["bg_primary"],
                          command=lambda hh=h: self._load_host(hh)).pack(side="left", padx=2)
            ctk.CTkButton(btn_row, text="✕", width=30, height=28,
                          font=("Consolas", 10), fg_color="transparent",
                          hover_color=COLORS["bg_hover"], text_color=COLORS["critical"],
                          command=lambda hid=h["id"]: self._delete_host(hid)).pack(side="left")

    def _load_host(self, h):
        self.e_name.delete(0, "end"); self.e_name.insert(0, h["name"])
        self.e_host.delete(0, "end"); self.e_host.insert(0, h["hostname"])
        self.e_port.delete(0, "end"); self.e_port.insert(0, str(h["port"]))
        self.e_user.delete(0, "end"); self.e_user.insert(0, h["username"])
        if h.get("password_enc"):
            self.e_password.delete(0, "end")
            self.e_password.insert(0, h["password_enc"])

    def _delete_host(self, host_id):
        delete_host(host_id)
        self._refresh_hosts()

    def _toggle_auth(self):
        if self.auth_var.get() == "key":
            self.key_frame.pack(fill="x", padx=16, pady=(0, 8), before=self.status_lbl)
        else:
            self.key_frame.pack_forget()

    def _browse_key(self):
        path = filedialog.askopenfilename(title="Select SSH Key")
        if path:
            self.e_keypath.delete(0, "end")
            self.e_keypath.insert(0, path)

    def _set_status(self, msg, color):
        self.status_lbl.configure(text=msg, text_color=color)

    def _connect(self):
        hostname = self.e_host.get().strip()
        port = self.e_port.get().strip() or "22"
        username = self.e_user.get().strip()
        password = self.e_password.get()
        use_key = self.auth_var.get() == "key"
        key_path = self.e_keypath.get().strip() if use_key else None
        name = self.e_name.get().strip() or hostname

        if not hostname or not username:
            self._set_status("Hostname and username are required.", COLORS["critical"])
            return

        self.connect_btn.configure(state="disabled", text="Connecting...")
        self._set_status("Connecting...", COLORS["info"])

        def do_connect():
            ok, msg = self.app.ssh.connect(hostname, port, username,
                                           password=password if not use_key else None,
                                           key_path=key_path)
            self.after(0, lambda: self._on_connect_result(ok, msg, hostname, port, username, password, name))

        threading.Thread(target=do_connect, daemon=True).start()

    def _on_connect_result(self, ok, msg, hostname, port, username, password, name):
        self.connect_btn.configure(state="normal", text="⚡  Connect")
        if ok:
            self._set_status(f"✓ {msg}", COLORS["ok"])
            host_display = f"{username}@{hostname}:{port}"
            host_id = save_host(name, hostname, int(port), username, password)
            self.app.session_id = create_session(host_id, host_display,
                                                 get_setting("analyst_name", "Analyst"))
            self.app.update_connection_status(True, host_display)
            self._refresh_hosts()
            self.app.show_toast(f"Connected to {hostname}", "ok")
        else:
            self._set_status(f"✗ {msg}", COLORS["critical"])
            self.app.show_toast(msg, "error")

    def _disconnect(self):
        from src.services.database_service import end_session
        if self.app.session_id:
            end_session(self.app.session_id)
            self.app.session_id = None
        self.app.ssh.disconnect()
        self.app.current_audit_results = {}
        self.app.baseline_results = {}
        self.app.lynis_results = {}
        self.app.update_connection_status(False)
        self._set_status("Disconnected.", COLORS["text_secondary"])
        self.app.show_toast("Disconnected", "info")

    def on_show(self):
        self._refresh_hosts()
