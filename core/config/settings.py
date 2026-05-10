# core/config/settings.py

import os

DISABLE_AUTH = os.getenv("DISABLE_AUTH", "false").lower() == "true"