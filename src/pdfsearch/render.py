"""Turn a highlighted page into the readable 'matching lines plus context' output."""

OPEN, CLOSE = ">>", "<<"


def match_blocks(text: str, context: int, max_blocks: int = 5):
    """Return (blocks, hidden). Each block is a list of (line, is_match) covering the lines
    that contain a highlight marker plus `context` lines on each side. Overlapping and touching
    blocks are merged. `hidden` counts blocks beyond `max_blocks`."""
    lines = text.split("\n")
    hits = [i for i, ln in enumerate(lines) if OPEN in ln or CLOSE in ln]
    ranges = []
    for i in hits:
        lo, hi = max(0, i - context), min(len(lines) - 1, i + context)
        if ranges and lo <= ranges[-1][1] + 1:
            ranges[-1][1] = max(ranges[-1][1], hi)
        else:
            ranges.append([lo, hi])
    hit_set = set(hits)
    blocks = [[(lines[j], j in hit_set) for j in range(lo, hi + 1)] for lo, hi in ranges]
    return blocks[:max_blocks], max(0, len(blocks) - max_blocks)


def format_hit(doc_id, name, page, text, context=4, full=False, max_blocks=5) -> str:
    head = f"[{doc_id}] {name} p.{page}"
    if full:
        body = [("> " if (OPEN in ln or CLOSE in ln) else "  ") + ln for ln in text.split("\n")]
        return head + "\n" + "\n".join("  " + b for b in body)
    blocks, hidden = match_blocks(text, context, max_blocks)
    out = [head]
    for n, block in enumerate(blocks):
        if n:
            out.append("    ...")
        out += [f"  {'>' if is_match else ' '} {ln}".rstrip() for ln, is_match in block]
    if hidden:
        out.append(f"    (+{hidden} more matching spots on this page; use `show` to read it all)")
    return "\n".join(out)
