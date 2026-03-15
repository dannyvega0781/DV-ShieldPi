"""
DV ShieldPi - SSH Manager
Handles SSH connections, command execution, and session management
"""

import paramiko
import threading
import time
from datetime import datetime


class SSHManager:
    def __init__(self):
        self.client = None
        self.connected = False
        self.host_info = {}
        self._lock = threading.Lock()

    def connect(self, hostname, port, username, password=None, key_path=None, timeout=15):
        """Establish SSH connection."""
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            connect_kwargs = {
                "hostname": hostname,
                "port": int(port),
                "username": username,
                "timeout": timeout,
                "look_for_keys": False,
                "allow_agent": False,
            }

            if key_path and key_path.strip():
                connect_kwargs["key_filename"] = key_path
                connect_kwargs["look_for_keys"] = True
            elif password:
                connect_kwargs["password"] = password

            self.client.connect(**connect_kwargs)
            self.connected = True
            self.host_info = {
                "hostname": hostname,
                "port": port,
                "username": username,
                "connected_at": datetime.now().isoformat(),
            }
            return True, "Connected successfully"

        except paramiko.AuthenticationException:
            self.connected = False
            return False, "Authentication failed. Check username/password or key."
        except paramiko.SSHException as e:
            self.connected = False
            return False, f"SSH error: {str(e)}"
        except Exception as e:
            self.connected = False
            return False, f"Connection error: {str(e)}"

    def disconnect(self):
        """Close SSH connection."""
        if self.client:
            try:
                self.client.close()
            except Exception:
                pass
        self.connected = False
        self.client = None
        self.host_info = {}

    def execute(self, command, timeout=30):
        """Execute a command and return (stdout, stderr, duration_ms)."""
        if not self.connected or not self.client:
            return "", "Not connected", 0

        with self._lock:
            try:
                start = time.time()
                stdin, stdout, stderr = self.client.exec_command(command, timeout=timeout)
                out = stdout.read().decode("utf-8", errors="replace").strip()
                err = stderr.read().decode("utf-8", errors="replace").strip()
                duration = int((time.time() - start) * 1000)
                return out, err, duration
            except Exception as e:
                return "", f"Execution error: {str(e)}", 0

    def execute_sudo(self, command, password, timeout=30):
        """Execute a command with sudo."""
        sudo_cmd = f"echo '{password}' | sudo -S {command}"
        return self.execute(sudo_cmd, timeout)

    def is_alive(self):
        """Check if connection is still alive."""
        if not self.client:
            return False
        try:
            transport = self.client.get_transport()
            if transport and transport.is_active():
                transport.send_ignore()
                return True
        except Exception:
            pass
        self.connected = False
        return False

    def get_system_info(self):
        """Get basic system information."""
        info = {}
        commands = {
            "hostname": "hostname",
            "os": "cat /etc/os-release | grep PRETTY_NAME | cut -d'\"' -f2",
            "kernel": "uname -r",
            "uptime": "uptime -p",
            "cpu_usage": "top -bn1 | grep 'Cpu(s)' | awk '{print $2}'",
            "ram": "free -h | awk '/^Mem:/ {print $3\"/\"$2}'",
            "disk": "df -h / | awk 'NR==2 {print $5}'",
            "ip": "hostname -I | awk '{print $1}'",
            "temperature": "vcgencmd measure_temp 2>/dev/null || cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null | awk '{printf \"%.1f°C\", $1/1000}' || echo 'N/A'",
        }
        for key, cmd in commands.items():
            out, err, _ = self.execute(cmd)
            info[key] = out if out else "N/A"
        return info

    def check_lynis(self):
        """Check if Lynis is installed."""
        out, _, _ = self.execute("which lynis")
        return bool(out.strip())

    def install_lynis(self, password):
        """Install Lynis via apt."""
        out, err, _ = self.execute_sudo("apt install lynis -y", password, timeout=120)
        return out, err

    def run_lynis_quick(self, password):
        """Run Lynis quick audit."""
        cmd = "lynis audit system --quick --no-colors 2>&1"
        out, err, dur = self.execute_sudo(cmd, password, timeout=300)
        return out + err, dur

    def run_lynis_full(self, password):
        """Run full Lynis audit."""
        cmd = "lynis audit system --no-colors 2>&1"
        out, err, dur = self.execute_sudo(cmd, password, timeout=600)
        return out + err, dur

    def get_file_hash(self, filepath):
        """Get SHA256 hash of a remote file."""
        out, _, _ = self.execute(f"sha256sum {filepath} 2>/dev/null")
        return out.split()[0] if out else None

    def get_critical_file_hashes(self):
        """Get hashes of critical system files."""
        files = [
            "/etc/passwd", "/etc/shadow", "/etc/sudoers",
            "/etc/ssh/sshd_config", "/etc/hosts", "/etc/crontab",
        ]
        hashes = {}
        for f in files:
            h = self.get_file_hash(f)
            if h:
                hashes[f] = h
        return hashes
