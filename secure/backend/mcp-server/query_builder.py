"""
Stage 4: Safe Query Builder
Parses the LLM's proposed SQL with sqlglot, then rewrites:
  - SELECT * -> explicit allowed columns
  - removes forbidden columns from SELECT lists
  - rejects queries that reference tables the role can't access
  - rejects queries that reference forbidden columns in WHERE/ORDER/HAVING
"""

from typing import Dict, Tuple, Optional, List
import sqlglot
from sqlglot import exp

import rbac


def _table_names_in_query(tree: exp.Expression) -> List[str]:
    return [t.name for t in tree.find_all(exp.Table)]


def _table_aliases_in_query(tree: exp.Expression) -> Dict[str, str]:
    """Map every table alias/name used in SQL back to its real table name."""
    aliases: Dict[str, str] = {}
    for table in tree.find_all(exp.Table):
        real_name = table.name
        aliases[real_name] = real_name
        aliases[table.alias_or_name] = real_name
    return aliases


def _columns_referenced_anywhere(tree: exp.Expression) -> List[Tuple[Optional[str], str]]:
    """Return list of (table_alias_or_name, column_name) used anywhere in the query."""
    refs = []
    for col in tree.find_all(exp.Column):
        refs.append((col.table or None, col.name))
    return refs


def _expand_star(tree: exp.Expression, role: str) -> None:
    """Replace SELECT * with the role's allowed columns for each FROM table."""
    for select in tree.find_all(exp.Select):
        new_expressions = []
        changed = False
        for e in select.expressions:
            if isinstance(e, exp.Star):
                changed = True
                for tbl in select.find_all(exp.Table):
                    for col in rbac.allowed_columns(role, tbl.name):
                        new_expressions.append(exp.column(col, table=tbl.alias_or_name))
            elif isinstance(e, exp.Column) and isinstance(e.this, exp.Star):
                changed = True
                tbl_name = e.table
                for col in rbac.allowed_columns(role, tbl_name):
                    new_expressions.append(exp.column(col, table=tbl_name))
            else:
                new_expressions.append(e)
        if changed:
            select.set("expressions", new_expressions)


def build_safe_query(sql: str, role: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Rewrite `sql` into a role-safe version.
    Returns (safe_sql, None) on success, or (None, reason) on rejection.
    """
    try:
        tree = sqlglot.parse_one(sql, dialect="sqlite")
    except Exception as e:
        return None, f"Unparseable SQL: {e}"

    if not isinstance(tree, (exp.Select, exp.Union, exp.With)):
        return None, "Only SELECT queries are permitted."

    tables = _table_names_in_query(tree)
    table_aliases = _table_aliases_in_query(tree)
    if not tables:
        return None, "Query references no tables."

    for t in tables:
        if not rbac.allowed_columns(role, t):
            return None, f"Role '{role}' has no access to table '{t}'."

    _expand_star(tree, role)

    for table_ref, column in _columns_referenced_anywhere(tree):
        if table_ref:
            real_table = table_aliases.get(table_ref)
            if not real_table:
                return None, f"Unknown table or alias '{table_ref}' referenced."
            target_tables = [real_table]
        else:
            target_tables = tables

        for t in target_tables:
            allowed = rbac.allowed_columns(role, t)
            if allowed and column in _schema_columns(t) and column not in allowed:
                return None, f"Role '{role}' is not permitted to read column '{t}.{column}'."

    safe_sql = tree.sql(dialect="sqlite")
    return safe_sql, None


_SCHEMA = {
    "employees":    ["employee_id", "name", "department", "title", "salary",
                     "hire_date", "email", "manager_id", "ssn_last4"],
    "departments":  ["dept_id", "name", "budget", "head_count"],
    "payroll_notes": ["note_id", "employee_id", "note", "created_at"],
}


def _schema_columns(table: str) -> List[str]:
    return _SCHEMA.get(table, [])
