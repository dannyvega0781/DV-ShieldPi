"""
DV ShieldPi - Database Service
SQLite storage for sessions, hosts, audits, commands
"""

import sqlite3
import json
import os
from datetime import datetime
from src.utils.constants import DB_PATH


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize all database tables."""
    conn = get_connection()
    c = conn.cursor()

    c.executescript("""
        CREATE TABLE IF NOT EXISTS hosts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            hostname TEXT NOT NULL,
            port INTEGER DEFAULT 22,
            username TEXT NOT NULL,
            password_enc TEXT,
            use_key INTEGER DEFAULT 0,
            key_path TEXT,
            created_at TEXT,
            last_used TEXT,
            notes TEXT
        );

        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            host_id INTEGER,
            host_display TEXT,
            started_at TEXT,
            ended_at TEXT,
            analyst TEXT,
            notes TEXT,
            FOREIGN KEY (host_id) REFERENCES hosts(id)
        );

        CREATE TABLE IF NOT EXISTS commands (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            command TEXT,
            output TEXT,
            executed_at TEXT,
            duration_ms INTEGER,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        );

        CREATE TABLE IF NOT EXISTS audits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            audit_type TEXT,
            results_json TEXT,
            score INTEGER,
            created_at TEXT,
            label TEXT,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        );

        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        );
    """)

    # Default settings
    defaults = {
        "theme": "dark",
        "analyst_name": "Security Analyst",
        "export_path": os.path.join(os.path.dirname(DB_PATH), "reports"),
        "auto_save": "1",
        "font_size": "11",
    }
    for k, v in defaults.items():
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))

    conn.commit()
    conn.close()


# ─── HOSTS ───────────────────────────────────────────────────────────────────

def save_host(name, hostname, port, username, password="", use_key=False, key_path="", notes=""):
    conn = get_connection()
    c = conn.cursor()
    now = datetime.now().isoformat()
    c.execute("""
        INSERT INTO hosts (name, hostname, port, username, password_enc, use_key, key_path, created_at, last_used, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, hostname, port, username, password, int(use_key), key_path, now, now, notes))
    host_id = c.lastrowid
    conn.commit()
    conn.close()
    return host_id


def get_all_hosts():
    conn = get_connection()
    c = conn.cursor()
    hosts = c.execute("SELECT * FROM hosts ORDER BY last_used DESC").fetchall()
    conn.close()
    return [dict(h) for h in hosts]


def update_host_last_used(host_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE hosts SET last_used=? WHERE id=?", (datetime.now().isoformat(), host_id))
    conn.commit()
    conn.close()


def delete_host(host_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM hosts WHERE id=?", (host_id,))
    conn.commit()
    conn.close()


# ─── SESSIONS ────────────────────────────────────────────────────────────────

def create_session(host_id, host_display, analyst=""):
    conn = get_connection()
    c = conn.cursor()
    now = datetime.now().isoformat()
    c.execute("""
        INSERT INTO sessions (host_id, host_display, started_at, analyst)
        VALUES (?, ?, ?, ?)
    """, (host_id, host_display, now, analyst))
    session_id = c.lastrowid
    conn.commit()
    conn.close()
    return session_id


def end_session(session_id, notes=""):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE sessions SET ended_at=?, notes=? WHERE id=?",
              (datetime.now().isoformat(), notes, session_id))
    conn.commit()
    conn.close()


def get_all_sessions():
    conn = get_connection()
    c = conn.cursor()
    rows = c.execute("SELECT * FROM sessions ORDER BY started_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── COMMANDS ────────────────────────────────────────────────────────────────

def save_command(session_id, command, output, duration_ms=0):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO commands (session_id, command, output, executed_at, duration_ms)
        VALUES (?, ?, ?, ?, ?)
    """, (session_id, command, output, datetime.now().isoformat(), duration_ms))
    conn.commit()
    conn.close()


def get_commands_for_session(session_id):
    conn = get_connection()
    c = conn.cursor()
    rows = c.execute("SELECT * FROM commands WHERE session_id=? ORDER BY executed_at", (session_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_commands():
    conn = get_connection()
    c = conn.cursor()
    rows = c.execute("""
        SELECT c.*, s.host_display FROM commands c
        LEFT JOIN sessions s ON c.session_id = s.id
        ORDER BY c.executed_at DESC LIMIT 500
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── AUDITS ──────────────────────────────────────────────────────────────────

def save_audit(session_id, audit_type, results, score, label=""):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO audits (session_id, audit_type, results_json, score, created_at, label)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (session_id, audit_type, json.dumps(results), score, datetime.now().isoformat(), label))
    audit_id = c.lastrowid
    conn.commit()
    conn.close()
    return audit_id


def get_audits_for_session(session_id):
    conn = get_connection()
    c = conn.cursor()
    rows = c.execute("SELECT * FROM audits WHERE session_id=? ORDER BY created_at", (session_id,)).fetchall()
    conn.close()
    result = []
    for r in rows:
        d = dict(r)
        d["results"] = json.loads(d["results_json"])
        result.append(d)
    return result


def get_all_audits():
    conn = get_connection()
    c = conn.cursor()
    rows = c.execute("""
        SELECT a.*, s.host_display FROM audits a
        LEFT JOIN sessions s ON a.session_id = s.id
        ORDER BY a.created_at DESC
    """).fetchall()
    conn.close()
    result = []
    for r in rows:
        d = dict(r)
        try:
            d["results"] = json.loads(d["results_json"])
        except Exception:
            d["results"] = {}
        result.append(d)
    return result


# ─── SETTINGS ────────────────────────────────────────────────────────────────

def get_setting(key, default=""):
    conn = get_connection()
    c = conn.cursor()
    row = c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    conn.close()
    return row["value"] if row else default


def set_setting(key, value):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
    conn.commit()
    conn.close()
