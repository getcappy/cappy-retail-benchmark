"""Verify ranked results per group when the reference orders by group and rank."""

import math
import re
from collections import defaultdict
from decimal import Decimal, InvalidOperation

import sqlglot
from sqlglot import exp


def _layout(sql, names):
    try:
        query = sqlglot.parse_one(sql, read="doris")
    except sqlglot.errors.SqlglotError:
        return None
    order = query.args.get("order")
    if not isinstance(query, exp.Select) or not order or len(order.expressions) != 2:
        return None
    group, rank = (term.this for term in order.expressions)
    if not isinstance(group, exp.Column) or not isinstance(rank, exp.Column):
        return None
    if group.name not in names or [e.alias_or_name for e in query.selects] != names:
        return None
    if not any(
        isinstance(window.this, (exp.RowNumber, exp.Rank, exp.DenseRank))
        and window.args.get("partition_by")
        and isinstance(window.parent, exp.Alias)
        and window.parent.alias == rank.name
        for window in query.find_all(exp.Window)
    ):
        return None
    places = {}
    for column in query.selects:
        expr = column.unalias()
        if isinstance(expr, exp.Round):
            digits = expr.args.get("decimals")
            if isinstance(digits, exp.Literal) and digits.is_int and 0 <= int(digits.this) <= 12:
                places[column.alias_or_name] = int(digits.this)
    return group.name, places


def _groups(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[row[key]].append(row)
    return groups


def _display_equal(expected, actual, places):
    if type(expected) is type(actual) and expected == actual:
        return True
    if places is None or expected is None or actual is None:
        return False
    try:
        target, value = Decimal(str(expected)), Decimal(str(actual))
        if not target.is_finite() or not value.is_finite():
            return False
        # Half a display unit, with a small allowance for binary summation at the boundary.
        unit = Decimal(1).scaleb(-places)
        fuzz = min(Decimal(str(8 * math.ulp(float(value)))), unit * Decimal("0.000001"))
        return abs(target - value) <= unit / 2 + fuzz
    except (InvalidOperation, OverflowError, ValueError):
        return False


def grouped_projection(reference, result):
    """Return evidence only for complete, shape-checked inputs from compare_complete."""
    sql = reference.get("sql") or ""
    if not re.search(r"\bpartition\s+by\b", sql, re.I):
        return None
    names, columns = reference["columns"], result["columns"]
    layout = _layout(sql, names)
    if not layout:
        return None
    group, places = layout
    if group not in columns:
        return None
    left = _groups(reference["rows"], names.index(group))
    right = _groups(result["rows"], columns.index(group))
    if left.keys() != right.keys() or not any(len(rows) > 1 for rows in left.values()):
        return None
    if any(len(rows) != len(right[key]) for key, rows in left.items()):
        return None
    pairs = [(a, b) for key in left for a, b in zip(left[key], right[key], strict=True)]
    mapping = {}
    for i, name in enumerate(names):
        if name in columns:
            choices = [name]
        else:
            if len({a[i] for a, _ in pairs}) < 2:
                return None
            choices = [col for col in columns if col not in names]
        matches = [
            col
            for col in choices
            if all(_display_equal(a[i], b[columns.index(col)], places.get(name)) for a, b in pairs)
        ]
        if len(matches) != 1 or matches[0] in mapping.values():
            return None
        mapping[name] = matches[0]
    return mapping, {"group": group, "groups": len(left), "display_decimals": places}
