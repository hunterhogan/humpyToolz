"""Expected values and exceptions come from the targets' docstrings unless a comment names another basis."""
from __future__ import annotations

from cProfile import Profile
from functools import partial
from humpyToolz._signatures import has_varargs
from humpyToolz.functoolz import (
	apply, complement, Compose, compose, compose_left, curry, do, excepts, flip, identity, juxt, memoize, pipe, return_none, thread_first,
	thread_last)
from humpyToolz.itertoolz import interleave
from hypothesis import given, strategies
from inspect import Parameter, Signature, signature
from operator import add, attrgetter, itemgetter, mul, neg
from tests import assertEqualTo, messageTestFailure
from tests.dataSamples.callables import addCurried, isEven, keyIgnoresKeywords, pairAccumulated, scaleSum, TupleCountsWhenCalled
from tests.dataSamples.signatures import signatureEmpty, signatureXArgs, signatureXDefault1
from typing import get_type_hints, TYPE_CHECKING
import builtins
import humpyToolz.curried
import itertools
import pickle
import pytest
import sys

if TYPE_CHECKING:
	from collections.abc import Callable, Sequence
	from hunterMakesPy import CallableFunction
	from typing import Any

increment: Callable[[int], int] = (1).__add__
double: Callable[[int], int] = (2).__mul__

@pytest.mark.parametrize('x', (13, 'NE', None, [], object), ids=('13', 'NE', 'None', 'listEmpty', 'object'))
def test_identity(x: object) -> None:
	assert identity(x) is x, messageTestFailure(identity(x), x, identity.__name__, x)

@pytest.mark.parametrize('func_and_args, kwargs, expected', (
	pytest.param((double, 5), {}, 10, id='double-5'),
	pytest.param((dict,), {'N': 0}, {'N': 0}, id='dict-keywords'),
))
def test_apply(func_and_args: tuple[Any, ...], kwargs: dict[str, Any], expected: Any) -> None:
	assertEqualTo(apply(*func_and_args, **kwargs), expected, apply.__name__, *func_and_args, **kwargs)

def test_applyError() -> None:
	with pytest.raises(TypeError, match='func argument is required'):
		apply()

@pytest.mark.parametrize('val, forms, expected', (
	pytest.param(1, (increment, double), 4, id='increment-double'),
	pytest.param(1, ((add, 4), (pow, 2)), 25, id='add4-pow2'),
	pytest.param(4, (TupleCountsWhenCalled((add, 4)),), 1, id='TupleCountsWhenCalled'),
))
def test_thread_first(val: Any, forms: tuple[Any, ...], expected: Any) -> None:
	assertEqualTo(thread_first(val, *forms), expected, thread_first.__name__, val, *forms)

@pytest.mark.parametrize('val, forms, expected', (
	pytest.param(1, (increment, double), 4, id='increment-double'),
	pytest.param(1, ((add, 4), (pow, 2)), 32, id='add4-pow2'),
	pytest.param([1, 2, 3], ((map, increment), (filter, isEven), list), [2, 4], id='mapIncrement-filterIsEven'),
	pytest.param(4, (TupleCountsWhenCalled((add, 4)),), 1, id='TupleCountsWhenCalled'),
))
def test_thread_last(val: Any, forms: tuple[Any, ...], expected: Any) -> None:
	assertEqualTo(thread_last(val, *forms), expected, thread_last.__name__, val, *forms)

@pytest.mark.parametrize('function', (thread_first, thread_last))
@pytest.mark.parametrize('form, match', (
	pytest.param([pow, 2], "'list' object is not callable", id='listPow2'),
	pytest.param(5, "'int' object is not callable", id='integer5'),
	pytest.param(None, "'NoneType' object is not callable", id='None'),
))
def test_threadFormError(function: Callable[..., Any], form: Any, match: str) -> None:
	with pytest.raises(TypeError, match=match):
		function(1, form)

@pytest.mark.parametrize('funcs, args, expected', (
	pytest.param((str, increment), (3,), '4', id='str-increment'),
	# Reference: `compose(f, g, h)(x, y)` is `f(g(h(x, y)))`.
	pytest.param((str, neg, add), (3, 5), '-8', id='str-neg-add'),
))
def test_compose(funcs: tuple[Callable[..., Any], ...], args: tuple[Any, ...], expected: Any) -> None:
	assertEqualTo(compose(*funcs)(*args), expected, compose.__name__, *funcs)

@pytest.mark.parametrize('funcs, args, expected', (
	pytest.param((increment, str), (3,), '4', id='increment-str'),
	pytest.param((add, neg, str), (3, 5), '-8', id='add-neg-str'),
))
def test_compose_left(funcs: tuple[Callable[..., Any], ...], args: tuple[Any, ...], expected: Any) -> None:
	assertEqualTo(compose_left(*funcs)(*args), expected, compose_left.__name__, *funcs)

def test_pipe() -> None:
	assertEqualTo(pipe(3, double, str), '6', pipe.__name__, 3, double, str)

# Reference: the docstring: with no functions, `compose` returns the identity function.
@pytest.mark.parametrize('function', (compose, compose_left))
def test_composeEmpty(function: CallableFunction[..., Any]) -> None:
	assert function() is identity, messageTestFailure(function(), identity, function.__name__)

# Relation: `pipe(data, *funcs)` is `compose_left(*funcs)(data)`, which is `compose(*reversed(funcs))(data)`.
@given(data=strategies.integers(-89, 89), funcs=strategies.lists(strategies.sampled_from((increment, double, neg, abs)), min_size=1, max_size=5))
def test_pipeGenerated(data: int, funcs: list[Callable[[int], int]]) -> None:
	assertEqualTo((pipe(data, *funcs), compose_left(*funcs)(data)), (compose(*reversed(funcs))(data), compose(*reversed(funcs))(data)), pipe.__name__, data, *funcs)

