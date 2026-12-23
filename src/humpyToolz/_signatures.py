"""Answer questions about the signature of a callable for `curry` and `memoize`.

(AI generated docstring)

`curry` asks whether more arguments could complete a call, and `memoize` asks which arguments the key
of a cached result must include. Python answers through `inspect.signature` for most callables, but it
has no signature for some callables of `builtins`, `functools`, and `itertools`, or for the compiled
classes of `humpyToolz`. For those callables, this module reads `humpyToolz._signatureStubs`, which
`factory/signatureStubs.py` generates.

A callable can have several signatures, as `max` does, or a signature that nothing can read. A public
function therefore returns `None` when the signatures don't settle its question.

Contents
--------
Questions about a callable
	has_keywords
		Test for a parameter with a default, a keyword-only parameter, or `**kwargs`.
	has_varargs
		Test whether a callable accepts any number of positional arguments.
	is_arity
		Test whether a callable takes exactly `n` positional arguments and nothing else.
	num_required_args
		Count the positional arguments that a callable requires.
	signature_or_spec
		Obtain the one signature of a callable.

Questions about a call
	is_partial_args
		Test whether arguments could be part of a valid call.
	is_valid_args
		Test whether arguments make a complete, valid call.
"""
from __future__ import annotations

from functools import cache
from humpyToolz.dicttoolz import dissociatePile
from importlib import import_module
from inspect import getmembers, isfunction, Parameter, Signature, signature
from itertools import chain, repeat
from operator import attrgetter, itemgetter
from typing import Any, get_overloads, TYPE_CHECKING

if TYPE_CHECKING:
	from collections.abc import Callable, Iterable, Iterator, Mapping
	from types import FunctionType, ModuleType

def getPairsIdentityStub(identifierModule: str, moduleStubs: ModuleType) -> Iterator[tuple[int, Callable[..., Any]]]:
	"""I use this to pair the `id` of each runtime callable with the stub that has its signatures.

	(AI generated docstring)

	A stub can name a callable that the running version of Python lacks. The `id` in that pair is the
	`id` of `None`, which `getLookupStubByIdentity` removes.

	Parameters
	----------
	identifierModule : str
		Name of the module that has the runtime callables.
	moduleStubs : ModuleType
		Generated module that has one stub for each of those callables, under the same name.

	Returns
	-------
	pairsIdentityStub : Iterator[tuple[int, Callable[..., Any]]]
		Pairs of a runtime callable's `id` and its stub.
	"""
	boxOfMembers: list[tuple[str, FunctionType]] = getmembers(moduleStubs, isfunction)
	return zip(map(id, map(getattr, repeat(import_module(identifierModule)), map(itemgetter(0), boxOfMembers), repeat(None)))
		, map(itemgetter(1), boxOfMembers), strict=True)

@cache
def getLookupStubByIdentity() -> dict[int, Callable[..., Any]]:
	"""I use this to look up the stub of a runtime callable by the `id` of the callable.

	(AI generated docstring)

	The `id` identifies exactly one object, which a name does not. A wrapper can copy `__module__` and
	`__qualname__` from the callable that it wraps, as a `curry` with bound arguments does, and that
	wrapper must not get the stub of the wrapped callable. An `id` also works for a callable that is
	not hashable. Python never unloads the modules that own these callables, so no other object ever
	gets the same `id`.

	Returns
	-------
	lookupStubByIdentity : dict[int, Callable[..., Any]]
		Stub of each callable that `humpyToolz._signatureStubs` describes.
	"""
	lookupSignatureStubs: dict[str, ModuleType] = import_module('humpyToolz._signatureStubs').lookupSignatureStubs
	lookupStubByIdentity: dict[int, Callable[..., Any]] = dict(chain.from_iterable(map(getPairsIdentityStub, lookupSignatureStubs.keys(), lookupSignatureStubs.values())))
	lookupStubByIdentity.pop(id(None), None)
	return lookupStubByIdentity

