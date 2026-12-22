from __future__ import annotations

from functools import cache
from humpyToolz.dicttoolz import dissoc
from importlib import import_module
from inspect import getmembers, isfunction, Parameter, Signature, signature
from itertools import chain, repeat
from operator import attrgetter, itemgetter
from typing import Any, get_overloads, TYPE_CHECKING

if TYPE_CHECKING:
	from collections.abc import Callable, Iterable, Iterator, Mapping
	from types import FunctionType, ModuleType

def getPairsIdentityStub(identifierModule: str, moduleStubs: ModuleType) -> Iterator[tuple[int, Callable[..., Any]]]:
	boxOfMembers: list[tuple[str, FunctionType]] = getmembers(moduleStubs, isfunction)
	return zip(map(id, map(getattr, repeat(import_module(identifierModule)), map(itemgetter(0), boxOfMembers), repeat(None)))
		, map(itemgetter(1), boxOfMembers), strict=True)

@cache
def getLookupStubByIdentity() -> dict[int, Callable[..., Any]]:
	lookupSignatureStubs: dict[str, ModuleType] = import_module('humpyToolz._signatureStubs').lookupSignatureStubs
	lookupStubByIdentity: dict[int, Callable[..., Any]] = dict(chain.from_iterable(map(getPairsIdentityStub, lookupSignatureStubs.keys(), lookupSignatureStubs.values())))
	lookupStubByIdentity.pop(id(None), None)
	return lookupStubByIdentity

def getSignaturePython(func: Callable[..., Any]) -> Signature | None:
	try:
		return signature(func)
	except (ValueError, TypeError):
		return None

@cache
def getSignaturesStandard(func: Callable[..., Any], signatureStub: Callable[..., Any]) -> tuple[Signature, ...]:
	sigspec: Signature | None = getSignaturePython(func)
	if sigspec is not None:
		return (sigspec,)
	return tuple(map(signature, get_overloads(signatureStub) or (signatureStub,)))

def getSignatures(func: Callable[..., Any], sigspec: Signature | None = None) -> tuple[Signature, ...] | None:
	if sigspec is not None:
		return (sigspec,)
	signatureStub: Callable[..., Any] | None = getLookupStubByIdentity().get(id(func))
	if signatureStub is not None:
		return getSignaturesStandard(func, signatureStub)
	if not callable(func):
		return ()
	sigspec = getSignaturePython(func)
	if sigspec is None:
		return None
	return (sigspec,)

def signature_or_spec(func: Callable[..., Any]) -> Signature | None:
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func)
	if boxOfSignatures is not None and len(boxOfSignatures) == 1:
		return boxOfSignatures[0]
	return None

def agree(boxOfAnswers: Iterable[bool]) -> bool | None:
	answers: frozenset[bool] = frozenset(boxOfAnswers)
	if answers == {True}:
		return True
	if True in answers:
		return None
	return False

def getKinds(sigspec: Signature) -> Iterator[Any]:
	return map(attrgetter('kind'), sigspec.parameters.values())

def isPositionalRequired(parameter: Parameter) -> bool:
	return parameter.default is parameter.empty and parameter.kind in {parameter.POSITIONAL_ONLY, parameter.POSITIONAL_OR_KEYWORD}

def isKeywordAccepted(parameter: Parameter) -> bool:
	return parameter.default is not parameter.empty or parameter.kind in {parameter.KEYWORD_ONLY, parameter.VAR_KEYWORD}

def isPositionalOnly(parameter: Parameter) -> bool:
	return parameter.kind == parameter.POSITIONAL_ONLY

def countArgumentsRequired(sigspec: Signature) -> int:
	return sum(map(isPositionalRequired, sigspec.parameters.values()))

def hasVarargs(sigspec: Signature) -> bool:
	return Parameter.VAR_POSITIONAL in getKinds(sigspec)

def hasKeywords(sigspec: Signature) -> bool:
	return any(map(isKeywordAccepted, sigspec.parameters.values()))

