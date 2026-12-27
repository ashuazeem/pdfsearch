from pdfsearch.query import prefix_query


def test_single_word():
    assert prefix_query("consult") == '"consult"*'


def test_multiple_words_are_anded():
    assert prefix_query("annual  report") == '"annual"* AND "report"*'


def test_quotes_are_stripped_so_input_cannot_break_syntax():
    assert prefix_query('con"sult') == '"consult"*'


def test_empty():
    assert prefix_query("   ") == ""