# Reference: upstream toolz's test suite, for the metadata of a composition.
@pytest.mark.parametrize('funcs, attribute, expected', (
	pytest.param((str, abs), '__name__', 'str_of_abs', id='str-abs-name'),
	pytest.param((str, abs), '__doc__', 'lambda *args, **kwargs: str(abs(*args, **kwargs))', id='str-abs-doc'),
	pytest.param((str, abs), '__wrapped__', abs, id='str-abs-wrapped'),
	pytest.param((str, abs), '__module__', 'humpyToolz.functoolz', id='str-abs-module'),
	# Reference: upstream #240 combines the first applied callable's parameter annotations with the last callable's return annotation.
	pytest.param((isEven, scaleSum), '__annotations__', {'x': 'int', 'y': 'int', 'a': 'int', 'return': 'bool'}, id='isEven-scaleSum-annotations'),
	pytest.param((identity, scaleSum), '__annotations__', {'x': 'int', 'y': 'int', 'a': 'int'}, id='identity-scaleSum-annotations'),
	pytest.param((isEven, identity), '__annotations__', {'return': 'bool'}, id='isEven-identity-annotations'),
	pytest.param((identity, identity), '__annotations__', {}, id='identity-identity-annotations'),
	pytest.param((identity, str), '__annotations__', {}, id='identity-str-annotations'),
	pytest.param((str, scaleSum), '__annotations__', {'x': 'int', 'y': 'int', 'a': 'int'}, id='str-scaleSum-annotations'),
	pytest.param((isEven, len), '__annotations__', {'return': 'bool'}, id='isEven-len-annotations'),
	pytest.param((identity, isEven, scaleSum), '__annotations__', {'x': 'int', 'y': 'int', 'a': 'int'}, id='identity-isEven-scaleSum-annotations'),
	pytest.param((isEven, scaleSum, identity), '__annotations__', {'return': 'bool'}, id='isEven-scaleSum-identity-annotations'),
	pytest.param((compose(isEven, identity), compose(identity, scaleSum)), '__annotations__'
		, {'x': 'int', 'y': 'int', 'a': 'int', 'return': 'bool'}, id='compose-compose-annotations'),
	pytest.param((isEven, partial(scaleSum, a=2)), '__annotations__'
		, {'x': 'int', 'y': 'int', 'a': 'int', 'return': 'bool'}, id='isEven-partial-annotations'),
	pytest.param((isEven, partial(scaleSum, 2)), '__annotations__', {'y': 'int', 'a': 'int', 'return': 'bool'}, id='isEven-partial2-annotations'),
	pytest.param((isEven, curry(scaleSum)), '__annotations__'
		, {'x': 'int', 'y': 'int', 'a': 'int', 'return': 'bool'}, id='isEven-curry-annotations'),
))
def test_composeMetadata(funcs: tuple[Callable[..., Any], ...], attribute: str, expected: Any) -> None:
	assertEqualTo(getattr(compose(*funcs), attribute), expected, compose.__name__, *funcs)

@pytest.mark.parametrize('other, expected', (
	pytest.param(compose_left(abs, str), False, id='composeLeft'),
	pytest.param(compose(abs, str), True, id='reversed'),
	pytest.param(compose(str, neg), True, id='firstDiffers'),
	pytest.param(compose(repr, abs), True, id='lastDiffers'),
	pytest.param(abs, True, id='notComposed'),
))
def test_composeInequality(other: Callable[..., Any], expected: bool) -> None:
	assertEqualTo((compose(str, abs) != other, compose(str, abs) == other), (expected, not expected), compose.__name__, str, abs)

def test_ComposeRepr() -> None:
	assertEqualTo(repr(Compose(str, neg)), f'Compose({str!r}, {neg!r})', Compose.__qualname__, str, neg)

@pytest.mark.parametrize('attribute, expected', (
	pytest.param('__name__', 'Compose', id='name'),
	pytest.param('__doc__', 'A composition of functions', id='doc'),
))
def test_ComposeNameless(attribute: str, expected: str) -> None:
	assertEqualTo(getattr(Compose(str, partial(neg)), attribute), expected, Compose.__qualname__, str, partial(neg))

def test_ComposeMethod() -> None:
	class Compass:
		describe: Compose = Compose(str, type)
	assertEqualTo((Compass().describe(), Compass.describe(13)), (str(Compass), str(int)), Compose.__qualname__, str, type)

def test_ComposeTypeHints() -> None:
	assertEqualTo(get_type_hints(Compose), {}, get_type_hints.__name__, Compose)

@pytest.mark.skipif(sys.version_info < (3, 14), reason='`__annotate__` is new in Python 3.14.')
@pytest.mark.parametrize('annotationFormat', (1, 3, 4), ids=('value', 'forwardref', 'string'))
def test_composeAnnotate(annotationFormat: int) -> None:
	composition: Any = compose(isEven, scaleSum)
	assertEqualTo(composition.__annotate__(annotationFormat), {'x': 'int', 'y': 'int', 'a': 'int', 'return': 'bool'}, compose.__name__, isEven, scaleSum)

@pytest.mark.skipif(sys.version_info < (3, 14), reason='`__annotate__` is new in Python 3.14.')
@pytest.mark.parametrize('annotationFormat', (2, 99), ids=('valueWithFakeGlobals', 'formatUnknown'))
def test_composeAnnotateError(annotationFormat: int) -> None:
	composition: Any = compose(isEven, scaleSum)
	with pytest.raises(NotImplementedError, match=f'^{annotationFormat}$'):
		composition.__annotate__(annotationFormat)

@pytest.mark.skipif(sys.version_info < (3, 14), reason='Python evaluates annotations lazily from Python 3.14.')
def test_composeAnnotateUndefined() -> None:
	namespace: dict[str, Any] = {}
	#=SIN= `exec`: this module imports `annotations` from `__future__`, so a function written here has no lazy annotations.
	# ruff: ignore[exec]
	exec(compile('def measure(depth: Fathom) -> int: ...', 'measure', 'exec', dont_inherit=True), namespace)
	composition: Any = compose(isEven, namespace['measure'])
	assertEqualTo(composition.__annotate__(4), {'depth': 'Fathom', 'return': 'bool'}, compose.__name__, isEven, namespace['measure'])
	assertEqualTo(composition.__annotate__(3)['depth'].__forward_arg__, 'Fathom', compose.__name__, isEven, namespace['measure'])
	with pytest.raises(NameError, match=r"^name 'Fathom' is not defined"):
		get_type_hints(composition)