def getSignaturePython(func: Callable[..., Any]) -> Signature | None:
	"""I use this to get the signature that Python itself reports for `func`.

	(AI generated docstring)

	`factory/signatureStubs.py` also uses `getSignaturePython`, to prefer Python's own signature to
	the signatures in typeshed.

	Parameters
	----------
	func : Callable[..., Any]
		Callable to inspect.

	Returns
	-------
	sigspec : Signature | None
		Result of `inspect.signature`, or `None` when `inspect.signature` cannot make a signature.
	"""
	try:
		return signature(func)
	except (ValueError, TypeError):
		return None

@cache
def getSignaturesStandard(func: Callable[..., Any], signatureStub: Callable[..., Any]) -> tuple[Signature, ...]:
	"""I use this to get every signature of a callable that has a stub.

	(AI generated docstring)

	Python's own signature describes the running version of Python, so `getSignaturesStandard` prefers
	it. The stub answers only when Python has no signature for `func`.

	Parameters
	----------
	func : Callable[..., Any]
		Callable to inspect.
	signatureStub : Callable[..., Any]
		Stub of `func`. A stub with overloads has one signature for each overload.

	Returns
	-------
	boxOfSignatures : tuple[Signature, ...]
		The one signature that Python reports, or else each signature of `signatureStub`.
	"""
	sigspec: Signature | None = getSignaturePython(func)
	if sigspec is not None:
		return (sigspec,)
	return tuple(map(signature, get_overloads(signatureStub) or (signatureStub,)))

def getSignatures(func: Callable[..., Any], sigspec: Signature | None = None) -> tuple[Signature, ...] | None:
	"""I use this to get every signature of `func`, for each question that this module answers.

	(AI generated docstring)

	The empty `tuple` and `None` have different meanings. With an empty `tuple`, the answer is
	certain: no arguments make a valid call. With `None`, nothing is known, so the caller must also
	answer `None`.

	Parameters
	----------
	func : Callable[..., Any]
		Object to inspect.
	sigspec : Signature | None = None
		Signature that the caller already has. A supplied `sigspec` is the only signature in the
		result.

	Returns
	-------
	boxOfSignatures : tuple[Signature, ...] | None
		Each signature of `func`. The `tuple` is empty when `inspect.signature` raises `TypeError`,
		because `func` is not callable or has a wrong signature. The result is `None` when
		`inspect.signature` raises `ValueError`, because Python has no signature for `func`.
	"""
	if sigspec is not None:
		return (sigspec,)
	signatureStub: Callable[..., Any] | None = getLookupStubByIdentity().get(id(func))
	if signatureStub is not None:
		return getSignaturesStandard(func, signatureStub)
	try:
		return (signature(func),)
	except ValueError:
		return None
	except TypeError:
		return ()

def signature_or_spec(func: Callable[..., Any]) -> Signature | None:
	"""Obtain the one signature of a callable.

	(AI generated docstring)

	You can pass the result as `sigspec` to the other functions of this module, so that they don't
	inspect the same callable again.

	Parameters
	----------
	func : Callable[..., Any]
		Callable to inspect.

	Returns
	-------
	sigspec : Signature | None
		The signature of `func`, or `None` when `func` has several signatures, has no signature that
		Python or `humpyToolz._signatureStubs` can provide, or is not callable.
	"""
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func)
	if boxOfSignatures is not None and len(boxOfSignatures) == 1:
		return boxOfSignatures[0]
	return None

def agree(boxOfAnswers: Iterable[bool]) -> bool | None:
	"""I use this to combine the answers of several signatures into one answer for the callable.

	(AI generated docstring)

	Parameters
	----------
	boxOfAnswers : Iterable[bool]
		Answer of each signature to the same question.

	Returns
	-------
	answer : bool | None
		`True` when every signature answers `True`, `None` when only some do, and `False` when none
		does. Without any signature, the answer is `False`.
	"""
	answers: frozenset[bool] = frozenset(boxOfAnswers)
	if answers == {True}:
		return True
	if True in answers:
		return None
	return False

