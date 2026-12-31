"""Verify explicit formatting of unordered tables without relaxing row associations."""

from collections import Counter
from decimal import ROUND_HALF_UP, Decimal

import sqlglot
from sqlglot import exp


def _selects(table):
    try:
        query = sqlglot.parse_one(table.get("sql") or "", read="doris")
    except sqlglot.errors.SqlglotError:
        return []
    if not isinstance(query, exp.Select):
        return []
    if [c.alias_or_name for c in query.selects] != table["columns"]:
        return []
    return [c.unalias() for c in query.selects]


def _join_text(expr, source, rows):
    args = expr.expressions
    if (
        len(args) != 3
        or not isinstance(args[1], exp.Literal)
        or not args[1].is_string
        or not args[1].this
    ):
        return None
    indexes = []
    for item in (args[0], args[2]):
        if not isinstance(item, exp.Column) or source.count(item) != 1:
            return None
        indexes.append(source.index(item))
    if indexes[0] == indexes[1]:
        return None
    pairs = [(row[indexes[0]], row[indexes[1]]) for row in rows]
    if any(not (a is b is None or (type(a) is str and type(b) is str)) for a, b in pairs):
        return None
    values = [None if a is None else a + args[1].this + b for a, b in pairs]
    # A separator can itself occur in a field. Reject collisions and partial NULLs.
    if len(set(values)) != len(set(pairs)):
        return None
    return indexes, values


def display_projection(reference, result):
    """Project complete Gold rows through a limited set of candidate SELECT expressions."""
    if not reference["rows"] or not result.get("sql"):
        return None
    source, targets = _selects(reference), _selects(result)
    if not source or not targets:
        return None
    names, columns = reference["columns"], result["columns"]
    left, right = reference["rows"], result["rows"]
    used, projection, details = set(), {}, {}
    for j, expr in enumerate(targets):
        if isinstance(expr, exp.Concat):
            if columns[j] in names:
                continue
            joined = _join_text(expr, source, left)
            if not joined:
                continue
            indexes, values = joined
        elif isinstance(expr, exp.Round) and isinstance(expr.this, (exp.Avg, exp.Sum)):
            digits = expr.args.get("decimals")
            if not isinstance(digits, exp.Literal) or not digits.is_int:
                continue
            places = int(digits.this)
            if not 1 <= places <= 12:
                continue
            candidates = []
            unit = Decimal(1).scaleb(-places)
            actual = Counter(Decimal(str(row[j])) for row in right)
            for i, measure in enumerate(source):
                if columns[j] in names and columns[j] != names[i]:
                    continue
                if not isinstance(measure, type(expr.this)) or not all(
                    type(row[i]) is float for row in left
                ):
                    continue
                rounded = [
                    Decimal(str(row[i])).quantize(unit, rounding=ROUND_HALF_UP) for row in left
                ]
                if len(actual) > 1 and Counter(rounded) == actual:
                    candidates.append((i, rounded))
            if len(candidates) != 1:
                continue
            i, values = candidates[0]
            indexes = [i]
        else:
            continue
        if any(i in used or (names[i] in columns and columns[j] != names[i]) for i in indexes):
            return None
        used.update(indexes)
        details[columns[j]] = {"reference": [names[i] for i in indexes], "sql": expr.sql()}
        projection[j] = values
    if not details:
        return None
    for i, name in enumerate(names):
        if i in used:
            continue
        values = [row[i] for row in left]
        if name in columns:
            j = columns.index(name)
        else:
            choices = [
                k
                for k, col in enumerate(columns)
                if k not in projection
                and col not in names
                and len(set(values)) > 1
                and Counter(row[k] for row in right) == Counter(values)
            ]
            if len(choices) != 1:
                return None
            j = choices[0]
        projection[j] = values
        details[columns[j]] = {"reference": [name]}

    def cell(value):
        if type(value) in (int, float, Decimal):
            return Decimal(str(value))
        return (type(value), value)

    expected = Counter(tuple(cell(col[i]) for col in projection.values()) for i in range(len(left)))
    actual = Counter(tuple(cell(row[j]) for j in projection) for row in right)
    return details if actual == expected else None
