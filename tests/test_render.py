from pdfsearch.render import format_hit, match_blocks

PAGE = "\n".join(["one", "two", "three", "four >>hit<< here", "five", "six", "seven", "eight",
                  "nine", "ten", "eleven", "twelve >>hit<<", "thirteen"])


def test_context_lines_around_match():
    blocks, hidden = match_blocks(PAGE, context=1)
    assert hidden == 0
    assert [ln for ln, _ in blocks[0]] == ["three", "four >>hit<< here", "five"]
    assert [m for _, m in blocks[0]] == [False, True, False]


def test_overlapping_blocks_merge():
    blocks, _ = match_blocks(PAGE, context=4)
    assert len(blocks) == 1          # the two matches are 8 lines apart, contexts touch


def test_separate_blocks_get_separator_and_cap():
    out = format_hit(1, "a.pdf", 2, PAGE, context=0)
    assert out.splitlines()[0] == "[1] a.pdf p.2"
    assert "    ..." in out and out.count(">") >= 2
    capped = format_hit(1, "a.pdf", 2, PAGE, context=0, max_blocks=1)
    assert "+1 more matching spots" in capped


def test_context_is_clipped_at_page_edges():
    blocks, _ = match_blocks(">>hit<<\nnext", context=5)
    assert [ln for ln, _ in blocks[0]] == [">>hit<<", "next"]


def test_full_page_marks_matching_lines():
    out = format_hit(3, "b.pdf", 1, PAGE, full=True)
    assert "eleven" in out and "one" in out
    assert any(ln.lstrip().startswith("> ") and "hit" in ln for ln in out.splitlines())