def getKinds(sigspec: Signature) -> Iterator[Any]:
	"""I use this to get the `kind` of each parameter of `sigspec`, such as `Parameter.VAR_KEYWORD`.

	(AI generated docstring)
	"""
	return map(attrgetter('kind'), sigspec.parameters.values())

def isPositionalRequired(parameter: Parameter) -> bool:
	"""I use this to recognize a parameter that needs an argument and accepts it by position.

	(AI generated docstring)

	A required keyword-only parameter does not qualify, and neither does `*args`.
	"""
	return parameter.default is parameter.empty and parameter.kind in {parameter.POSITIONAL_ONLY, parameter.POSITIONAL_OR_KEYWORD}

def isKeywordAccepted(parameter: Parameter) -> bool:
	"""I use this to recognize a parameter that `has_keywords` counts as a keyword parameter.

	(AI generated docstring)

	I keep the meaning from toolz, which is not whether a call can pass the parameter by keyword. A
	parameter with a default, a keyword-only parameter, and `**kwargs` qualify. A required parameter
	such as `x` in `def f(x)` does not qualify, although `f(x=1)` is a valid call.
	"""
	return parameter.default is not parameter.empty or parameter.kind in {parameter.KEYWORD_ONLY, parameter.VAR_KEYWORD}

def isPositionalOnly(parameter: Parameter) -> bool:
	"""I use this to recognize a parameter that no keyword argument can fill.

	(AI generated docstring)
	"""
	return parameter.kind == parameter.POSITIONAL_ONLY

def countArgumentsRequired(sigspec: Signature) -> int:
	"""I use this to count the positional arguments that every call with this signature needs.

	(AI generated docstring)
	"""
	return sum(map(isPositionalRequired, sigspec.parameters.values()))

def hasVarargs(sigspec: Signature) -> bool:
	"""I use this to answer the question of `has_varargs` for one signature.

	(AI generated docstring)
	"""
	return Parameter.VAR_POSITIONAL in getKinds(sigspec)

def hasKeywords(sigspec: Signature) -> bool:
	"""I use this to answer the question of `has_keywords` for one signature.

	(AI generated docstring)
	"""
	return any(map(isKeywordAccepted, sigspec.parameters.values()))

def isArity(n: int, sigspec: Signature) -> bool:
	"""I use this to answer the question of `is_arity` for one signature.

	(AI generated docstring)
	"""
	return countArgumentsRequired(sigspec) == n and not hasVarargs(sigspec) and not hasKeywords(sigspec)

def makeKeywordsBindable(sigspec: Signature, kwargs: Mapping[str, Any]) -> Mapping[str, Any]:
	"""I use this to remove the keyword arguments that Python accepts but `Signature.bind` refuses.

	(AI generated docstring)

	When a function has `**kwargs`, Python puts a keyword argument that has the name of a
	positional-only parameter into `**kwargs`. For example, `partial(print, func=print)` is a valid
	call. `Signature.bind` raises `TypeError` for that keyword argument, so I remove it before I bind
	the others. The removed argument can't make the call invalid, because `**kwargs` accepts any name.

	Parameters
	----------
	sigspec : Signature
		Signature that will bind the arguments.
	kwargs : Mapping[str, Any]
		Keyword arguments of the call.

	Returns
	-------
	keywordsBindable : Mapping[str, Any]
		Keyword arguments to bind. Without `**kwargs` in `sigspec`, `kwargs` returns unchanged.
	"""
	if kwargs and Parameter.VAR_KEYWORD in getKinds(sigspec):
		return dissociatePile(kwargs, *map(attrgetter('name'), filter(isPositionalOnly, sigspec.parameters.values())))
	return kwargs