@pytest.mark.skipif((3, 14) <= sys.version_info, reason='`__annotate__` is new in Python 3.14.')
def test_composeAnnotateAbsent() -> None:
	assertEqualTo(hasattr(compose(isEven, scaleSum), '__annotate__'), False, compose.__name__, isEven, scaleSum)

# Relation: compositions of the same functions are equal and hash equally; `compose_left` reverses the order of `compose`.
def test_composeEquality() -> None:
	assertEqualTo((compose(str, abs) == compose_left(abs, str), hash(compose(str, abs)) == hash(compose_left(abs, str)), compose(str, abs) == compose(abs, str))
		, (True, True, False), compose.__name__, str, abs)

@pytest.mark.parametrize('funcs, args, first, funcsThen, expected', (
	pytest.param((str, neg, add), (3, 5), add, (neg, str), '-8', id='str-neg-add'),
	pytest.param((neg,), (13,), neg, (), -13, id='neg'),
	pytest.param((), (13,), identity, (), 13, id='empty'),
))
def test_ComposeConstructor(funcs: tuple[Callable[..., Any], ...], args: tuple[Any, ...], first: Callable[..., Any], funcsThen: tuple[Callable[..., Any], ...], expected: Any) -> None:
	composition: Compose = Compose(*funcs)
	assertEqualTo((composition.first, composition.funcs), (first, funcsThen), Compose.__qualname__, *funcs)
	assertEqualTo(composition(*args), expected, Compose.__qualname__, *funcs)

@pytest.mark.parametrize('protocol', (0, 1, 2, 3, 4, 5))
@pytest.mark.parametrize('funcs, first, funcsThen', (
	pytest.param((str, neg, add), add, (neg, str), id='str-neg-add'),
	pytest.param((neg,), neg, (), id='neg'),
	pytest.param((), identity, (), id='empty'),
))
def test_ComposePickle(funcs: tuple[Callable[..., Any], ...], first: Callable[..., Any], funcsThen: tuple[Callable[..., Any], ...], protocol: int) -> None:
	composition: Any = pickle.loads(pickle.dumps(Compose(*funcs), protocol))
	assert type(composition) is Compose, messageTestFailure(type(composition), Compose, 'pickle.loads(pickle.dumps(...))', Compose(*funcs), protocol)
	assertEqualTo((composition.first, composition.funcs), (first, funcsThen), 'pickle.loads(pickle.dumps(...))', Compose(*funcs), protocol)

@pytest.mark.parametrize('funcs, expected', (
	pytest.param((isEven, scaleSum), Signature((parametersScaleSum := [
		Parameter('x', Parameter.POSITIONAL_OR_KEYWORD, annotation='int'), Parameter('y', Parameter.POSITIONAL_OR_KEYWORD, annotation='int')
		, Parameter('a', Parameter.POSITIONAL_OR_KEYWORD, default=10, annotation='int')]), return_annotation='bool'), id='isEven-scaleSum'),
	pytest.param((isEven, neg, scaleSum), Signature(parametersScaleSum, return_annotation='bool'), id='isEven-neg-scaleSum'),
	pytest.param((neg, scaleSum), Signature(parametersScaleSum), id='neg-scaleSum'),
	pytest.param((scaleSum,), Signature(parametersScaleSum, return_annotation='int'), id='scaleSum'),
))
def test_ComposeSignature(funcs: tuple[Callable[..., Any], ...], expected: Signature) -> None:
	assertEqualTo(signature(Compose(*funcs)), expected, Compose.__qualname__, *funcs)

@pytest.mark.parametrize('x, expected', (pytest.param(2, False, id='2'), pytest.param(3, True, id='3')))
def test_complement(x: int, expected: bool) -> None:
	assert complement(isEven)(x) is expected, messageTestFailure(complement(isEven)(x), expected, complement.__name__, isEven)

@pytest.mark.parametrize('funcs', (
	pytest.param((increment, double), id='positional'),
	pytest.param(([increment, double],), id='list'),
	# Reference: upstream toolz's test suite: any iterable of functions.
	pytest.param(((increment, double),), id='tuple'),
))
def test_juxt(funcs: tuple[Any, ...]) -> None:
	assertEqualTo(juxt(*funcs)(10), (11, 20), juxt.__name__, *funcs)

def test_juxtIterator() -> None:
	function: Callable[[int], tuple[int, ...]] = juxt(iter((increment, double)))
	assertEqualTo((function(10), function(10)), ((11, 20), (11, 20)), juxt.__qualname__, (increment, double))

# Reference: upstream toolz's test suite: keyword arguments reach every function.
def test_juxtKeywords() -> None:
	assertEqualTo(juxt(dict, dict)(N=0), ({'N': 0}, {'N': 0}), juxt.__name__, dict, dict)

def test_do() -> None:
	log: list[object] = []
	x: object = object()
	assertEqualTo((do(log.append, x) is x, log), (True, [x]), do.__name__, log.append, x)

