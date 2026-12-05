"""Constants for the Harfang integration."""

from __future__ import annotations

from datetime import timedelta
import logging
import re

DOMAIN = "harfang"
LOGGER = logging.getLogger(__package__)

# Harfang reads the day of the person at most every ten minutes; the unread
# count follows new mail. Once a minute is what Harfang's own YAML example uses.
SCAN_INTERVAL = timedelta(seconds=60)
TIMEOUT = 30

# Tokens made in Harfang (Settings → Home Assistant): "hf_" and 43 base64url characters.
TOKEN_RE = re.compile(r"^hf_[\w-]{43}$")
PATH = "/api/maison"
