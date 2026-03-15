"""
DV ShieldPi - Security Checks Engine
Runs security checks and classifies results
"""

from src.utils.constants import SECURITY_CHECKS


class SecurityChecker:
    def __init__(self, ssh_manager):
        self.ssh = ssh_manager

    def run_all_checks(self, callback=None):
        """Run all security checks and return classified results."""
        results = {}
        total = len(SECURITY_CHECKS)
        for i, (check_id, check_def) in enumerate(SECURITY_CHECKS.items()):
            out, err, dur = self.ssh.execute(check_def["cmd"])
            result = {
                "name": check_def["name"],
                "category": check_def["category"],
                "output": out or err,
                "raw": out,
                "severity": self._classify(check_id, out, err),
                "duration_ms": dur,
            }
            results[check_id] = result
            if callback:
                callback(i + 1, total, check_def["name"], result)
        return results

    def run_single_check(self, check_id):
        """Run a single security check."""
        if check_id not in SECURITY_CHECKS:
            return None
        check_def = SECURITY_CHECKS[check_id]
        out, err, dur = self.ssh.execute(check_def["cmd"])
        return {
            "name": check_def["name"],
            "category": check_def["category"],
            "output": out or err,
            "raw": out,
            "severity": self._classify(check_id, out, err),
            "duration_ms": dur,
        }

    def run_category(self, category):
        """Run all checks for a specific category."""
        results = {}
        for check_id, check_def in SECURITY_CHECKS.items():
            if check_def["category"] == category:
                results[check_id] = self.run_single_check(check_id)
        return results

    def _classify(self, check_id, out, err):
        """Classify a check result as OK / INFO / WARNING / CRITICAL."""
        out_lower = out.lower()
        err_lower = err.lower()

        if check_id == "ssh_service":
            return "OK" if out_lower == "active" else "CRITICAL"

        elif check_id == "root_login":
            if "no" in out_lower:
                return "OK"
            elif "yes" in out_lower or not out:
                return "CRITICAL"
            return "WARNING"

        elif check_id == "ssh_port":
            if not out or "22" in out:
                return "WARNING"
            return "OK"

        elif check_id == "password_auth":
            if "no" in out_lower:
                return "OK"
            return "WARNING"

        elif check_id == "ufw_installed":
            return "OK" if "installed" in out_lower or out.strip() else "WARNING"

        elif check_id == "ufw_status":
            if "active" in out_lower and "inactive" not in out_lower:
                return "OK"
            return "CRITICAL"

        elif check_id == "fail2ban_installed":
            return "OK" if out.strip() else "WARNING"

        elif check_id == "fail2ban_status":
            return "OK" if out_lower == "active" else "WARNING"

        elif check_id == "updates":
            try:
                count = int(out.strip().split("\n")[0])
                if count == 0:
                    return "OK"
                elif count < 10:
                    return "WARNING"
                else:
                    return "CRITICAL"
            except Exception:
                return "INFO"

        elif check_id == "temperature":
            try:
                temp_str = out.replace("temp=", "").replace("°C", "").replace("'C", "")
                temp = float(temp_str)
                if temp < 60:
                    return "OK"
                elif temp < 75:
                    return "WARNING"
                else:
                    return "CRITICAL"
            except Exception:
                return "INFO"

        elif check_id == "ssh_config_perms":
            if out.startswith("600") or out.startswith("640"):
                return "OK"
            return "WARNING"

        elif check_id == "shadow_perms":
            if out.startswith("640") or out.startswith("000"):
                return "OK"
            return "WARNING"

        elif check_id == "failed_logins":
            lines = [l for l in out.splitlines() if l.strip()]
            if len(lines) == 0:
                return "OK"
            elif len(lines) < 5:
                return "WARNING"
            else:
                return "CRITICAL"

        # Default: if there's output, it's info
        if err and not out:
            return "WARNING"
        if not out and not err:
            return "INFO"
        return "OK"

    def calculate_score(self, results):
        """Calculate security score from 0 to 100."""
        if not results:
            return 0

        weights = {"OK": 0, "INFO": 0, "WARNING": -5, "CRITICAL": -15}
        score = 100
        for r in results.values():
            score += weights.get(r.get("severity", "INFO"), 0)

        return max(0, min(100, score))

    def get_summary(self, results):
        """Get count of each severity level."""
        summary = {"OK": 0, "INFO": 0, "WARNING": 0, "CRITICAL": 0}
        for r in results.values():
            s = r.get("severity", "INFO")
            summary[s] = summary.get(s, 0) + 1
        return summary

    def compare_audits(self, before, after):
        """Compare two audit results and return diff."""
        comparison = []

        all_keys = set(list(before.keys()) + list(after.keys()))
        for key in all_keys:
            b = before.get(key, {})
            a = after.get(key, {})
            b_sev = b.get("severity", "N/A")
            a_sev = a.get("severity", "N/A")

            severity_order = {"OK": 0, "INFO": 1, "WARNING": 2, "CRITICAL": 3, "N/A": -1}
            b_val = severity_order.get(b_sev, -1)
            a_val = severity_order.get(a_sev, -1)

            if b_val > a_val:
                status = "IMPROVED"
            elif b_val < a_val:
                status = "REGRESSED"
            else:
                status = "UNCHANGED"

            comparison.append({
                "check_id": key,
                "name": b.get("name") or a.get("name", key),
                "category": b.get("category") or a.get("category", ""),
                "before_severity": b_sev,
                "after_severity": a_sev,
                "before_output": b.get("output", "N/A"),
                "after_output": a.get("output", "N/A"),
                "status": status,
            })

        comparison.sort(key=lambda x: (
            0 if x["status"] == "REGRESSED" else
            1 if x["status"] == "UNCHANGED" else 2
        ))
        return comparison