@pytest.mark.parametrize('args, kwargs, expected', (
	pytest.param((int.__floordiv__, 2, 6), {}, 3, id='floordiv-2-6'),
	pytest.param((isinstance, int, 1), {}, True, id='isinstance-int-1'),
	pytest.param((pow, 2, 3, 5), {}, 1, id='powThree'),
	pytest.param((pow, 2, 3), {'mod': 5}, 4, id='powMod5'),
	pytest.param((pow, 2), {'b': 3, 'mod': 5}, 4, id='powBMod5'),
	pytest.param((), {'func': pow, 'a': 2, 'b': 3}, 9, id='powKeywords'),
	pytest.param((scaleSum, 2, 3, 4), {}, 14, id='scaleSumThree'),
	pytest.param((str.format, 3, 2, 1, '{0} {1} {2}'), {}, '1 2 3', id='formatFour'),
	pytest.param((str.format, 'second', 'first', '{0} {1} {ending}'), {'ending': 'done'}, 'first second done', id='formatKeyword'),
	pytest.param((partial(str.format, '{0} {1} {value} {width}'), 2, 1), {'value': 'N', 'width': 4}, '1 2 N 4', id='formatKeywords'),
))
def test_flip(args: tuple[Any, ...], kwargs: dict[str, Any], expected: Any) -> None:
	assertEqualTo(flip(*args, **kwargs), expected, flip.__name__, *args, **kwargs)

# Reference: the docstring states that `flip` is curried.
@pytest.mark.parametrize('args, kwargs, argsCall, kwargsCall, expected', (
	pytest.param((int.__floordiv__, 2), {}, (4,), {}, 2, id='floordiv'),
	pytest.param((), {}, (pow, 2, 3), {}, 9, id='empty'),
	pytest.param((pow,), {}, (2, 3), {}, 9, id='pow'),
	pytest.param((pow,), {}, (2, 3, 5), {}, 1, id='powThree'),
	pytest.param((pow, 2), {'mod': 5}, (3,), {}, 4, id='powMod5'),
	pytest.param((pow,), {'b': 3, 'mod': 5}, (), {'a': 2}, 4, id='powKeywords'),
))
def test_flipCurried(args: tuple[Any, ...], kwargs: dict[str, Any], argsCall: tuple[Any, ...], kwargsCall: dict[str, Any], expected: Any) -> None:
	assertEqualTo(flip(*args, **kwargs)(*argsCall, **kwargsCall), expected, flip.__name__, *args, **kwargs)

# The handler receives the exception, so `type` as the handler returns the class of the exception it caught. `return_none`
# is the documented default handler.
@pytest.mark.parametrize('exc, func, handler, x, expected', (
	pytest.param(ValueError, [1, 2].index, type, 1, 0, id='ValueError-index-1'),
	pytest.param(ValueError, [1, 2].index, type, 3, ValueError, id='ValueError-index-3'),
	pytest.param((IndexError, KeyError), itemgetter(0), return_none, [], None, id='IndexErrorKeyError-listEmpty'),
	pytest.param((IndexError, KeyError), itemgetter(0), return_none, [1], 1, id='IndexErrorKeyError-list1'),
	pytest.param((IndexError, KeyError), itemgetter(0), return_none, {}, None, id='IndexErrorKeyError-dictionaryEmpty'),
	pytest.param((IndexError, KeyError), itemgetter(0), return_none, {0: 1}, 1, id='IndexErrorKeyError-dictionary0'),
))
def test_excepts(exc: type[Exception] | tuple[type[Exception], ...], func: Callable[[Any], Any], handler: Callable[[Exception], Any], x: Any, expected: Any) -> None:
	assertEqualTo(excepts(exc, func, handler)(x), expected, excepts.__qualname__, exc, func, handler)

# Reference: upstream toolz's test suite, for the name of the wrapper.
@pytest.mark.parametrize('exc, expected', (
	pytest.param(ValueError, 'int_excepting_ValueError', id='ValueError'),
	pytest.param((ValueError, KeyError), 'int_excepting_ValueError_or_KeyError', id='ValueErrorKeyError'),
))
def test_exceptsName(exc: type[Exception] | tuple[type[Exception], ...], expected: str) -> None:
	assertEqualTo(excepts(exc, int).__name__, expected, excepts.__qualname__, exc, int)

def test_exceptsError() -> None:
	with pytest.raises(KeyError, match=r"^'N'$"):
		excepts((ValueError, IndexError), itemgetter('N'))({})

@pytest.mark.parametrize('exc, handler, expected', (
	pytest.param(ValueError, return_none, ("'scaleSum'", '\nValueError\n', "'return_none'", scaleSum.__doc__, return_none.__doc__), id='ValueError'),
	pytest.param((ValueError, KeyError), isEven, ("'scaleSum'", '\n(ValueError, KeyError)\n', "'isEven'", scaleSum.__doc__, isEven.__doc__), id='ValueErrorKeyError'),
))
def test_exceptsDocstring(exc: type[Exception] | tuple[type[Exception], ...], handler: Callable[[Any], Any], expected: tuple[str, ...]) -> None:
	docstring: str = excepts(exc, scaleSum, handler).__doc__
	assertEqualTo(tuple(filter(docstring.__contains__, expected)), expected, excepts.__qualname__, exc, scaleSum, handler)

def test_exceptsNameless() -> None:
	function: excepts[..., int | None] = excepts(ValueError, partial(int))
	assertEqualTo((function.__name__, function.__doc__), ('excepting', excepts.__doc__), excepts.__qualname__, ValueError, partial(int))

