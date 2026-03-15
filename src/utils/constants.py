"""
DV ShieldPi - Constants and Theme Configuration
"""

APP_NAME = "DV ShieldPi"
APP_VERSION = "1.0.0"
APP_SUBTITLE = "Raspberry Pi Security Hardening Assistant"

# ─── COLOR PALETTE ───────────────────────────────────────────────────────────
COLORS = {
    # Backgrounds
    "bg_primary":    "#0D1117",
    "bg_secondary":  "#161B22",
    "bg_tertiary":   "#1C2128",
    "bg_card":       "#21262D",
    "bg_hover":      "#292E36",

    # Accent
    "accent":        "#00D9FF",
    "accent_dim":    "#00A8C6",
    "accent_glow":   "#1A3A45",

    # Status colors
    "ok":            "#3FB950",
    "warning":       "#D29922",
    "critical":      "#F85149",
    "info":          "#58A6FF",

    # Text
    "text_primary":  "#E6EDF3",
    "text_secondary":"#8B949E",
    "text_dim":      "#484F58",

    # Borders
    "border":        "#30363D",
    "border_accent": "#00A8C6",

    # Special
    "sidebar":       "#0D1117",
    "topbar":        "#161B22",
}

# ─── FONTS ────────────────────────────────────────────────────────────────────
FONTS = {
    "title":     ("Consolas", 22, "bold"),
    "subtitle":  ("Consolas", 12),
    "heading":   ("Consolas", 14, "bold"),
    "body":      ("Consolas", 11),
    "small":     ("Consolas", 10),
    "mono":      ("Courier New", 11),
    "mono_sm":   ("Courier New", 10),
    "badge":     ("Consolas", 9, "bold"),
}

# ─── SEVERITY LEVELS ─────────────────────────────────────────────────────────
SEVERITY = {
    "OK":       {"color": "#3FB950", "icon": "✓"},
    "INFO":     {"color": "#58A6FF", "icon": "ℹ"},
    "WARNING":  {"color": "#D29922", "icon": "⚠"},
    "CRITICAL": {"color": "#F85149", "icon": "✗"},
}

# ─── SECURITY CHECKS ─────────────────────────────────────────────────────────
SECURITY_CHECKS = {
    "ssh_service": {
        "name": "SSH Service Status",
        "cmd": "systemctl is-active ssh || systemctl is-active sshd",
        "category": "Access"
    },
    "root_login": {
        "name": "Root Login Disabled",
        "cmd": "grep -i 'PermitRootLogin' /etc/ssh/sshd_config | grep -v '^#'",
        "category": "Access"
    },
    "ssh_port": {
        "name": "SSH Port (default 22)",
        "cmd": "grep -i '^Port' /etc/ssh/sshd_config",
        "category": "Access"
    },
    "password_auth": {
        "name": "Password Authentication",
        "cmd": "grep -i 'PasswordAuthentication' /etc/ssh/sshd_config | grep -v '^#'",
        "category": "Access"
    },
    "ufw_installed": {
        "name": "UFW Installed",
        "cmd": "which ufw && echo 'installed' || echo 'not found'",
        "category": "Firewall"
    },
    "ufw_status": {
        "name": "UFW Active",
        "cmd": "sudo ufw status | head -1",
        "category": "Firewall"
    },
    "fail2ban_installed": {
        "name": "Fail2ban Installed",
        "cmd": "which fail2ban-client && echo 'installed' || echo 'not found'",
        "category": "Protection"
    },
    "fail2ban_status": {
        "name": "Fail2ban Running",
        "cmd": "systemctl is-active fail2ban",
        "category": "Protection"
    },
    "updates": {
        "name": "Pending Updates",
        "cmd": "apt list --upgradable 2>/dev/null | grep -c upgradable || echo '0'",
        "category": "System"
    },
    "os_version": {
        "name": "OS Version",
        "cmd": "cat /etc/os-release | grep PRETTY_NAME | cut -d'\"' -f2",
        "category": "System"
    },
    "uptime": {
        "name": "System Uptime",
        "cmd": "uptime -p",
        "category": "System"
    },
    "cpu_usage": {
        "name": "CPU Usage",
        "cmd": "top -bn1 | grep 'Cpu(s)' | awk '{print $2}' | cut -d'%' -f1",
        "category": "Health"
    },
    "ram_usage": {
        "name": "RAM Usage",
        "cmd": "free -h | awk '/^Mem:/ {print $3\"/\"$2}'",
        "category": "Health"
    },
    "disk_usage": {
        "name": "Disk Usage",
        "cmd": "df -h / | awk 'NR==2 {print $3\"/\"$2\" (\"$5\")\"}'",
        "category": "Health"
    },
    "temperature": {
        "name": "CPU Temperature",
        "cmd": "vcgencmd measure_temp 2>/dev/null || cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null | awk '{printf \"%.1f°C\", $1/1000}'",
        "category": "Health"
    },
    "open_ports": {
        "name": "Open Ports",
        "cmd": "ss -tuln | awk 'NR>1 {print $1, $5}' | sort -u",
        "category": "Network"
    },
    "active_connections": {
        "name": "Active Connections",
        "cmd": "ss -tn | grep ESTABLISHED | wc -l",
        "category": "Network"
    },
    "logged_users": {
        "name": "Logged-in Users",
        "cmd": "who",
        "category": "Access"
    },
    "failed_logins": {
        "name": "Failed Login Attempts",
        "cmd": "grep 'Failed password' /var/log/auth.log 2>/dev/null | tail -10 || journalctl -u ssh --no-pager -n 10 2>/dev/null | grep 'Failed'",
        "category": "Logs"
    },
    "ssh_config_perms": {
        "name": "sshd_config Permissions",
        "cmd": "stat -c '%a %U %G' /etc/ssh/sshd_config",
        "category": "Files"
    },
    "shadow_perms": {
        "name": "/etc/shadow Permissions",
        "cmd": "stat -c '%a %U %G' /etc/shadow",
        "category": "Files"
    },
    "running_services": {
        "name": "Running Services",
        "cmd": "systemctl list-units --type=service --state=running --no-pager | awk 'NR>1 && /running/ {print $1}' | head -20",
        "category": "Services"
    },
    "cron_jobs": {
        "name": "Cron Jobs",
        "cmd": "crontab -l 2>/dev/null || echo 'No crontab for current user'",
        "category": "System"
    },
    "sudo_users": {
        "name": "Sudo Users",
        "cmd": "getent group sudo | cut -d: -f4",
        "category": "Access"
    },
    "passwd_users": {
        "name": "System Users",
        "cmd": "awk -F: '$3 >= 1000 && $3 < 65534 {print $1, \"UID:\"$3}' /etc/passwd",
        "category": "Access"
    },
}

