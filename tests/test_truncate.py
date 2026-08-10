from stringtools import truncate


def test_returns_text_unchanged_when_it_fits():
    assert truncate("hello", 10) == "hello"


def test_returns_text_unchanged_at_exact_length():
    assert truncate("hello", 5) == "hello"


def test_truncates_and_appends_default_suffix():
    assert truncate("hello world", 8) == "hello..."


def test_result_never_exceeds_max_length():
    assert len(truncate("a much longer sentence than the limit allows", 12)) == 12


def test_custom_suffix():
    assert truncate("hello world", 7, suffix=">>") == "hello>>"


def test_empty_string():
    assert truncate("", 5) == ""


def test_max_length_shorter_than_suffix():
    assert truncate("hello world", 2, suffix="...") == ".."
