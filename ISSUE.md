## Bug

`stringtools.slugify()` produces broken slugs in a few common cases:

- Multiple consecutive spaces aren't collapsed: `"a   b"` becomes `"a---b"` instead of `"a-b"`.
- Punctuation is left in: `"C++ is Great!"` becomes `"c++-is-great!"` instead of `"c-is-great"`.
- Leading/trailing whitespace becomes leading/trailing hyphens instead of being stripped.

The full expected behavior is captured in `tests/test_slugify.py` — several of those tests currently fail. Please fix `stringtools/slugify.py` so the whole suite passes.