# Reference: "Use the `cache` keyword to provide a dict-like object as an initial cache": a cached result answers without a
# call. A unary function keys its cache by its argument; other functions key it by the tuple of arguments, or by `key`.
@pytest.mark.parametrize('func, cache, key, args, kwargs, expected', (
	pytest.param(abs, {-3: 13}, None, (-3,), {}, 13, id='abs-unary'),
	pytest.param(add, {(1, 2): 13}, None, (1, 2), {}, 13, id='add-tuple'),
	pytest.param(scaleSum, {(1, 2): 13}, keyIgnoresKeywords, (1, 2), {}, 13, id='scaleSum-keyIgnoresKeywords'),
	pytest.param(add, {}, None, (1, 2), {}, 3, id='add-cacheEmpty'),
	pytest.param(isEven, {}, None, (), {'integer': 3}, False, id='isEven-integer'),
	pytest.param(addCurried.func, {(): 13}, None, (), {'augend': 9, 'addend': 2}, 11, id='addCurried-augend-addend'),
	pytest.param(addCurried.func, {(9,): 13}, None, (9,), {'addend': 2}, 11, id='addCurried-9-addend'),
	pytest.param(addCurried.func, {((9,), frozenset({('addend', 2)})): 13}, None, (9,), {'addend': 2}, 11, id='addCurried-9-addend-argumentsAlike'),
	pytest.param(isEven, {(None, frozenset({('integer', 3)})): 13}, None, (), {'integer': 3}, False, id='isEven-integer-argumentAlike'),
	pytest.param(scaleSum, {((1, 2), frozenset({('a', 1)})): 13}, None, (1, 2), {'a': 1}, 13, id='scaleSum-a1Cached'),
	pytest.param(scaleSum, {((1, 2), None): 13}, None, (1, 2), {}, 13, id='scaleSum-positionalCached'),
	pytest.param(signatureXDefault1, {(None, frozenset({('x', 2)})): 13}, None, (), {'x': 2}, 13, id='signatureXDefault1-xCached'),
	pytest.param(signatureEmpty, {(): 13}, None, (), {}, 13, id='signatureEmpty'),
	pytest.param(signatureXArgs, {(1,): 13}, None, (1,), {}, 13, id='signatureXArgs-1'),
	pytest.param(signatureXArgs, {(1, 2): 13}, None, ((1, 2),), {}, None, id='signatureXArgs-tuple'),
))
def test_memoize(func: Callable[..., Any], cache: dict[Any, Any], key: Callable[..., Any] | None, args: tuple[Any, ...], kwargs: dict[str, Any], expected: Any) -> None:
	assertEqualTo(memoize(func, cache=dict(cache), key=key)(*args, **kwargs), expected, memoize.__name__, func, cache, key)

# Relation: the first call stores its result in `cache` under the key that the call's arguments determine.
def test_memoizeStores() -> None:
	cache: dict[Any, Any] = {}
	memoize(add, cache=cache)(1, 2)
	assertEqualTo(cache, {(1, 2): 3}, memoize.__name__, add, cache)

@pytest.mark.parametrize('func, args, kwargs, kwargsAgain', (
	pytest.param(pairAccumulated, (1, 2), {}, {}, id='pairAccumulated-1-2'),
	pytest.param(pairAccumulated, (1,), {'item': 2}, {'item': 2}, id='pairAccumulated-1-item'),
	pytest.param(pairAccumulated, (), {'accumulated': 1, 'item': 2}, {'item': 2, 'accumulated': 1}, id='pairAccumulated-keywordsReordered'),
	pytest.param(reversed, ((2, 3),), {}, {}, id='reversed-unary'),
	pytest.param(dict, (), {'N': 0, 'E': 1}, {'E': 1, 'N': 0}, id='dict-keywordsReordered'),
))
def test_memoizeCached(func: Callable[..., Any], args: tuple[Any, ...], kwargs: dict[str, Any], kwargsAgain: dict[str, Any]) -> None:
	"""Each `func` returns a new object from every call, so an identical result comes from the cache.

	(AI generated docstring)
	"""
	functionMemoized: Callable[..., Any] = memoize(func)
	expected: Any = functionMemoized(*args, **kwargs)
	result: Any = functionMemoized(*args, **kwargsAgain)
	assert result is expected, messageTestFailure(result, expected, memoize.__name__, func)

def test_memoizeKey() -> None:
	log: list[tuple[tuple[Any, ...], dict[str, Any]]] = []
	def key(args: tuple[Any, ...], kwargs: dict[str, Any]) -> str:
		log.append((args, kwargs))
		return 'NE'
	functionMemoized: Callable[..., Any] = memoize(scaleSum, key=key)
	assertEqualTo((functionMemoized(1, 2, a=3), functionMemoized(5, y=7)), (9, 9), memoize.__name__, scaleSum, key=key)
	assertEqualTo(log, [((1, 2), {'a': 3}), ((5,), {'y': 7})], memoize.__name__, scaleSum, key=key)

def test_memoizeCurried() -> None:
	assertEqualTo(memoize(cache={3: 13})(isEven)(3), 13, memoize.__name__, isEven, cache={3: 13})

def test_memoizeMethod() -> None:
	class Compass:
		@memoize
		def pair(self, item: int) -> tuple[Compass, int]:
			return (self, item)
	compass: Any = Compass()
	compassOther: Any = Compass()
	assertEqualTo((compass.pair(13), compassOther.pair(13)), ((compass, 13), (compassOther, 13)), memoize.__name__, 'Compass.pair')
	assert compass.pair(13) is Compass.pair(compass, 13), messageTestFailure(compass.pair(13), Compass.pair(compass, 13), memoize.__name__, 'Compass.pair')

@pytest.mark.parametrize('func, args, kwargs', (
	pytest.param(pairAccumulated, ([13], 2), {}, id='pairAccumulated-list'),
	pytest.param(pairAccumulated, (13,), {'item': [2]}, id='pairAccumulated-itemList'),
	pytest.param(identity, ([13],), {}, id='identity-list'),
	pytest.param(dict, (), {'N': [0]}, id='dict-list'),
))
def test_memoizeUnhashableError(func: Callable[..., Any], args: tuple[Any, ...], kwargs: dict[str, Any]) -> None:
	with pytest.raises(TypeError, match="unhashable type: 'list'"):
		memoize(func)(*args, **kwargs)

# Reference: Python raises `TypeError` for these calls of the function without `memoize`.
@pytest.mark.parametrize('args, kwargs, match', (
	pytest.param((), {}, 'missing 1 required positional argument', id='empty'),
	pytest.param((3, 4), {}, 'takes 1 positional argument but 2 were given', id='3-4'),
	pytest.param((3,), {'integer': 4}, 'multiple values for argument', id='3-integer'),
))
def test_memoizeError(args: tuple[Any, ...], kwargs: dict[str, Any], match: str) -> None:
	func: Callable[..., Any] = memoize(isEven, cache={3: 13, (3, 4): 13, (): 13})
	with pytest.raises(TypeError, match=match):
		func(*args, **kwargs)

