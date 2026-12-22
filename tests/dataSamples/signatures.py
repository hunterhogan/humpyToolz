"""Callables that exist to carry one signature each, named by their parameters; every body returns `None`."""
from __future__ import annotations

from typing import Any, ClassVar, override

def signatureEmpty() -> None:
	return None

def signatureX(x: object) -> None:
	return None

def signatureXDefault1(x: object = 1) -> None:
	return None

def signatureArgs(*args: object) -> None:
	return None

def signatureKwargs(**kwargs: object) -> None:
	return None

def signatureXArgs(x: object, *args: object) -> None:
	return None

def signatureXYDefault1Kwargs(x: object, y: object = 1, **kwargs: object) -> None:
	return None

def signatureABDefaultsCD(a: object, b: object, c: object = 3, d: object = 4) -> None:
	return None

def signatureXYArgsKwargs(x: object, y: object, *args: object, **kwargs: object) -> None:
	return None

def signatureFuncDefaultNone(func: object = None) -> None:
	return None

def signatureXPositionalOnly(x: object, /) -> None:
	return None

def signatureXKeywordOnly(*, x: object) -> None:
	return None

def signatureLikePartial(func: object, /, *args: object, **keywords: object) -> None:
	return None

class CallableSignatureWrong:
	"""Callable whose `__signature__` is not a `Signature`, so `inspect.signature` raises `TypeError` instead of `ValueError`.

	(AI generated docstring)
	"""

	__signature__: ClassVar[Any] = 34

	def __call__(self) -> None:
		return None

	@override
	def __repr__(self) -> str:
		return f'{type(self).__name__}()'

signatureWrong: CallableSignatureWrong = CallableSignatureWrong()

class CallableXUnhashable:
	"""Callable with the signature of `signatureX` whose instances have no hash.

	(AI generated docstring)
	"""

	__hash__: ClassVar[None] = None

	def __call__(self, x: object) -> None:
		return None

	@override
	def __repr__(self) -> str:
		return f'{type(self).__name__}()'

signatureXUnhashable: CallableXUnhashable = CallableXUnhashable()
