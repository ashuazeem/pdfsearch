"""Query helpers."""


def prefix_query(q: str) -> str:
    """'annual report' -> '"annual"* AND "report"*' (every word matches as a prefix)."""
    terms = [t.replace('"', "") for t in q.split()]
    return " AND ".join(f'"{t}"*' for t in terms if t)