# Reference: upstream toolz's test suite, for the metadata of the wrapper.
@pytest.mark.parametrize('attribute, expected', (
	pytest.param('__name__', 'scaleSum', id='name'),
	pytest.param('__doc__', scaleSum.__doc__, id='doc'),
	pytest.param('__wrapped__', scaleSum, id='wrapped'),
))
def test_memoizeMetadata(attribute: str, expected: Any) -> None:
	assertEqualTo(getattr(memoize(scaleSum), attribute), expected, memoize.__name__, scaleSum)

@pytest.mark.parametrize('args, kwargs, argsCall, kwargsCall, expected', (
	pytest.param((mul,), {}, (2, 10), {}, 20, id='mul-2-10'),
	pytest.param((scaleSum,), {'a': 1}, (2, 3), {}, 5, id='scaleSum-a1'),
	pytest.param((scaleSum, 2), {}, (3,), {'a': 1}, 5, id='scaleSum-2-a1'),
	pytest.param((scaleSum, 2, 3), {}, (), {}, 50, id='scaleSum-2-3'),
	pytest.param((scaleSum, 2, 3), {'a': 5}, (), {'a': 1}, 5, id='scaleSum-a5Then1'),
	pytest.param((partial(scaleSum, 2, a=5), 3), {'a': 1}, (), {}, 5, id='partialA5-a1'),
	pytest.param((dict,), {'func': 13}, (), {'N': 0}, {'func': 13, 'N': 0}, id='dict-func'),
))
def test_curry(args: tuple[Any, ...], kwargs: dict[str, Any], argsCall: tuple[Any, ...], kwargsCall: dict[str, Any], expected: Any) -> None:
	assertEqualTo(curry(*args, **kwargs)(*argsCall, **kwargsCall), expected, curry.__name__, *args, **kwargs)

# Relation: while a required parameter lacks an argument, supplying the arguments in several calls returns what supplying
# them in one call returns. `scaleSum` requires `x` and `y`.
@pytest.mark.parametrize('argsFirst, argsSecond', (
	pytest.param((2,), (3, 7), id='1Then2'),
	pytest.param((2,), (3,), id='1Then1'),
	pytest.param((), (2, 3), id='0Then2'),
))
def test_curryPartial(argsFirst: tuple[int, ...], argsSecond: tuple[int, ...]) -> None:
	assertEqualTo(curry(scaleSum)(*argsFirst)(*argsSecond), scaleSum(*argsFirst, *argsSecond), curry.__name__, scaleSum)

def test_curryVariadic() -> None:
	def scaleSumVariadic(*args: int) -> int:
		return scaleSum(*args)
	curried: Any = curry(scaleSumVariadic)
	assertEqualTo((curried()(2)(3), curried(2, 3), curried(2)(3, 1)), (50, 50, 5), curry.__qualname__, scaleSumVariadic)

def test_currySubclass() -> None:
	class CurryCompass(curry): ...  # pyrefly: ignore[implicit-any-type-argument]  # ty: ignore[missing-type-argument]
	curried: Any = CurryCompass(scaleSum)
	assertEqualTo((type(curried(2)), type(curried()(2)), type(curried.bind(2))), (CurryCompass, CurryCompass, CurryCompass), CurryCompass.__name__, scaleSum)

def test_curryMethod() -> None:
	class Compass:
		@curry
		def pair(self, x: int, y: int) -> tuple[Compass, int, int]:
			return (self, x, y)
	compass: Any = Compass()
	assertEqualTo((compass.pair(2, 3), compass.pair(2)(3), Compass.pair(compass)(2)(3)), ((compass, 2, 3),) * 3, curry.__qualname__, 'Compass.pair')
	assertEqualTo((type(compass.pair), type(Compass.pair)), (curry, curry), curry.__qualname__, 'Compass.pair')

# Reference: upstream toolz's test suite: currying a curried function or a `functools.partial` flattens to one layer;
# `keywords` is a `dict`, as it is for `functools.partial`.
@pytest.mark.parametrize('func, expected', (
	pytest.param(curry(scaleSum, 2), (scaleSum, (2, 3), dict[str, int]()), id='curry'),
	pytest.param(partial(scaleSum, 2, a=1), (scaleSum, (2, 3), dict[str, int](a=1)), id='partial'),
))
def test_curryFlattens(func: Callable[..., Any], expected: tuple[Any, ...]) -> None:
	curried: curry[..., Any] = curry(func, 3)
	assertEqualTo((curried.func, curried.args, curried.keywords), expected, curry.__name__, func, 3)

# Reference: upstream toolz's test suite: a curried function carries the metadata of the function it curries.
@pytest.mark.parametrize('attribute, expected', (
	pytest.param('__name__', 'scaleSum', id='name'),
	pytest.param('__qualname__', 'scaleSum', id='qualname'),
	pytest.param('__module__', 'tests.dataSamples.callables', id='module'),
	pytest.param('__doc__', scaleSum.__doc__, id='doc'),
))
def test_curryMetadata(attribute: str, expected: Any) -> None:
	curried: curry[..., int] = curry(scaleSum)
	assertEqualTo(getattr(curried, attribute), expected, curry.__name__, scaleSum)
	setattr(curried, attribute, None)
	assertEqualTo(getattr(curried, attribute), None, curry.__name__, scaleSum)

@pytest.mark.parametrize('attribute', ('args', 'func', 'keywords'))
def test_curryAttributeError(attribute: str) -> None:
	with pytest.raises(AttributeError, match=attribute):
		setattr(curry(scaleSum, 1), attribute, None)

