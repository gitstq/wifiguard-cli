"""
WiFiGuard-CLI Entry Point
Allows running as: python -m wifiguard
"""

import sys
from .cli import main

if __name__ == "__main__":
    sys.exit(main())
