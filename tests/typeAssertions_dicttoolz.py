"""Static type assertions about `dicttoolz.pyi`: a type checker reads this module, and nothing runs it.

(AI generated docstring)

The parameters declare each type, so a checker cannot narrow an argument to the type of a literal.
"""
from __future__ import annotations

from humpyToolz.dicttoolz import (
	assoc, associateKeyValue, dissoc, dissociatePile, filterItem, filterKey, filterValue, get_in, itemfilter, itemmap, keyfilter, keymap,
	mapItem, mapKey, mapValue, valfilter, valmap)
from typing import assert_type, TYPE_CHECKING

if TYPE_CHECKING:
	from collections.abc import Callable

def get_inLists(coll2: list[list[int]], coll3: list[list[list[int]]], coll4: list[list[list[list[int]]]], default: str) -> None:
	assert_type(get_in((2, 3), coll2), int | None)
	assert_type(get_in((2, 3), coll2, default), int | str)
	assert_type(get_in((2, 3), coll2, no_default=True), int)
	assert_type(get_in((2, 3), coll2, default, no_default=True), int)

	assert_type(get_in((2, 3, 5), coll3), int | None)
	assert_type(get_in((2, 3, 5), coll3, default), int | str)
	assert_type(get_in((2, 3, 5), coll3, no_default=True), int)
	assert_type(get_in((2, 3, 5), coll3, default, no_default=True), int)

	assert_type(get_in((2, 3, 5, 7), coll4), int | None)
	assert_type(get_in((2, 3, 5, 7), coll4, default), int | str)
	assert_type(get_in((2, 3, 5, 7), coll4, no_default=True), int)
	assert_type(get_in((2, 3, 5, 7), coll4, default, no_default=True), int)

def get_inDictionaries(
	coll2: dict[str, dict[str, int]], coll3: dict[str, dict[str, dict[str, int]]], coll4: dict[str, dict[str, dict[str, dict[str, int]]]], default: str
) -> None:
	assert_type(get_in(('N', 'E'), coll2), int | None)
	assert_type(get_in(('N', 'E'), coll2, default), int | str)
	assert_type(get_in(('N', 'E'), coll2, no_default=True), int)
	assert_type(get_in(('N', 'E'), coll2, default, no_default=True), int)

	assert_type(get_in(('N', 'E', 'S'), coll3), int | None)
	assert_type(get_in(('N', 'E', 'S'), coll3, default), int | str)
	assert_type(get_in(('N', 'E', 'S'), coll3, no_default=True), int)
	assert_type(get_in(('N', 'E', 'S'), coll3, default, no_default=True), int)

	assert_type(get_in(('N', 'E', 'S', 'W'), coll4), int | None)
	assert_type(get_in(('N', 'E', 'S', 'W'), coll4, default), int | str)
	assert_type(get_in(('N', 'E', 'S', 'W'), coll4, no_default=True), int)
	assert_type(get_in(('N', 'E', 'S', 'W'), coll4, default, no_default=True), int)

def aliases(
	d: dict[str, int], key: str, value: int, itemKept: Callable[[tuple[str, int]], bool], keyKept: Callable[[str], bool]
	, valueKept: Callable[[int], bool], swapItem: Callable[[tuple[str, int]], tuple[int, str]], measureKey: Callable[[str], int]
	, formatValue: Callable[[int], str]
) -> None:
	assert_type(associateKeyValue(d, key, value), dict[str, int])
	assert_type(assoc(d, key, value), dict[str, int])

	assert_type(dissociatePile(d, key), dict[str, int])
	assert_type(dissoc(d, key), dict[str, int])

	assert_type(filterItem(itemKept, d), dict[str, int])
	assert_type(itemfilter(itemKept, d), dict[str, int])

	assert_type(filterKey(keyKept, d), dict[str, int])
	assert_type(keyfilter(keyKept, d), dict[str, int])

	assert_type(filterValue(valueKept, d), dict[str, int])
	assert_type(valfilter(valueKept, d), dict[str, int])

	assert_type(mapItem(swapItem, d), dict[int, str])
	assert_type(itemmap(swapItem, d), dict[int, str])

	assert_type(mapKey(measureKey, d), dict[int, int])
	assert_type(keymap(measureKey, d), dict[int, int])

	assert_type(mapValue(formatValue, d), dict[str, str])
	assert_type(valmap(formatValue, d), dict[str, str])
