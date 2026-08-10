from stringtools import slugify


def test_basic():
    assert slugify("Hello World") == "hello-world"


def test_collapses_multiple_spaces():
    assert slugify("Multiple   spaces   here") == "multiple-spaces-here"


def test_strips_punctuation():
    assert slugify("C++ is Great!") == "c-is-great"


def test_strips_leading_and_trailing_whitespace():
    assert slugify("  Padded  ") == "padded"


def test_leaves_existing_hyphens_alone():
    assert slugify("already-hyphenated") == "already-hyphenated"
