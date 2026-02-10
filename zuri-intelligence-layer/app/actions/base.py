# app/actions/base.py

from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class ActionResult:
    success: bool
    message: str
    metadata: Optional[Dict] = None
