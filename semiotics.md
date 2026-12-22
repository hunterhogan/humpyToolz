# Lexemes and semiotics of humpyToolz

An identifier in humpyToolz is made of lexemes: words, abbreviations, and Chinese characters that each
have one meaning. The package has two vocabularies:

- **Inherited lexemes** come from [toolz](https://github.com/pytoolz/toolz) and
  [cytoolz](https://github.com/pytoolz/cytoolz), and through them from Lisp and Clojure. The functions
  that toolz also has keep these names.
- **Contemporary lexemes** are the vocabulary of Hunter Hogan's packages. Functions, type parameters,
  and private code that are new in humpyToolz use them.

This document defines the contemporary lexemes, explains the inherited lexemes, and maps the inherited
lexemes to the contemporary lexemes. The map helps you read the code. It is not a list of aliases or
of planned new names.

## Contemporary lexemes

### Chinese lexemes

Python accepts Chinese characters in identifiers. Each lexeme below is one sign for an idea that
English names in several ways.

| Lexeme | Pinyin  | Meaning in this package                                                     | Example                      |
| ------ | ------- | --------------------------------------------------------------------------- | ---------------------------- |
| `吗`   | ma      | A question. A function whose name ends with `吗` answers `True` or `False`. | `between吗`                  |
| `个`   | gè      | Any type. A type parameter without a restriction.                           | `exclude[个]`                |
| `文件` | wénjiàn | The type of the keys of a mapping.                                          | `DOTitems[文件, 文义]`       |
| `文义` | wényì   | The type of the values of a mapping.                                        | `DOTitems[文件, 文义]`       |
| `小于` | xiǎoyú  | "Less than". The type of values that `<=` can compare with each other.      | `between吗[小于: CanLeSame]` |
| `上`   | shàng   | "To the power of". The tests use it in names of numbers.                    | `2上70`                      |

Only `吗` is in the names that you import. To type the character, copy it, let your editor complete the
name, or import the function under another name.

```python
from humpyToolz import between吗 as isBetween

assert isBetween(2, 5, 3)
```

In a checkout, VS Code also offers each Chinese lexeme as a snippet, from
[identifiers.code-snippets](https://github.com/hunterhogan/humpyToolz/blob/main/.vscode/identifiers.code-snippets).
That file is shared by several packages, so it also has lexemes that humpyToolz does not use.

### English lexemes

| Lexeme             | Meaning in this package                                                                   | Example                                |
| ------------------ | ----------------------------------------------------------------------------------------- | -------------------------------------- |
| `DOT`              | The attribute after a dot. `DOTkeys(dictionary)` is an iterator of `dictionary.keys()`.   | `DOTitems`                             |
| `boxOf`            | A collection of the things that the next words name. The type annotation says which kind. | `boxOfSignatures`                      |
| `lookup`           | A mapping, named for what you find in it.                                                 | `lookupStubByIdentity`                 |
| `get`              | Obtain something that exists.                                                             | `getSignatures`                        |
| `make`             | Create something new.                                                                     | `makeFunctionDef`                      |
| `this`, `that`     | A container, and a value that it might contain.                                           | `thisHasThat吗(this, that)`            |
| `floor`, `ceiling` | The inclusive bounds of a range of values.                                                | `between吗(floor, ceiling, comparand)` |
| `comparand`        | The value to compare with the bounds.                                                     | `between吗(floor, ceiling, comparand)` |
| `flatContainer`    | A `Sequence` that a function treats as one level, even if its items are containers.       | `exclude(flatContainer, indices)`      |

### How the lexemes combine

- Contemporary identifiers use camelCase. Inherited identifiers use lowercase words, with or without
  underscores.
- The words go from general to specific, so names for related things begin alike. `bindsArguments` and
  `bindsArgumentsPartial` are an example.
- A contemporary identifier uses full words, such as `dictionary`. An inherited identifier often uses
  one letter or an abbreviation, such as `d`.

## Inherited lexemes

### Function names

| Lexeme               | Meaning                                                                                | Functions                                       |
| -------------------- | -------------------------------------------------------------------------------------- | ----------------------------------------------- |
| `assoc`, `dissoc`    | Associate a key with a value, and dissociate a key. From Clojure.                      | `assoc`, `assoc_in`, `dissoc`                   |
| `concat`             | Concatenate. A final `v` means that each iterable is a separate argument ("variadic"). | `concat`, `concatv`, `mapcat`                   |
| `cons`               | Construct a sequence from one item and a sequence. From Lisp.                          | `cons`                                          |
| `juxt`               | Juxtapose: put the results of several functions next to each other. From Clojure.      | `juxt`                                          |
| `_in`                | At a nested path of keys.                                                              | `assoc_in`, `get_in`, `update_in`               |
| `item`, `key`, `val` | The part of a mapping that the function receives: the pair, the key, or the value.     | `itemmap`, `keyfilter`, `valmap`                |
| `by`                 | Grouped by the result of a function, or by an index or a key.                          | `countby`, `groupby`, `partitionby`, `reduceby` |
| `n`, `nth`, `k`      | A count, or a zero-based position.                                                     | `peekn`, `nth`, `take_nth`, `topk`              |
| `is`                 | A question that the function answers with `True` or `False`.                           | `isdistinct`, `isiterable`                      |

### Parameter names

| Lexeme            | Meaning                                                                     | Example                           |
| ----------------- | --------------------------------------------------------------------------- | --------------------------------- |
| `seq`, `seqs`     | An iterable, and an iterable of iterables. A `Sequence` is not necessary.   | `take(n, seq)`                    |
| `d`, `dicts`      | A mapping, and several mappings. A `dict` is not necessary.                 | `assoc(d, key, value)`            |
| `coll`            | A collection: any object that supports `coll[key]`.                         | `get_in(keys, coll)`              |
| `ind`             | An index or a key, or a `list` of them.                                     | `get(ind, seq)`                   |
| `el`              | An element.                                                                 | `cons(el, seq)`                   |
| `func`            | A function to call.                                                         | `do(func, x)`                     |
| `binop`           | A function of two arguments: the result so far, and the next item.          | `reduceby(key, binop, seq)`       |
| `init`, `initial` | The first value of a reduction.                                             | `accumulate(binop, seq, initial)` |
| `factory`         | A function without arguments that creates the empty mapping for the result. | `merge(*dicts, factory=dict)`     |
| `exc`             | An exception class, or a `tuple` of them.                                   | `excepts(exc, func)`              |

## From inherited lexemes to contemporary lexemes

Each pair is in the code: the second column has the lexeme that newer code uses for the same idea.

| Inherited                | Contemporary                                        | Where you can compare them                     |
| ------------------------ | --------------------------------------------------- | ---------------------------------------------- |
| `is…`                    | `…吗`                                               | `isdistinct` and `consecutive吗`               |
| `d`                      | `dictionary`                                        | `assoc(d, …)` and `DOTkeys(dictionary)`        |
| `seq`                    | `flatContainer`, if the function needs a `Sequence` | `take(n, seq)` and `exclude(flatContainer, …)` |
| `ind`                    | `indices`, for several positions                    | `get(ind, …)` and `exclude(…, indices)`        |
| `T`                      | `个`                                                | `itertoolz.pyi` and `_beDRY.py`                |
| `K`, `Key`               | `文件`                                              | `dicttoolz.pyi` and `_beDRY.py`                |
| `V`, `Value`             | `文义`                                              | `dicttoolz.pyi` and `_beDRY.py`                |
| `SupportsRichComparison` | `小于`, for values that support `<=`                | `topk` and `between吗`                         |
| `is_arity`               | `isArity`                                           | `_signatures.py`                               |
| `has_keywords`           | `hasKeywords`                                       | `_signatures.py`                               |
| `has_varargs`            | `hasVarargs`                                        | `_signatures.py`                               |
| `num_required_args`      | `countArgumentsRequired`                            | `_signatures.py`                               |
| `is_valid_args`          | `bindsArguments`                                    | `_signatures.py`                               |
| `is_partial_args`        | `bindsArgumentsPartial`                             | `_signatures.py`                               |

In `_signatures.py`, the two names are two functions. The inherited name asks its question about a
callable, which can have several signatures. The contemporary name asks the same question about one
signature.

The other inherited lexemes have no contemporary lexeme in this package. Some inherited functions are
aliases, so the original name can help you find the documentation.

| Inherited name | Original name                    |
| -------------- | -------------------------------- |
| `concat`       | `itertools.chain.from_iterable`  |
| `concatv`      | `itertools.chain`                |
| `count`        | `more_itertools.ilen`            |
| `interpose`    | `more_itertools.intersperse`     |
| `isdistinct`   | `more_itertools.all_unique`      |
| `iterate`      | `more_itertools.iterate`         |
| `merge_sorted` | `heapq.merge`                    |
| `remove`       | `itertools.filterfalse`          |
| `unique`       | `more_itertools.unique_everseen` |
