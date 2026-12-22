"""Static type assertions about `dicttoolz.pyi`: a type checker reads this module, and nothing runs it.

(AI generated docstring)

The parameters declare each type, so a checker cannot narrow an argument to the type of a literal.
"""
from __future__ import annotations

from humpyToolz.dicttoolz import get_in
from typing import assert_type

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
