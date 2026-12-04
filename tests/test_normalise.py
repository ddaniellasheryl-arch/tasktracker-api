"""Unit tests of the title normaliser."""

import pytest

from app.tasks import _normalise


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("a\t\tb", "a b"),
        ("x\x00y", "xy"),
        ("  hi  ", "hi"),
        ("Hello WORLD", "Hello WORLD"),
        ("A" * 130, "A" + "a" * 119),
    ],
)
def test_normalise(raw, expected):
    assert _normalise(raw) == expected