# ─── QUICK COMMANDS ──────────────────────────────────────────────────────────
QUICK_COMMANDS = [
    ("hostname",          "Hostname"),
    ("uptime",            "Uptime"),
    ("uname -a",          "Kernel"),
    ("who",               "Users"),
    ("free -h",           "Memory"),
    ("df -h",             "Disk"),
    ("ss -tuln",          "Ports"),
    ("sudo ufw status",   "Firewall"),
    ("last -n 10",        "Last Logins"),
    ("ps aux --sort=-%cpu | head -10", "Top Processes"),
]

# ─── HARDENING RECOMMENDATIONS ───────────────────────────────────────────────
RECOMMENDATIONS = {
    "root_login": {
        "title": "Disable Root SSH Login",
        "desc": "Root login over SSH is a major attack vector.",
        "fix": "sudo sed -i 's/PermitRootLogin yes/PermitRootLogin no/' /etc/ssh/sshd_config && sudo systemctl restart ssh",
        "severity": "CRITICAL"
    },
    "ssh_port": {
        "title": "Change Default SSH Port",
        "desc": "Port 22 is targeted by automated bots constantly.",
        "fix": "sudo sed -i 's/#Port 22/Port 2222/' /etc/ssh/sshd_config && sudo systemctl restart ssh",
        "severity": "WARNING"
    },
    "ufw_inactive": {
        "title": "Enable UFW Firewall",
        "desc": "No firewall means all ports are potentially exposed.",
        "fix": "sudo ufw default deny incoming && sudo ufw default allow outgoing && sudo ufw allow 22/tcp && sudo ufw --force enable",
        "severity": "CRITICAL"
    },
    "fail2ban_missing": {
        "title": "Install Fail2ban",
        "desc": "Fail2ban blocks IPs after repeated failed login attempts.",
        "fix": "sudo apt install fail2ban -y && sudo systemctl enable fail2ban && sudo systemctl start fail2ban",
        "severity": "WARNING"
    },
    "updates_pending": {
        "title": "Apply System Updates",
        "desc": "Outdated packages may contain known vulnerabilities.",
        "fix": "sudo apt update && sudo apt upgrade -y",
        "severity": "WARNING"
    },
    "password_auth": {
        "title": "Disable Password Authentication",
        "desc": "Use SSH keys instead of passwords for authentication.",
        "fix": "sudo sed -i 's/PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config && sudo systemctl restart ssh",
        "severity": "WARNING"
    },
}

# ─── PATHS ────────────────────────────────────────────────────────────────────
import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(DATA_DIR, "reports")
LOGS_DIR = os.path.join(DATA_DIR, "logs")
BASELINES_DIR = os.path.join(DATA_DIR, "baselines")
SESSIONS_DIR = os.path.join(DATA_DIR, "sessions")
CONFIG_DIR = os.path.join(BASE_DIR, "config")
DB_PATH = os.path.join(DATA_DIR, "database.db")

# Ensure dirs exist
for d in [DATA_DIR, REPORTS_DIR, LOGS_DIR, BASELINES_DIR, SESSIONS_DIR, CONFIG_DIR]:
    os.makedirs(d, exist_ok=True)
