"""Describe the types of values in the annotations of `humpyToolz`.

(AI generated docstring)

You can use these types to annotate a function that passes its own arguments to `humpyToolz`. The
module also exports the protocols of `optype` that some annotations use, such as `CanGetitem` and
`SupportsGetItem`, which is the same protocol.

Contents
--------
Protocols
	CanGetSetitem
		Describe an object that gets and sets items by key.
	Randomable
		Describe an object that has a method `random`, as `random.Random` has.

Type aliases
	SupportsRichComparison
		Describe a value that supports `<` or `>` with values of the same type.
"""
from __future__ import annotations

from optype import (
	CanBool as SupportsBool, CanGetitem, CanGetitem as SupportsGetItem, CanGt as SupportsDunderGT, CanGtSame, CanLt as SupportsDunderLT,
	CanLtSame, CanSetitem)
from typing import Protocol

class CanGetSetitem[Key, Value](CanGetitem[Key, Value], CanSetitem[Key, Value], Protocol):
	"""Describe an object that supports both `container[key]` and `container[key] = value`.

	(AI generated docstring)
	"""

class Randomable(Protocol):
	"""Protocol for objects exposing a ``random() -> float`` method."""

	def random(self) -> float: ...

type SupportsRichComparison = CanLtSame | CanGtSame
"""Describe a value that supports `<` or `>` with values of the same type.

(AI generated docstring)

`topk` requires this type of each item that it compares, or of each key when you supply a key.
"""
