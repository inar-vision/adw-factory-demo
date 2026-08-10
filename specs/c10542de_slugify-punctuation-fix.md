# Plan: Fix `slugify()` punctuation, repeated-space, and padding handling

**Issue:** #1 — `slugify()` doesn't handle punctuation, repeated spaces, or padding

## Goal

Make the whole existing test suite in `tests/test_slugify.py` pass by fixing
`stringtools/slugify.py`. No behavior beyond what those tests specify.

## Current state (verified)

`stringtools/slugify.py` is currently:

```python
"""Turn a string into a URL-friendly slug."""


def slugify(text: str) -> str:
    return text.lower().replace(" ", "-")
```

Running the suite right now gives **3 failed, 2 passed**:

- `test_collapses_multiple_spaces` — got `multiple---spaces---here`, want `multiple-spaces-here`
- `test_strips_punctuation` — got `c++-is-great!`, want `c-is-great`
- `test_strips_leading_and_trailing_whitespace` — got `--padded--`, want `padded`

Passing already, and must keep passing:

- `test_basic` — `"Hello World"` → `hello-world`
- `test_leaves_existing_hyphens_alone` — `"already-hyphenated"` → `already-hyphenated`

## Files to touch

**`stringtools/slugify.py` only.**

Do not modify `tests/test_slugify.py`, `stringtools/__init__.py`, `README.md`,
or any other file. Do not add new test files. The issue asks for a fix to the
one module; everything else is out of scope.

## The change

Replace the entire contents of `stringtools/slugify.py` with exactly this:

```python
"""Turn a string into a URL-friendly slug."""

import re


def slugify(text: str) -> str:
    """Lowercase ``text`` and reduce it to a URL-friendly slug.

    Punctuation is dropped, runs of whitespace and hyphens collapse to a
    single hyphen, and leading/trailing hyphens are trimmed.
    """
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[-\s]+", "-", text)
    return text.strip("-")
```

### Why this exact form

The four steps are order-dependent — do not reorder them:

1. `lower()` first, so later steps only ever see lowercase.
2. `re.sub(r"[^\w\s-]", "", text)` **deletes** punctuation rather than
   replacing it with a separator. This is what makes `"C++ is Great!"` →
   `"c is great"` → `"c-is-great"`. Replacing punctuation with a hyphen
   instead would be a different (also plausible-looking) implementation, so
   be deliberate here: delete, don't substitute.
3. `re.sub(r"[-\s]+", "-", text)` collapses any run of whitespace and/or
   hyphens into a single hyphen. This is what fixes `"a   b"` → `"a-b"`, and
   it leaves `"already-hyphenated"` untouched (a lone hyphen re-substitutes
   to itself).
4. `strip("-")` — plain `"-"`, not `"-_"` — removes the leading/trailing
   hyphens that step 3 produced from padding, so `"  Padded  "` → `"padded"`.

`\w` is used deliberately (this matches Django's `slugify` convention). The
consequence: underscores and accented letters survive, so `"hello_world"` stays
`hello_world` and `"Café"` stays `café`. No test discriminates this from a
stricter `[a-z0-9]` class. Leave it as `\w` — do not swap the character class
mid-implementation.

`import re` must be added at the top; the file currently has no imports.

Edge cases fall out for free and do not need special-casing: `""` → `""`,
`"!!!"` → `""`, `"   "` → `""`. None of them raise.

## How to verify

`pytest` is **not** installed in this environment. The command in `README.md`
(`python3 -m pytest -q`) fails with `No module named pytest`, and there is no
`pytest` on `PATH`. Use `uv` instead:

```
uv run --with pytest python -m pytest -q
```

Run it from the repo root, **not** piped into `tail`/`head` — a pipe reports
the pipe's exit status, not pytest's.

**Success criterion:** the command exits **0** and reports **5 passed**. Judge
by exit status, not by scanning the output for words.