def hasKeywordsBindable(sigspec: Signature, kwargs: Mapping[str, Any]) -> bool:
	"""I use this to reject a call that passes a positional-only parameter by keyword.

	(AI generated docstring)

	Python raises `TypeError` for that call unless the function has `**kwargs`, which accepts the
	keyword argument. `makeKeywordsBindable` explains that case.

	Parameters
	----------
	sigspec : Signature
		Signature to test.
	kwargs : Mapping[str, Any]
		Keyword arguments of the call.

	Returns
	-------
	keywordsAreBindable : bool
		`False` when `kwargs` has the name of a positional-only parameter and `sigspec` has no
		`**kwargs`; otherwise, `True`. `True` does not mean that the other names are valid.
	"""
	return Parameter.VAR_KEYWORD in getKinds(sigspec) or kwargs.keys().isdisjoint(
		map(attrgetter('name'), filter(isPositionalOnly, sigspec.parameters.values())))

def bindsArguments(sigspec: Signature, args: tuple[Any, ...], kwargs: Mapping[str, Any]) -> bool:
	"""I use this to test whether the arguments make a complete, valid call with one signature.

	(AI generated docstring)
	"""
	#=SIN= Check before `bind`: from Python 3.12.4, it binds a keyword to a positional-only parameter that follows an omitted one.
	if not hasKeywordsBindable(sigspec, kwargs):
		return False
	try:
		sigspec.bind(*args, **makeKeywordsBindable(sigspec, kwargs))
	except TypeError:
		return False
	return True

def bindsArgumentsPartial(sigspec: Signature, args: tuple[Any, ...], kwargs: Mapping[str, Any]) -> bool:
	"""I use this to test whether the arguments could be part of a valid call with one signature.

	(AI generated docstring)
	"""
	#=SIN= Check before `bind_partial`: from Python 3.12.4, it binds a keyword to a positional-only parameter that follows an omitted one.
	if not hasKeywordsBindable(sigspec, kwargs):
		return False
	try:
		sigspec.bind_partial(*args, **makeKeywordsBindable(sigspec, kwargs))
	except TypeError:
		return False
	return True

def num_required_args(func: Callable[..., Any], sigspec: Signature | None = None) -> int | None:
	"""Count the positional arguments that a callable requires.

	(AI generated docstring)

	You can learn the smallest number of positional arguments that a call needs. A parameter that has
	a default, a keyword-only parameter, and `*args` do not count.

	Parameters
	----------
	func : Callable[..., Any]
		Callable to inspect.
	sigspec : Signature | None = None
		Signature to use instead of the signatures of `func`.

	Returns
	-------
	count : int | None
		Number of required positional arguments, or `None` when the signatures of `func` require
		different numbers, when the signatures are unknown, or when `func` is not callable.
	"""
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func, sigspec)
	if boxOfSignatures is None:
		return None
	counts: frozenset[int] = frozenset(map(countArgumentsRequired, boxOfSignatures))
	if len(counts) == 1:
		return next(iter(counts))
	return None

def has_varargs(func: Callable[..., Any], sigspec: Signature | None = None) -> bool | None:
	"""Test whether a callable accepts any number of positional arguments.

	(AI generated docstring)

	You can test for a parameter such as `*args` without calling `func`.

	Parameters
	----------
	func : Callable[..., Any]
		Callable to inspect.
	sigspec : Signature | None = None
		Signature to use instead of the signatures of `func`.

	Returns
	-------
	hasVarargs : bool | None
		`True` when every signature of `func` has a parameter such as `*args`, `None` when only some
		do or when the signatures are unknown, and `False` when none does or `func` is not callable.
	"""
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func, sigspec)
	if boxOfSignatures is None:
		return None
	return agree(map(hasVarargs, boxOfSignatures))