@pytest.mark.parametrize('curried, other, expected', (
	pytest.param(curry(add, 1), curry(add, 1), True, id='add1-add1'),
	pytest.param(curry(add, 1), curry(add)(1), True, id='add1-addThen1'),
	pytest.param(curry(scaleSum, 1, a=2), curry(scaleSum, 1, a=2), True, id='scaleSum1A2-scaleSum1A2'),
	pytest.param(curry(add, 1), curry(add, 2), False, id='add1-add2'),
	pytest.param(curry(add, 1), curry(mul, 1), False, id='add1-mul1'),
	pytest.param(curry(scaleSum, 1, a=2), curry(scaleSum, 1, a=3), False, id='scaleSum1A2-scaleSum1A3'),
	pytest.param(curry(scaleSum, a=2), curry(scaleSum), False, id='scaleSumA2-scaleSum'),
	pytest.param(curry(add), add, False, id='add-notCurried'),
))
def test_curryEquality(curried: object, other: object, expected: bool) -> None:
	assertEqualTo((curried == other, curried != other), (expected, not expected), curry.__qualname__, curried, other)
	assertEqualTo(len({curried, other}), 2 - expected, curry.__qualname__, curried, other)

@pytest.mark.parametrize('curried', (curry(identity, []), curry(identity, x=[])), ids=('args', 'keywords'))
def test_curryHashError(curried: curry[..., Any]) -> None:
	with pytest.raises(TypeError, match="unhashable type: 'list'"):
		hash(curried)

# Reference: upstream toolz's test suite: `bind` adds arguments to a new curried function, and `call` calls without currying.
def test_curryBindCall() -> None:
	assertEqualTo((curry(add).bind(1)(2), curry(add).call(1, 2), curry(add, 1).call(2)), (3, 3, 3), curry.__name__, add)
	assertEqualTo((curry(scaleSum, 1).bind(a=2)(3), curry(scaleSum, 1, a=2).call(3), curry(scaleSum, 1, 3, a=2).call()), (8, 8, 8), curry.__name__, scaleSum)

def test_curryCallIncompleteError() -> None:
	with pytest.raises(TypeError, match="missing 1 required positional argument: 'y'"):
		curry(scaleSum).call(1)

# Reference: upstream toolz's test suite: a genuine `TypeError` from complete arguments propagates instead of currying.
@pytest.mark.parametrize('args, expected, match', (
	pytest.param((), TypeError, 'takes at least 1 positional argument', id='funcAbsent'),
	pytest.param((1,), TypeError, 'Input must be callable', id='funcNotCallable'),
))
def test_curryError(args: tuple[Any, ...], expected: type[Exception], match: str) -> None:
	with pytest.raises(expected, match=match):
		curry(*args)

@pytest.mark.parametrize('func, args, kwargs', (
	pytest.param(humpyToolz.curried.accumulate, (add,), {}, id='accumulate-add'),
	pytest.param(humpyToolz.curried.accumulate, (), {'initial': 13}, id='accumulate-initial'),
	pytest.param(humpyToolz.curried.excepts, (ValueError,), {}, id='excepts-ValueError'),
	pytest.param(humpyToolz.curried.excepts, (ValueError,), {'handler': return_none}, id='excepts-ValueError-handler'),
	pytest.param(humpyToolz.curried.random_sample, (0.1,), {}, id='random_sample-fraction1Tenth'),
	pytest.param(humpyToolz.curried.random_sample, (0.1,), {'random_state': 2016}, id='random_sample-fraction1Tenth-seed2016'),
	pytest.param(humpyToolz.curried.partitionby, (isEven,), {}, id='partitionby-isEven'),
	pytest.param(humpyToolz.curried.map, (neg,), {}, id='map-neg'),
	pytest.param(humpyToolz.curried.partial, (), {}, id='partial'),
	pytest.param(humpyToolz.curried.partial, (), {'a': 13}, id='partial-a'),
	pytest.param(curry(complement), (), {}, id='complement'),
	pytest.param(curry(interleave), (), {}, id='interleave'),
	pytest.param(curry(curry), (), {}, id='curry'),
	pytest.param(curry(getattr), ('N',), {}, id='getattr-N'),
	pytest.param(curry(iter), (), {}, id='iter'),
	pytest.param(curry(next), (), {}, id='next'),
	pytest.param(curry(anext), (), {}, id='anext'),
	pytest.param(curry(bytes), (), {'encoding': 'utf8'}, id='bytes-encoding'),
	pytest.param(curry(bytearray), (), {'encoding': 'utf8'}, id='bytearray-encoding'),
	pytest.param(curry(type), ('N', ()), {}, id='type-N-basesEmpty'),
	pytest.param(curry(slice), (), {}, id='slice'),
	pytest.param(curry(builtins.__build_class__), (isEven,), {}, id='buildClass-isEven'),
	pytest.param(curry(filter), (isEven,), {}, id='filter-isEven'),
	pytest.param(curry(classmethod), (), {}, id='classmethod'),
	pytest.param(curry(staticmethod), (), {}, id='staticmethod'),
	pytest.param(curry(itertools.islice), ('NESW',), {}, id='islice-compass'),
	pytest.param(curry(itertools.repeat), (), {'times': 3}, id='repeat-times3'),
))
def test_curryIncomplete(func: curry[..., Any], args: tuple[Any, ...], kwargs: dict[str, Any]) -> None:
	curried: Any = func(*args, **kwargs)
	assert isinstance(curried, curry), messageTestFailure(type(curried), curry, curry.__name__, func, *args, **kwargs)
	assertEqualTo((curried.func, curried.args, curried.keywords), (func.func, args, kwargs), curry.__name__, func, *args, **kwargs)

