"""
DV ShieldPi - Raspberry Pi Security Hardening Assistant
By: DV Security Tools
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.gui.app import DVShieldPiApp

if __name__ == "__main__":
    app = DVShieldPiApp()
    app.mainloop()
