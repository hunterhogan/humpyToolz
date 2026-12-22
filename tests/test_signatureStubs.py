"""The generator of `humpyToolz._signatureStubs`, and whether the generated modules are current.

(AI generated docstring)

The generator is in `factory`, which only a checkout has, and it uses astToolkit, which requires Python 3.14 or later and only the
`development` dependency group installs. Without either one, pytest skips this module. To test it alone, run
`pytest tests/test_signatureStubs.py`, which fails if pytest skips the module.
"""
from __future__ import annotations

from filecmp import dircmp
from tests import assertEqualTo
from typing import TYPE_CHECKING
import ast
import importlib.resources
import pytest

if TYPE_CHECKING:
	from collections.abc import Callable
	from pathlib import Path

pytest.importorskip('astToolkit', reason='astToolkit requires Python 3.14 or later and the `development` dependency group.')
signatureStubs = pytest.importorskip('factory.signatureStubs', reason='Only a checkout has `factory`.')

def test_writeSignatureStubs(pathPackageStubs: Path) -> None:
	signatureStubs.writeSignatureStubs()
	comparison: dircmp[str] = dircmp(str(importlib.resources.files('humpyToolz._signatureStubs')), str(pathPackageStubs / '_signatureStubs')
		, ignore=['__pycache__'], shallow=False)
	assertEqualTo((comparison.left_only, comparison.right_only, comparison.diff_files, comparison.funny_files), ([], [], [], [])
		, signatureStubs.writeSignatureStubs.__name__)

@pytest.mark.parametrize('source, isIdentifierKept, expected', (
	pytest.param("""
if sys.version_info >= (3, 15):
	def frozendict(map: object, /) -> None: ...
else:
	def bin(number: int, /) -> str: ...
""", str.isidentifier, """
import sys
import typing
if sys.version_info >= (3, 15):
	def frozendict(map, /): ...
else:
	def bin(number, /): ...
""", id='branchesKept'),
	pytest.param("""
if sys.version_info >= (3, 14):
	class Placeholder: ...
	sentinel: Placeholder
else:
	def reduce(function: object, iterable: object) -> object: ...
""", str.isidentifier, """
import sys
import typing
if sys.version_info >= (3, 14):
	pass
else:
	def reduce(function, iterable): ...
""", id='branchEmptied'),
	pytest.param("""
if sys.version_info >= (3, 14):
	from types import GenericAlias
""", str.isidentifier, """
import sys
import typing
""", id='branchesWithoutSignature'),
	pytest.param("""
from collections.abc import Callable
class partitionby[T]:
	def __new__(cls, func: Callable[[T], object], seq: list[T]) -> partitionby[T]: ...
	def __next__(self) -> tuple[T, ...]: ...
def countby[T](key: Callable[[T], object], seq: list[T] = []) -> dict[object, int]: ...
""", ('partitionby',).__contains__, """
import sys
import typing
def partitionby(func, seq): ...
""", id='identifiersKept'),
	pytest.param("""
@overload
def getattr(o: object, name: str, default: None, /) -> object | None: ...
@overload
def getattr(o: object, name: str, default: bool, /) -> object | bool: ...
@overload
def getattr(o: object, name: str, /) -> object: ...
""", str.isidentifier, """
import sys
import typing
@typing.overload
def getattr(o, name, default, /): ...
@typing.overload
def getattr(o, name, /): ...
def getattr(*args, **kwargs): ...
""", id='overloadsIdentical'),
	pytest.param("""
@typing.overload
def iter(object: object, /) -> object: ...
@typing.overload
def iter(object: object, sentinel: object, /) -> object: ...
@typing.overload
def next(i: object, /) -> object: ...
@typing.overload
def next(i: object, default: object = 13, /) -> object: ...
def len(obj: object, /) -> int: ...
@typing.overload
def vars(object: type, /) -> object: ...
""", str.isidentifier, """
import sys
import typing
@typing.overload
def iter(object, /): ...
@typing.overload
def iter(object, sentinel, /): ...
def iter(*args, **kwargs): ...
@typing.overload
def next(i, /): ...
@typing.overload
def next(i, default=..., /): ...
def next(*args, **kwargs): ...
def len(obj, /): ...
@typing.overload
def vars(object, /): ...
def vars(*args, **kwargs): ...
""", id='overloadsImplemented'),
	pytest.param("""
if sys.version_info >= (3, 13):
	@overload
	def batched(iterable: object, n: int, *, strict: bool) -> object: ...
	@overload
	def batched(iterable: object, n: int) -> object: ...
else:
	@overload
	def batched(iterable: object, n: int) -> object: ...
""", str.isidentifier, """
import sys
import typing
if sys.version_info >= (3, 13):
	@typing.overload
	def batched(iterable, n, *, strict): ...
	@typing.overload
	def batched(iterable, n): ...
	def batched(*args, **kwargs): ...
else:
	@typing.overload
	def batched(iterable, n): ...
	def batched(*args, **kwargs): ...
""", id='overloadsImplementedInBranches'),
))
def test_makeSignatureStubs(source: str, isIdentifierKept: Callable[[str], bool], expected: str) -> None:
	astModule: ast.Module = signatureStubs.makeSignatureStubs(ast.parse(source), isIdentifierKept)
	assertEqualTo(ast.unparse(ast.fix_missing_locations(astModule)), ast.unparse(ast.parse(expected)), signatureStubs.makeSignatureStubs.__name__, source, isIdentifierKept)

@pytest.mark.parametrize('source, expected', (
	pytest.param("""
class excepts:
	def __init__(self, exc, func): ...
	def __call__(self, x): ...
""", 'def excepts(exc, func): ...', id='init'),
	pytest.param("""
class zip:
	def __new__(cls, iter1, /): ...
	def __next__(self): ...
""", 'def zip(iter1, /): ...', id='new'),
	pytest.param("""
class dict:
	def __new__(cls, *args, **kwargs): ...
	def __init__(self, map, /): ...
""", 'def dict(map, /): ...', id='newAndInit'),
	pytest.param("""
class range:
	class Meta:
		def __init__(self, x): ...
	def __new__(cls, stop, /): ...
""", 'def range(stop, /): ...', id='classNested'),
	pytest.param("""
class juxt:
	@overload
	def __init__(self, *funcs): ...
	@overload
	def __init__(self, funcs, /): ...
""", """
@overload
def juxt(*funcs): ...
@overload
def juxt(funcs, /): ...
""", id='overloads'),
))
def test_makeConstructorStub(source: str, expected: str) -> None:
	astClassDef: ast.stmt = ast.parse(source).body[0]
	astModule: ast.Module = ast.Module(signatureStubs.makeConstructorStub(astClassDef), [])
	assertEqualTo(ast.unparse(ast.fix_missing_locations(astModule)), ast.unparse(ast.parse(expected)), signatureStubs.makeConstructorStub.__name__, source)

@pytest.mark.parametrize('identifierModule, identifier, expected', (
	pytest.param('humpyToolz.recipes', 'partitionby', True, id='recipes-partitionby'),
	pytest.param('humpyToolz.recipes', 'countby', False, id='recipes-countby'),
	pytest.param('humpyToolz.functoolz', 'curry', True, id='functoolz-curry'),
	pytest.param('humpyToolz.functoolz', 'compose', False, id='functoolz-compose'),
))
def test_getIdentifiersClass(identifierModule: str, identifier: str, expected: bool) -> None:
	assertEqualTo(identifier in signatureStubs.getIdentifiersClass(identifierModule), expected, signatureStubs.getIdentifiersClass.__name__, identifierModule)