def isArity(n: int, sigspec: Signature) -> bool:
	return countArgumentsRequired(sigspec) == n and not hasVarargs(sigspec) and not hasKeywords(sigspec)

def makeKeywordsBindable(sigspec: Signature, kwargs: Mapping[str, Any]) -> Mapping[str, Any]:
	if kwargs and Parameter.VAR_KEYWORD in getKinds(sigspec):
		return dissoc(kwargs, *map(attrgetter('name'), filter(isPositionalOnly, sigspec.parameters.values())))
	return kwargs

def hasKeywordsBindable(sigspec: Signature, kwargs: Mapping[str, Any]) -> bool:
	return Parameter.VAR_KEYWORD in getKinds(sigspec) or kwargs.keys().isdisjoint(
		map(attrgetter('name'), filter(isPositionalOnly, sigspec.parameters.values())))

def bindsArguments(sigspec: Signature, args: tuple[Any, ...], kwargs: Mapping[str, Any]) -> bool:
	#=SIN= Check before `bind`: from Python 3.12.4, it binds a keyword to a positional-only parameter that follows an omitted one.
	if not hasKeywordsBindable(sigspec, kwargs):
		return False
	try:
		sigspec.bind(*args, **makeKeywordsBindable(sigspec, kwargs))
	except TypeError:
		return False
	return True

def bindsArgumentsPartial(sigspec: Signature, args: tuple[Any, ...], kwargs: Mapping[str, Any]) -> bool:
	#=SIN= Check before `bind_partial`: from Python 3.12.4, it binds a keyword to a positional-only parameter that follows an omitted one.
	if not hasKeywordsBindable(sigspec, kwargs):
		return False
	try:
		sigspec.bind_partial(*args, **makeKeywordsBindable(sigspec, kwargs))
	except TypeError:
		return False
	return True

def num_required_args(func: Callable[..., Any], sigspec: Signature | None = None) -> int | None:
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func, sigspec)
	if boxOfSignatures is None:
		return None
	counts: frozenset[int] = frozenset(map(countArgumentsRequired, boxOfSignatures))
	if len(counts) == 1:
		return next(iter(counts))
	return None

def has_varargs(func: Callable[..., Any], sigspec: Signature | None = None) -> bool | None:
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func, sigspec)
	if boxOfSignatures is None:
		return None
	return agree(map(hasVarargs, boxOfSignatures))

def has_keywords(func: Callable[..., Any], sigspec: Signature | None = None) -> bool | None:
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func, sigspec)
	if boxOfSignatures is None:
		return None
	return agree(map(hasKeywords, boxOfSignatures))

def is_valid_args(
	func: Callable[..., Any], args: tuple[Any, ...], kwargs: Mapping[str, Any], sigspec: Signature | None = None
) -> bool | None:
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func, sigspec)
	if boxOfSignatures is None:
		return None
	return any(map(bindsArguments, boxOfSignatures, repeat(args), repeat(kwargs)))

def is_partial_args(
	func: Callable[..., Any], args: tuple[Any, ...], kwargs: Mapping[str, Any], sigspec: Signature | None = None
) -> bool | None:
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func, sigspec)
	if boxOfSignatures is None:
		return None
	return any(map(bindsArgumentsPartial, boxOfSignatures, repeat(args), repeat(kwargs)))

def is_arity(n: int, func: Callable[..., Any], sigspec: Signature | None = None) -> bool | None:
	"""Does a function have only n positional arguments?

	This function relies on introspection and does not call the function.
	Returns None if validity can't be determined.

	>>> def f(x):
	...     return x
	>>> is_arity(1, f)
	True
	>>> def g(x, y=1):
	...     return x + y
	>>> is_arity(1, g)
	False
	"""
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func, sigspec)
	if boxOfSignatures is None:
		return None
	return agree(map(isArity, repeat(n), boxOfSignatures))
