"""
Stage 2-3: Role-Based Access Control and Field-Level Security
Resolves which columns a role is allowed to read from each table.
"""

import json
import os
from typing import Dict, List, Optional

_ROLES_PATH = os.path.join(os.path.dirname(__file__), "config", "roles.json")

with open(_ROLES_PATH) as f:
    _ROLES = json.load(f)


def known_role(role: str) -> bool:
    return role in _ROLES


def allowed_columns(role: str, table: str) -> List[str]:
    """Return the list of columns `role` can read from `table`. Empty list means no access."""
    if role not in _ROLES:
        return []
    return list(_ROLES[role]["tables"].get(table, []))


def allowed_tables(role: str) -> List[str]:
    """Return the list of tables this role has any access to."""
    if role not in _ROLES:
        return []
    return [t for t, cols in _ROLES[role]["tables"].items() if cols]


def forbidden_columns(role: str, table: str, all_columns: List[str]) -> List[str]:
    """Columns in `table` that `role` is NOT allowed to read."""
    allowed = set(allowed_columns(role, table))
    return [c for c in all_columns if c not in allowed]


def role_description(role: str) -> Optional[str]:
    return _ROLES.get(role, {}).get("description")


def all_roles() -> Dict[str, dict]:
    return _ROLES
