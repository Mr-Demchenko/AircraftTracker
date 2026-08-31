from __future__ import annotations

import pytest

from src.models import Aircraft


@pytest.fixture
def aircraft() -> list[Aircraft]:
    return [
        Aircraft("abc123", "TEST1", "Spain", 250, 10_000, 40.0, -3.0),
        Aircraft("def456", "TEST2", "Germany", 200, 8_000, 41.0, -4.0),
        Aircraft("789abc", "TEST3", "Spain", 300, 12_000, 42.0, -5.0),
    ]