@pytest.mark.parametrize('func, args, kwargs, match', (
	pytest.param(humpyToolz.curried.accumulate, (add, [2], 3, 5), {}, 'at most 3 positional arguments', id='accumulateFour'),
	pytest.param(humpyToolz.curried.accumulate, (add,), {'x': 13}, "unexpected keyword argument 'x'", id='accumulate-x'),
	pytest.param(humpyToolz.curried.accumulate, (add, None), {}, "'NoneType' object is not iterable", id='accumulate-seqNone'),
	pytest.param(humpyToolz.curried.excepts, (ValueError, int, return_none, 13), {}, 'at most 3 positional arguments', id='exceptsFour'),
	pytest.param(humpyToolz.curried.random_sample, (0.1, [2], 2016, 13), {}, 'at most 3 positional arguments', id='random_sampleFour'),
	pytest.param(humpyToolz.curried.partitionby, (isEven, [2], 13), {}, 'exactly 2 positional arguments', id='partitionbyThree'),
	pytest.param(humpyToolz.curried.map, (neg,), {'x': 13}, 'keyword argument', id='map-x'),
	pytest.param(curry(complement), (isEven, 13), {}, 'exactly 1 positional argument', id='complementTwo'),
	pytest.param(curry(interleave), ([], []), {}, 'exactly 1 positional argument', id='interleaveTwo'),
	pytest.param(curry(juxt), (), {'x': 13}, "unexpected keyword argument 'x'", id='juxt-x'),
	pytest.param(curry(Compose), (neg,), {'x': 13}, "unexpected keyword argument 'x'", id='Compose-x'),
	pytest.param(curry(getattr), ('N', 'E', 'S', 'W'), {}, 'at most 3 arguments', id='getattrFour'),
	pytest.param(curry(iter), (neg, 2, 3), {}, 'at most 2 arguments', id='iterThree'),
	pytest.param(curry(next), (13,), {}, "'int' object is not an iterator", id='next-13'),
	pytest.param(curry(dict), ({}, {}), {}, 'at most 1 argument', id='dictTwo'),  # pyrefly: ignore[no-matching-overload]
	pytest.param(curry(super), (int, 2, 3), {}, 'at most 2 arguments', id='superThree'),
	pytest.param(curry(slice), (2, 3, 5, 7), {}, 'at most 3 arguments', id='sliceFour'),
	pytest.param(curry(zip), ([],), {'x': 13}, 'keyword argument', id='zip-x'),
	pytest.param(curry(itertools.islice), ([], 2, 3, 5, 7), {}, 'at most 4 arguments', id='isliceFive'),
	pytest.param(curry(itertools.repeat), (2, 3, 5), {}, 'at most 2 arguments', id='repeatThree'),
	pytest.param(curry(Compose(str, curry(scaleSum, 1, x=1))), (), {}, 'multiple values for argument', id='composeCurryContradictory'),
))
def test_curryArgumentsError(func: curry[..., Any], args: tuple[Any, ...], kwargs: dict[str, Any], match: str) -> None:
	with pytest.raises(TypeError, match=match):
		func(*args, **kwargs)

def test_curryUnknownArgsOnce() -> None:
	curried: curry[..., Any] = curry(map)
	profile: Profile = Profile()
	profile.runcall(curried)
	profile.runcall(curried, neg)
	assertEqualTo(dict(map(attrgetter('code', 'callcount'), profile.getstats()))[has_varargs.__code__], 1, has_varargs.__name__, map)

def test_curryCallError() -> None:
	with pytest.raises(TypeError, match='unsupported operand'):
		curry(add)(1, 'N')

# Relation: unpickling a pickled function object returns an object that answers as the original does. `pickle` stores a
# function by its qualified name, so every function here is importable.
@pytest.mark.parametrize('protocol', (0, 1, 2, 3, 4, 5))
@pytest.mark.parametrize('function, args, expected', (
	pytest.param(curry(add, 1), (2,), 3, id='curryAdd1'),
	pytest.param(compose(str, abs), (-3,), '3', id='composeStrAbs'),
	pytest.param(juxt(abs, str), (-3,), (3, '-3'), id='juxtAbsStr'),
	pytest.param(complement(isEven), (3,), True, id='complementIsEven'),
	pytest.param(flip(pow), (2, 3), 9, id='flipPow'),
	pytest.param(flip(pow), (2, 3, 5), 1, id='flipPowThree'),
	pytest.param(flip(pow, mod=5), (2, 3), 4, id='flipPowMod5'),
	pytest.param(curry(scaleSum, a=1), (2, 3), 5, id='curryScaleSumA1'),
))
def test_pickleRoundTrip(function: Callable[..., Any], args: Sequence[Any], protocol: int, expected: Any) -> None:
	assertEqualTo(pickle.loads(pickle.dumps(function, protocol))(*args), expected, 'pickle.loads(pickle.dumps(...))', function, protocol)

# Reference: upstream toolz's test suite: a module-level function that `curry` decorates unpickles as the same object.
@pytest.mark.parametrize('protocol', (0, 1, 2, 3, 4, 5))
def test_pickleCurriedDecorated(protocol: int) -> None:
	assert pickle.loads(pickle.dumps(addCurried, protocol)) is addCurried, messageTestFailure(pickle.loads(pickle.dumps(addCurried, protocol)), addCurried, 'pickle.loads(pickle.dumps(...))', addCurried, protocol)

# Reference: upstream toolz's test suite: `None` where a callable belongs raises `TypeError`, never `SystemError`.
@pytest.mark.parametrize('callNone, expected, match', (
	pytest.param(partial(apply, None), TypeError, "'NoneType' object is not callable", id='apply'),
	pytest.param(complement(None), TypeError, "'NoneType' object is not callable", id='complement'),
	pytest.param(compose(None, None), TypeError, "'NoneType' object is not callable", id='compose'),
	pytest.param(partial(curry, None), TypeError, 'Input must be callable', id='curry'),
	pytest.param(partial(do, None, 1), TypeError, "'NoneType' object is not callable", id='do'),
	pytest.param(partial(juxt, None), TypeError, "'NoneType' object is not iterable", id='juxt'),
	pytest.param(partial(pipe, 1, None), TypeError, "'NoneType' object is not callable", id='pipe'),
))
def test_functoolzNone(callNone: Callable[[], Any], expected: type[Exception], match: str) -> None:
	with pytest.raises(expected, match=match):
		callNone()