def has_keywords(func: Callable[..., Any], sigspec: Signature | None = None) -> bool | None:
	"""Test whether a callable has parameters other than required positional parameters and `*args`.

	(AI generated docstring)

	You can test for a parameter with a default, a keyword-only parameter, or `**kwargs`. The answer
	does not say whether a call can use a keyword argument. For `def f(x)`, the answer is `False`,
	although `f(x=1)` is a valid call.

	Parameters
	----------
	func : Callable[..., Any]
		Callable to inspect.
	sigspec : Signature | None = None
		Signature to use instead of the signatures of `func`.

	Returns
	-------
	hasKeywords : bool | None
		`True` when every signature of `func` has one of those parameters, `None` when only some do or
		when the signatures are unknown, and `False` when none does or `func` is not callable.
	"""
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func, sigspec)
	if boxOfSignatures is None:
		return None
	return agree(map(hasKeywords, boxOfSignatures))

def is_valid_args(
	func: Callable[..., Any], args: tuple[Any, ...], kwargs: Mapping[str, Any], sigspec: Signature | None = None
) -> bool | None:
	"""Test whether arguments make a complete, valid call.

	(AI generated docstring)

	You can test a call without making it. The test compares the arguments only with the parameters of
	`func`, so a call that passes the test can still raise an exception.

	Parameters
	----------
	func : Callable[..., Any]
		Callable to inspect.
	args : tuple[Any, ...]
		Positional arguments of the call.
	kwargs : Mapping[str, Any]
		Keyword arguments of the call.
	sigspec : Signature | None = None
		Signature to use instead of the signatures of `func`.

	Returns
	-------
	argumentsAreValid : bool | None
		`True` when at least one signature of `func` accepts the arguments, `None` when the signatures
		are unknown, and `False` when no signature accepts them or `func` is not callable.

	See Also
	--------
	`is_partial_args`
		Test arguments that need not be complete.
	"""
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func, sigspec)
	if boxOfSignatures is None:
		return None
	return any(map(bindsArguments, boxOfSignatures, repeat(args), repeat(kwargs)))

def is_partial_args(
	func: Callable[..., Any], args: tuple[Any, ...], kwargs: Mapping[str, Any], sigspec: Signature | None = None
) -> bool | None:
	"""Test whether arguments could be part of a valid call.

	(AI generated docstring)

	You can learn whether more arguments could complete the call. `curry` uses the answer to decide
	whether to wait for more arguments. Arguments that already make a complete call also pass.

	Parameters
	----------
	func : Callable[..., Any]
		Callable to inspect.
	args : tuple[Any, ...]
		Positional arguments that the call has so far.
	kwargs : Mapping[str, Any]
		Keyword arguments that the call has so far.
	sigspec : Signature | None = None
		Signature to use instead of the signatures of `func`.

	Returns
	-------
	argumentsArePartial : bool | None
		`True` when at least one signature of `func` accepts the arguments so far, `None` when the
		signatures are unknown, and `False` when no additional arguments can make the call valid or
		`func` is not callable.

	See Also
	--------
	`is_valid_args`
		Test whether the arguments complete the call.
	"""
	boxOfSignatures: tuple[Signature, ...] | None = getSignatures(func, sigspec)
	if boxOfSignatures is None:
		return None
	return any(map(bindsArgumentsPartial, boxOfSignatures, repeat(args), repeat(kwargs)))

def is_arity(n: int, func: Callable[..., Any], sigspec: Signature | None = None) -> bool | None:
	"""Does a function have only n positional arguments?

	(AI generated docstring)

	This function relies on introspection and does not call the function. A parameter that has a
	default, a keyword-only parameter, `*args`, and `**kwargs` each make the answer `False`, because
	they allow calls with other arguments.

	Parameters
	----------
	n : int
		Number of positional arguments.
	func : Callable[..., Any]
		Callable to inspect.
	sigspec : Signature | None = None
		Signature to use instead of the signatures of `func`.

	Returns
	-------
	isArity : bool | None
		`True` when every signature of `func` takes exactly `n` positional arguments, `None` when only
		some do or when the signatures are unknown, and `False` when none does or `func` is not
		callable.

	Examples
	--------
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
