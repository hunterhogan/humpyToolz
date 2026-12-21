"""Every example in the docstrings of each module is a reference; `doctest` runs them, and none may fail.

`humpyToolz/__init__.py` re-exports its functions without examples of its own, so it is not a member. Examples marked
`+SKIP` print a `dict` whose order or a `set` whose repr `doctest` cannot compare; the test modules assert those values.
"""
from __future__ import annotations

from tests import assertEqualTo
from typing import TYPE_CHECKING
import doctest
import humpyToolz.curried
import humpyToolz.dicttoolz
import humpyToolz.functoolz
import humpyToolz.itertoolz
import humpyToolz.recipes
import pytest

if TYPE_CHECKING:
	from types import ModuleType

@pytest.mark.parametrize('module', (
	humpyToolz.curried, humpyToolz.dicttoolz, humpyToolz.functoolz, humpyToolz.itertoolz, humpyToolz.recipes,
), ids=('curried', 'dicttoolz', 'functoolz', 'itertoolz', 'recipes'))
def test_doctest(module: ModuleType) -> None:
	testResults: doctest.TestResults = doctest.testmod(module)
	assertEqualTo((testResults.failed, 0 < testResults.attempted), (0, True), doctest.testmod.__name__, module)
