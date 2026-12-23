# Lexemes and semiotics of humpyToolz

An identifier in humpyToolz is made of lexemes: words, abbreviations, and Chinese characters that each
have one meaning. The package has two vocabularies:

- **Inherited lexemes** come from [toolz](https://github.com/pytoolz/toolz) and
  [cytoolz](https://github.com/pytoolz/cytoolz), and through them from Lisp and Clojure. You can import
  each function that toolz also has by its toolz name.
- **Contemporary lexemes** are the vocabulary of Hunter Hogan's packages. Functions, type parameters,
  and private code that are new in humpyToolz use them. Some functions that toolz also has now have
  contemporary names, and their toolz names are [aliases](#aliases).

This document defines the contemporary lexemes, explains the inherited lexemes, and maps the inherited
lexemes to the contemporary lexemes. The map helps you read the code. It is not a list of planned new
names.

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
| `associate`        | Give a key a value in a new mapping.                                                      | `associateKeyValue`                    |
| `dissociate`       | Leave out keys, and their values, from a new mapping.                                     | `dissociatePile`                       |
| `filter`           | Keep the parts for which a function returns `True`.                                       | `filterKey`                            |
| `map`              | Replace each part with the result of a function.                                          | `mapValue`                             |
| `Key`, `Value`     | One of the two parts of an item in a mapping.                                             | `filterKey`, `mapValue`                |
| `Item`             | A key and its value, together as a `tuple`.                                               | `filterItem`, `mapItem`                |
| `Pile`             | Any number of things that you give together, such as the keys to leave out.               | `dissociatePile`                       |

### How the lexemes combine

- Contemporary identifiers use camelCase. Inherited identifiers use lowercase words, with or without
  underscores.
- The words go from general to specific, so names for related things begin alike. `bindsArguments` and
  `bindsArgumentsPartial` are an example. So are `filterItem`, `filterKey`, and `filterValue`.
- A contemporary identifier uses full words, such as `dictionary`. An inherited identifier often uses
  one letter or an abbreviation, such as `d`.

## Inherited lexemes

### Function names

Some of these names are [aliases](#aliases).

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

| Lexeme            | Meaning                                                                     | Example                            |
| ----------------- | --------------------------------------------------------------------------- | ---------------------------------- |
| `seq`, `seqs`     | An iterable, and an iterable of iterables. A `Sequence` is not necessary.   | `take(n, seq)`                     |
| `d`, `dicts`      | A mapping, and several mappings. A `dict` is not necessary.                 | `associateKeyValue(d, key, value)` |
| `coll`            | A collection: any object that supports `coll[key]`.                         | `get_in(keys, coll)`               |
| `ind`             | An index or a key, or a `list` of them.                                     | `get(ind, seq)`                    |
| `el`              | An element.                                                                 | `cons(el, seq)`                    |
| `func`            | A function to call.                                                         | `do(func, x)`                      |
| `binop`           | A function of two arguments: the result so far, and the next item.          | `reduceby(key, binop, seq)`        |
| `init`, `initial` | The first value of a reduction.                                             | `accumulate(binop, seq, initial)`  |
| `factory`         | A function without arguments that creates the empty mapping for the result. | `merge(*dicts, factory=dict)`      |
| `exc`             | An exception class, or a `tuple` of them.                                   | `excepts(exc, func)`               |

## From inherited lexemes to contemporary lexemes

Each pair is in the code: the second column has the lexeme that newer code uses for the same idea.

| Inherited                | Contemporary                                        | Where you can compare them                     |
| ------------------------ | --------------------------------------------------- | ---------------------------------------------- |
| `is…`                    | `…吗`                                               | `isdistinct` and `consecutive吗`               |
| `assoc`                  | `associate`                                         | `assoc_in` and `associateKeyValue`             |
| `dissoc`                 | `dissociate`                                        | `dissoc` and `dissociatePile`                  |
| `item`, `key`, `val`     | `Item`, `Key`, `Value`, after the action            | `valmap` and `mapValue`                        |
| `d`                      | `dictionary`                                        | `mapValue(func, d)` and `DOTkeys(dictionary)`  |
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

The other inherited lexemes have no contemporary lexeme in this package.

## Aliases

An alias is a second name for the same function. These functions have contemporary names, and you can
also import each one by its toolz name from `humpyToolz`, `humpyToolz.curried`, and `humpyToolz.dicttoolz`.
The parameters have the same names as in toolz. Error messages and `__name__` show the contemporary name.

| Inherited name | Contemporary name   |
| -------------- | ------------------- |
| `assoc`        | `associateKeyValue` |
| `dissoc`       | `dissociatePile`    |
| `itemfilter`   | `filterItem`        |
| `itemmap`      | `mapItem`           |
| `keyfilter`    | `filterKey`         |
| `keymap`       | `mapKey`            |
| `valfilter`    | `filterValue`       |
| `valmap`       | `mapValue`          |

Some inherited functions are aliases of functions in other packages, so the original name can help you
find the documentation.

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

## Inventory of humpyToolz identifiers and other labels

1. `humpyToolz.__init__`
2. `humpyToolz._beDRY`
   1. `between吗`
      1. `floor`
      2. `ceiling`
      3. `comparand`
      4. `withinBounds`
   2. `consecutive吗`
      1. `flatContainer`
      2. `consecutive`
      3. `difference`
      4. `direction`
      5. `ImaRangeOfInt`
   3. `thisHasThat吗`
      1. `this`
      2. `that`
      3. `thatIsPresent`
   4. `thisNotHaveThat吗`
      1. `this`
      2. `that`
      3. `thatIsAbsent`
   5. `exclude`
      1. `flatContainer`
      2. `indices`
      3. `itemsIncluded`
      4. `lengthIterable`
      5. `normalizeIndex`
         1. `index`
      6. `indicesInclude`
   6. `DOTitems`
      1. `dictionary`
      2. `aRiverOfItems`
   7. `DOTkeys`
      1. `dictionary`
      2. `aRiverOfKeys`
   8. `DOTvalues`
      1. `dictionary`
      2. `aRiverOfValues`
   9. `reverseLookup`
      1. `dictionary`
      2. `keyValue`
      3. `keyOrNone`
      4. `key`
      5. `value`
3. `humpyToolz.curried.__init__`
4. `humpyToolz.curried._curryHomemade`
   1. `merge`
      1. `d`
      2. `dicts`
      3. `factory`
   2. `merge_with`
      1. `func`
      2. `d`
      3. `dicts`
      4. `factory`
5. `humpyToolz.curried.operator`
   1. `boxOf_operatorNotCurried`
   2. `lookupOperator`
6. `humpyToolz.dicttoolz`
   1. `associateKeyValue`
      1. `d`
      2. `key`
      3. `value`
      4. `factory`
      5. `mappingUpdated`
   2. `assoc_in`
      1. `d`
      2. `keys`
      3. `value`
      4. `factory`
      5. `mappingUpdated`
      6. `_`
   3. `dissociatePile`
      1. `d`
      2. `keys`
      3. `factory`
      4. `kwargs`
      5. `mappingReduced`
   4. `get_in`
      1. `keys`
      2. `coll`
      3. `default`
      4. `no_default`
      5. `value`
   5. `filterItem`
      1. `predicate`
      2. `d`
      3. `factory`
      4. `mappingFiltered`
   6. `mapItem`
      1. `func`
      2. `d`
      3. `factory`
      4. `mappingTransformed`
   7. `filterKey`
      1. `predicate`
      2. `d`
      3. `factory`
      4. `mappingFiltered`
   8. `mapKey`
      1. `func`
      2. `d`
      3. `factory`
      4. `mappingTransformed`
   9. `merge`
      1. `dicts`
      2. `factory`
      3. `mappingMerged`
   10. `merge_with`
       1. `func`
       2. `dicts`
       3. `factory`
       4. `mappingMerged`
   11. `update_in`
       1. `d`
       2. `keys`
       3. `func`
       4. `default`
       5. `factory`
       6. `mappingUpdated`
   12. `filterValue`
       1. `predicate`
       2. `d`
       3. `factory`
       4. `mappingFiltered`
   13. `mapValue`
       1. `func`
       2. `d`
       3. `factory`
       4. `mappingTransformed`
7. `humpyToolz.functoolz`
   1. `CurryState`
   2. `identity`
      1. `x`
   3. `apply`
      1. `func`
      2. `args`
      3. `func_and_args`
      4. `kwargs`
   4. `thread_first`
      1. `val`
      2. `fn_0`
      3. `fn_1`
      4. `forms`
      5. `result`
   5. `thread_last`
      1. `val`
      2. `fn_0`
      3. `fn_1`
      4. `forms`
      5. `result`
   6. `curry`
      1. `__init__`
         1. `func`
         2. `first`
         3. `second`
         4. `args`
         5. `kwargs`
      2. `func`
      3. `args`
      4. `keywords`
      5. `__cinit__`
         1. `func`
         2. `args`
         3. `kwargs`
      6. `__module__`
         1. `val`
      7. `__qualname__`
         1. `val`
      8. `__richcmp__`
         1. `other`
         2. `op`
         3. `is_equal`
      9. `__eq__`
         1. `other`
      10. `__ne__`
          1. `other`
      11. `__call__`
          1. `args`
          2. `kwargs`
          3. `first`
          4. `second`
          5. `third`
      12. `bind`
          1. `first`
          2. `second`
          3. `args`
          4. `kwargs`
      13. `call`
          1. `args`
          2. `kwargs`
      14. `__get__`
          1. `instance`
          2. `owner`
      15. `__signature__`
          1. `sig`
          2. `args`
          3. `keywords`
          4. `params`
          5. `skip`
          6. `param`
          7. `kwonly`
          8. `newparams`
          9. `kind`
          10. `default`
      16. `__reduce__`
          1. `func`
          2. `modname`
          3. `qualname`
          4. `is_decorated`
          5. `attrs`
          6. `obj`
          7. `attr`
          8. `state`
   7. `memoize`
      1. `func`
      2. `cache`
      3. `key`
      4. `funcMemoized`
   8. `Compose`
      1. `first`
      2. `funcs`
      3. `__module__`
         1. `humpyToolz.functoolz`
      4. `__cinit__`
         1. `funcs`
      5. `__init__`
         1. `funcs`
      6. `__call__`
         1. `args`
         2. `kwargs`
      7. `__setstate__`
         1. `state`
      8. `__eq__`
         1. `other`
      9. `__ne__`
         1. `other`
      10. `__get__`
          1. `obj`
          2. `objtype`
      11. `__signature__`
          1. `base`
          2. `last`
      12. `__name__`
          1. `f`
      13. `__doc__`
          1. `composed_doc`
             1. `fs`
   9. `compose`
      1. `fn_0`
      2. `fn_1`
      3. `fn_2`
      4. `fn_3`
      5. `fn_4`
      6. `fn_5`
      7. `funcs`
   10. `compose_left`
       1. `fn_0`
       2. `fn_1`
       3. `fn_2`
       4. `fn_3`
       5. `fn_4`
       6. `fn_5`
       7. `funcs`
   11. `pipe`
       1. `data`
       2. `fn_0`
       3. `fn_1`
       4. `fn_2`
       5. `fn_3`
       6. `fn_4`
       7. `fn_5`
       8. `funcs`
   12. `complement`
       1. `__init__`
          1. `func`
       2. `__cinit__`
          1. `func`
       3. `__call__`
          1. `args`
          2. `kwargs`
   13. `juxt`
       1. `funcs`
       2. `__cinit__`
          1. `funcs`
       3. `__init__`
          1. `funcs`
       4. `__call__`
          1. `args`
          2. `kwargs`
          3. `func`
   14. `do`
       1. `func`
       2. `x`
   15. `flip`
       1. `func`
       2. `a`
       3. `b`
       4. `args`
       5. `kwargs`
   16. `return_none`
       1. `exc`
   17. `excepts`
       1. `__new__`
          1. `exc`
          2. `func`
          3. `handler`
       2. `exc`
       3. `func`
       4. `handler`
       5. `__cinit__`
          1. `exc`
          2. `func`
          3. `handler`
       6. `__call__`
          1. `args`
          2. `kwargs`
          3. `e`
       7. `__name__`
          1. `exc`
          2. `exc_name`
       8. `__doc__`
          1. `exc`
          2. `exc_name`
8. `humpyToolz.itertoolz`
   1. `identity`
      1. `x`
   2. `accumulate`
      1. `binop`
      2. `seq`
      3. `initial`
      4. `__cinit__`
         1. `binop`
         2. `seq`
         3. `initial`
   3. `groupby`
      1. `key`
      2. `seq`
      3. `val`
   4. `interleave`
      1. `seqs`
      2. `__cinit__`
         1. `seqs`
   5. `isiterable`
      1. `x`
   6. `take`
      1. `n`
      2. `seq`
      3. `itemsFirst`
   7. `tail`
      1. `n`
      2. `seq`
      3. `itemsLast`
   8. `drop`
      1. `n`
      2. `seq`
      3. `itemsRemaining`
   9. `take_nth`
      1. `n`
      2. `seq`
      3. `itemsNth`
   10. `first`
       1. `seq`
   11. `second`
       1. `seq`
   12. `nth`
       1. `n`
       2. `seq`
       3. `item`
   13. `last`
       1. `seq`
   14. `rest`
       1. `seq`
   15. `get`
       1. `ind`
       2. `seq`
       3. `default`
   16. `concat`
   17. `mapcat`
       1. `func`
       2. `seqs`
   18. `cons`
       1. `el`
       2. `seq`
   19. `frequencies`
       1. `seq`
       2. `item`
   20. `reduceby`
       1. `key`
       2. `binop`
       3. `seq`
       4. `init`
       5. `val`
   21. `sliding_window`
       1. `n`
       2. `seq`
       3. `windows`
   22. `no_pad`
       1. `__no__pad__`
   23. `partition`
       1. `n`
       2. `seq`
       3. `pad`
       4. `partitions`
       5. `args`
   24. `partition_all`
       1. `n`
       2. `seq`
       3. `partitions`
   25. `pluck`
       1. `ind`
       2. `seqs`
       3. `default`
   26. `getter`
       1. `index`
       2. `getItems`
   27. `join`
       1. `leftkey`
       2. `leftseq`
       3. `rightkey`
       4. `rightseq`
       5. `left_default`
       6. `right_default`
       7. `pairs`
   28. `diff`
       1. `seqs`
       2. `default`
       3. `key`
       4. `differences`
       5. `N`
   29. `topk`
       1. `k`
       2. `seq`
       3. `key`
       4. `itemsLargest`
   30. `peek`
       1. `seq`
       2. `iterator`
       3. `item`
   31. `peekn`
       1. `n`
       2. `seq`
       3. `peeked`
       4. `iterator`
   32. `random_sample`
       1. `prob`
       2. `seq`
       3. `random_state`
       4. `__cinit__`
          1. `prob`
          2. `seq`
          3. `random_state`
9. `humpyToolz.recipes`
   1. `countby`
      1. `key`
      2. `seq`
      3. `countBy`
   2. `partitionby`
      1. `func`
      2. `seq`
      3. `partitionBy`
      4. `__cinit__`
         1. `func`
         2. `seq`
10. `humpyToolz.theTypes`
    1. `CanGetSetitem`
    2. `Randomable`
    3. `SupportsRichComparison`
11. `humpyToolz.utils`
    1. `no_default`
       1. `__no__default__`
    2. `raises`
       1. `err`
       2. `lamda`
       3. `didRaise`
    3. `include_dirs`

### Inventory of private identifiers

1. `humpyToolz._beDRY`
2. `humpyToolz._signatures`
   1. `getPairsIdentityStub`
      1. `identifierModule`
      2. `moduleStubs`
      3. `pairsIdentityStub`
      4. `boxOfMembers`
   2. `getLookupStubByIdentity`
      1. `lookupStubByIdentity`
      2. `lookupSignatureStubs`
   3. `getSignaturePython`
      1. `func`
      2. `sigspec`
   4. `getSignaturesStandard`
      1. `func`
      2. `signatureStub`
      3. `boxOfSignatures`
      4. `sigspec`
   5. `getSignatures`
      1. `func`
      2. `sigspec`
      3. `boxOfSignatures`
      4. `signatureStub`
   6. `signature_or_spec`
      1. `func`
      2. `sigspec`
      3. `boxOfSignatures`
   7. `agree`
      1. `boxOfAnswers`
      2. `answer`
      3. `answers`
   8. `getKinds`
      1. `sigspec`
   9. `isPositionalRequired`
      1. `parameter`
   10. `isKeywordAccepted`
       1. `parameter`
   11. `isPositionalOnly`
       1. `parameter`
   12. `countArgumentsRequired`
       1. `sigspec`
   13. `hasVarargs`
       1. `sigspec`
   14. `hasKeywords`
       1. `sigspec`
   15. `isArity`
       1. `n`
       2. `sigspec`
   16. `makeKeywordsBindable`
       1. `sigspec`
       2. `kwargs`
       3. `keywordsBindable`
   17. `hasKeywordsBindable`
       1. `sigspec`
       2. `kwargs`
       3. `keywordsAreBindable`
   18. `bindsArguments`
       1. `sigspec`
       2. `args`
       3. `kwargs`
   19. `bindsArgumentsPartial`
       1. `sigspec`
       2. `args`
       3. `kwargs`
   20. `num_required_args`
       1. `func`
       2. `sigspec`
       3. `count`
       4. `boxOfSignatures`
       5. `counts`
   21. `has_varargs`
       1. `func`
       2. `sigspec`
       3. `hasVarargs`
       4. `boxOfSignatures`
   22. `has_keywords`
       1. `func`
       2. `sigspec`
       3. `hasKeywords`
       4. `boxOfSignatures`
   23. `is_valid_args`
       1. `func`
       2. `args`
       3. `kwargs`
       4. `sigspec`
       5. `argumentsAreValid`
       6. `boxOfSignatures`
   24. `is_partial_args`
       1. `func`
       2. `args`
       3. `kwargs`
       4. `sigspec`
       5. `argumentsArePartial`
       6. `boxOfSignatures`
   25. `is_arity`
       1. `n`
       2. `func`
       3. `sigspec`
       4. `isArity`
       5. `boxOfSignatures`
3. `humpyToolz._signatureStubs.__init__`
   1. `lookupSignatureStubs`
      1. `humpyToolz.dicttoolz`
      2. `humpyToolz.functoolz`
      3. `humpyToolz.itertoolz`
      4. `humpyToolz.recipes`
      5. `humpyToolz.utils`
4. `humpyToolz._signatureStubs.builtins`
5. `humpyToolz._signatureStubs.dicttoolz`
6. `humpyToolz._signatureStubs.functools`
7. `humpyToolz._signatureStubs.functoolz`
8. `humpyToolz._signatureStubs.itertools`
9. `humpyToolz._signatureStubs.itertoolz`
10. `humpyToolz._signatureStubs.recipes`
11. `humpyToolz._signatureStubs.utils`
12. `humpyToolz.curried._curryFactory`
13. `humpyToolz.curried._curryHomemade`
14. `humpyToolz.dicttoolz`
    1. `_iter_mapping`
       1. `__cinit__`
          1. `it`
15. `humpyToolz.functoolz`
    1. `_Identity`
       1. `__call__`
          1. `x`
    2. `curry`
       1. `_sigspec`
       2. `_has_unknown_args`
       3. `_should_curry`
          1. `args`
          2. `kwargs`
          3. `exc`
       4. `_should_curry_internal`
          1. `args`
          2. `kwargs`
          3. `exc`
          4. `shouldCurry`
          5. `func`
          6. `sigspec`
    3. `_restore_curry`
       1. `cls`
       2. `func`
       3. `args`
       4. `kwargs`
       5. `is_decorated`
       6. `curried`
       7. `modname`
       8. `qualname`
       9. `obj`
       10. `attr`
    4. `_memoize`
       1. `__cinit__`
          1. `func`
          2. `cache`
          3. `key`
       2. `__call__`
          1. `args`
          2. `kwargs`
          3. `result`
       3. `__get__`
          1. `instance`
          2. `owner`
    5. `_InstanceAnnotations`
       1. `__slots__`
          1. `fget`
       2. `__init__`
          1. `fget`
       3. `__get__`
          1. `obj`
          2. `type`
    6. `_InstanceAnnotate`
       1. `__get__`
          1. `obj`
          2. `type`
    7. `Compose`
       1. `_combined_annotations`
          1. `annotation_format`
          2. `annotations`
          3. `kwargs`
          4. `lazy`
          5. `annotations_of`
             1. `func`
             2. `sig`
             3. `rv`
             4. `name`
             5. `param`
          6. `last`
          7. `last_annotations`
       2. `_get_annotate`
          1. `annotate`
             1. `format`
    8. `_flip`
16. `humpyToolz.itertoolz`
    1. `_pluck_index`
       1. `__cinit__`
          1. `ind`
          2. `seqs`
       2. `__next__`
          1. `val`
    2. `_pluck_index_default`
       1. `__cinit__`
          1. `ind`
          2. `seqs`
          3. `default`
    3. `_pluck_list`
       1. `__cinit__`
          1. `ind`
          2. `seqs`
    4. `_pluck_list_default`
       1. `__cinit__`
          1. `ind`
          2. `seqs`
          3. `default`
    5. `_getter_list`
       1. `__cinit__`
          1. `ind`
       2. `__call__`
          1. `seq`
    6. `_getter_null`
       1. `__call__`
          1. `seq`
    7. `_Getter`
       1. `__call__`
          1. `seq`
    8. `_GetterList`
       1. `__call__`
          1. `seq`
    9. `_join`
       1. `__cinit__`
          1. `leftkey`
          2. `leftseq`
          3. `rightkey`
          4. `rightseq`
          5. `left_default`
          6. `right_default`
    10. `_right_outer_join`
        1. `__next__`
           1. `key`
           2. `match`
    11. `_right_outer_join_key`
    12. `_right_outer_join_index`
    13. `_right_outer_join_indices`
    14. `_outer_join`
        1. `__next__`
           1. `key`
           2. `match`
    15. `_outer_join_key`
    16. `_outer_join_index`
    17. `_outer_join_indices`
    18. `_left_outer_join`
        1. `__next__`
           1. `key`
           2. `match`
    19. `_left_outer_join_key`
    20. `_left_outer_join_index`
    21. `_left_outer_join_indices`
    22. `_inner_join`
        1. `__next__`
           1. `key`
           2. `match`
    23. `_inner_join_key`
    24. `_inner_join_index`
    25. `_inner_join_indices`
    26. `_diff_key`
        1. `__cinit__`
           1. `seqs`
           2. `key`
           3. `default`
    27. `_diff_identity`
        1. `__cinit__`
           1. `seqs`
           2. `default`

### Inventory of TypeVar and ParamSpec

- `Collection`: a collection that a function returns unchanged, because the path of keys is empty.
- `Default`: the default value for a missing item, when only one side of a join has a default.
- `DefaultLeft`: the default value for a missing left item, when both sides of a join have one.
- `DefaultRight`: the default value for a missing right item, when both sides of a join have one.
- `ExceptionType`: an exception that a function catches and gives to a handler.
- `First`: the first argument that a curried function receives.
- `Instance`: the object that a curried function receives as its first argument when it is a method.
- `K`: the keys of a mapping, when the result has the same type of keys.
- `K0`: the keys of the input mapping, before a function changes or filters them.
- `K1`
  - The keys of the result, after a function changes or filters the keys of the input mapping.
  - The keys at the first level of a nested mapping.
- `K2`: the keys at the second level of a nested mapping.
- `K3`: the keys at the third level of a nested mapping.
- `Key`
  - The keys of a mapping.
  - An index or a key that selects an item from a container.
  - A key that a function computes from an item, to put the item in a group.
  - The key of a cached result.
- `Key0`: the first key in a path of keys.
- `Key1`: the second key in a path of keys.
- `Key2`: the third key in a path of keys.
- `Key3`: the fourth key in a path of keys.
- `KeyPath`: the only key in a path, when its type can differ from the keys of the mapping.
- `MappingResult`: the mapping that a factory creates, and that the function returns.
- `P` (`ParamSpec`)
  - The parameters of a callable.
  - The parameters of the function that runs first in a composition.
- `Parameters` (`ParamSpec`): the parameters of a function whose exceptions are caught.
- `R`: the result of a function.
- `Remaining` (`ParamSpec`): the parameters that a curried function still needs.
- `Result`
  - The result of a function that another callable wraps.
  - The result of a function that is called only for its effect, so the result is ignored.
- `Second`: the second argument that a curried function receives.
- `T`
  - The items of an iterable.
  - A value that a function returns unchanged.
  - A value that is the argument of the next function.
  - The result of a callable.
- `T0`
  - The first value in a pipeline.
  - The result of the first function that runs in a composition.
- `T1`
  - The result of the first function in a pipeline.
  - The result of the second function that runs in a composition.
- `T2`
  - The result of the second function in a pipeline.
  - The result of the third function that runs in a composition.
- `T3`
  - The result of the third function in a pipeline.
  - The result of the fourth function that runs in a composition.
- `T4`
  - The result of the fourth function in a pipeline.
  - The result of the fifth function that runs in a composition.
- `T5`
  - The result of the fifth function in a pipeline.
  - The result of the sixth function that runs in a composition.
- `T6`: the result of the sixth function in a pipeline.
- `Third`: the third argument that a curried function receives.
- `U`: the result of a function, the same as `R`.
- `V`: the values of a mapping.
- `V0`: the values of the input mapping, before a function changes or filters them.
- `V1`
  - The values of the result, after a function changes or filters the values of the input mapping.
  - The values at the first level of a mapping.
- `V2`: the values at the second level of a nested mapping.
- `V3`: the values at the third level of a nested mapping.
- `Value`
  - The values of a mapping, or the items that a key selects from a container.
  - A new value that a function puts in a mapping.
  - The result so far in a reduction.
  - The items of a second iterable, or of the iterables that a function returns.
  - A value that a function adds to the items of an iterable, such as padding or a default.
  - The result of an exception handler.
- `Value_default`: the default value when a path of keys does not exist.
- `ValueDefault`: the default value when an index or a key does not exist.
- `ValueResult`: the value that a function makes from all the values that have the same key.
- `个`
  - The items of a container.
  - The keys of a mapping, when the type of the values does not matter.
  - The values of a mapping, when the type of the keys does not matter.
- `小于`: values that `<=` can compare with each other.
- `文义`: the values of a mapping.
- `文件`: the keys of a mapping.

### Inventory of Cython-only identifiers

1. `humpyToolz.cpython`
   1. `PtrIter_Next`
      1. `o`
   2. `PtrObject_Call`
      1. `callable_object`
      2. `args`
      3. `kw`
   3. `PtrObject_GetItem`
      1. `o`
      2. `key`
   4. `PyDict_Next_Compat`
      1. `p`
      2. `ppos`
      3. `pkey`
      4. `pvalue`
2. `humpyToolz.dicttoolz`
   1. `_iter_mapping`
      1. `it`
      2. `cur`
   2. `PyMapping_Next`
      1. `p`
      2. `ppos`
      3. `pkey`
      4. `pval`
      5. `obj`
   3. `f_map_next`
      1. `p`
      2. `ppos`
      3. `pkey`
      4. `pval`
   4. `get_map_iter`
      1. `d`
      2. `ptr`
      3. `val`
      4. `rv`
   5. `get_factory`
      1. `name`
      2. `kwargs`
      3. `factory`
   6. `associateKeyValue`
      1. `rv`
   7. `assoc_in`
      1. `rv`
      2. `inner`
      3. `keyFinal`
   8. `makeMappingsAlongPath`
      1. `d`
      2. `keys`
      3. `factory`
      4. `prevkey`
      5. `key`
      6. `rv`
      7. `inner`
      8. `dtemp`
   9. `c_dissociatePile`
      1. `d`
      2. `keys`
      3. `factory`
      4. `rv`
      5. `key`
      6. `remaining`
      7. `k`
   10. `_get_in_exceptions`
   11. `get_in`
       1. `item`
   12. `filterItem`
       1. `rv`
       2. `k`
       3. `v`
       4. `f`
       5. `obj`
       6. `pkey`
       7. `pval`
       8. `pos`
   13. `mapItem`
       1. `rv`
       2. `k`
       3. `v`
       4. `f`
       5. `obj`
       6. `pkey`
       7. `pval`
       8. `pos`
   14. `filterKey`
       1. `rv`
       2. `f`
       3. `obj`
       4. `pkey`
       5. `pval`
       6. `pos`
   15. `mapKey`
       1. `rv`
       2. `f`
       3. `obj`
       4. `pkey`
       5. `pval`
       6. `pos`
   16. `c_merge`
       1. `dicts`
       2. `factory`
       3. `rv`
       4. `d`
   17. `c_merge_with`
       1. `func`
       2. `dicts`
       3. `factory`
       4. `result`
       5. `rv`
       6. `d`
       7. `seq`
       8. `f`
       9. `obj`
       10. `pkey`
       11. `pval`
       12. `pos`
   18. `update_in`
       1. `mappingUpdated`
       2. `mappingInner`
       3. `mappingSource`
       4. `keyFinal`
   19. `filterValue`
       1. `rv`
       2. `f`
       3. `obj`
       4. `pkey`
       5. `pval`
       6. `pos`
   20. `mapValue`
       1. `rv`
       2. `f`
       3. `obj`
       4. `pkey`
       5. `pval`
       6. `pos`
3. `humpyToolz.functoolz`
   1. `PY314`
   2. `_is_arity`
   3. `_has_varargs`
   4. `_has_keywords`
   5. `_is_valid_args`
   6. `_is_partial_args`
   7. `_no_default`
   8. `_signature_or_spec`
   9. `c_thread_first`
      1. `val`
      2. `forms`
      3. `form`
      4. `func`
      5. `args`
   10. `c_thread_last`
       1. `val`
       2. `forms`
       3. `form`
       4. `func`
       5. `args`
   11. `partialobject`
       1. `_`
       2. `fn`
       3. `args`
       4. `kw`
       5. `dict`
       6. `weakreflist`
   12. `_empty_partial`
   13. `_empty_kwargs`
   14. `curry`
       1. `_module`
       2. `_qualname`
       3. `__call__`
          1. `val`
       4. `call`
          1. `val`
   15. `_memoize`
       1. `func`
       2. `cache`
       3. `key`
       4. `is_unary`
       5. `may_have_kwargs`
       6. `__call__`
          1. `key`
   16. `Compose`
       1. `__call__`
          1. `func`
          2. `ret`
   17. `c_compose`
       1. `funcs`
   18. `c_compose_left`
       1. `funcs`
   19. `c_pipe`
       1. `data`
       2. `funcs`
       3. `func`
   20. `complement`
       1. `func`
   21. `c_flip`
       1. `func`
       2. `args`
       3. `kwargs`
4. `humpyToolz.itertoolz`
   1. `isSentinel`
      1. `value`
      2. `sentinel`
   2. `limitToMaxsize`
      1. `n`
      2. `message`
   3. `accumulate`
      1. `binop`
      2. `iter_seq`
      3. `result`
      4. `initial`
   4. `_groupby_core`
      1. `d`
      2. `key`
      3. `item`
      4. `obj`
      5. `val`
   5. `groupby`
      1. `d`
      2. `item`
      3. `keyval`
      4. `i`
      5. `N`
   6. `interleave`
      1. `iters`
      2. `newiters`
      3. `__next__`
         1. `val`
         2. `item`
   7. `nth`
      1. `i`
   8. `_get_exceptions`
   9. `_get_list_exc`
   10. `get`
       1. `i`
       2. `val`
       3. `result`
   11. `frequencies`
       1. `d`
       2. `obj`
       3. `val`
   12. `_reduceby_core`
       1. `d`
       2. `key`
       3. `item`
       4. `binop`
       5. `init`
       6. `skip_init`
       7. `call_init`
       8. `obj`
   13. `reduceby`
       1. `d`
       2. `item`
       3. `keyval`
       4. `i`
       5. `N`
       6. `skip_init`
       7. `call_init`
   14. `_pluck_index`
       1. `ind`
       2. `iterseqs`
   15. `_pluck_index_default`
       1. `ind`
       2. `iterseqs`
       3. `default`
       4. `__next__`
          1. `val`
   16. `_pluck_list`
       1. `ind`
       2. `iterseqs`
       3. `n`
       4. `__next__`
          1. `i`
          2. `result`
          3. `val`
          4. `seq`
   17. `_pluck_list_default`
       1. `ind`
       2. `iterseqs`
       3. `default`
       4. `n`
       5. `__next__`
          1. `i`
          2. `val`
          3. `seq`
          4. `result`
   18. `_getter_list`
       1. `ind`
   19. `join`
       1. `leftDefaultAbsent`
       2. `rightDefaultAbsent`
   20. `_join`
       1. `d`
       2. `matches`
       3. `seen_keys`
       4. `leftseq`
       5. `rightseq`
       6. `_rightkey`
       7. `right`
       8. `left_default`
       9. `right_default`
       10. `keys`
       11. `N`
       12. `i`
       13. `is_rightseq_exhausted`
       14. `rightkey`
   21. `_right_outer_join`
       1. `__next__`
          1. `obj`
   22. `_right_outer_join_key`
       1. `rightkey`
   23. `_right_outer_join_index`
       1. `rightkey`
   24. `_right_outer_join_indices`
       1. `rightkey`
          1. `keyval`
          2. `i`
          3. `val`
   25. `_outer_join`
       1. `__next__`
          1. `obj`
   26. `_outer_join_key`
       1. `rightkey`
   27. `_outer_join_index`
       1. `rightkey`
   28. `_outer_join_indices`
       1. `rightkey`
          1. `keyval`
          2. `i`
          3. `val`
   29. `_left_outer_join`
       1. `__next__`
          1. `obj`
   30. `_left_outer_join_key`
       1. `rightkey`
   31. `_left_outer_join_index`
       1. `rightkey`
   32. `_left_outer_join_indices`
       1. `rightkey`
          1. `keyval`
          2. `i`
          3. `val`
   33. `_inner_join`
       1. `__next__`
          1. `obj`
   34. `_inner_join_key`
       1. `rightkey`
   35. `_inner_join_index`
       1. `rightkey`
   36. `_inner_join_indices`
       1. `rightkey`
          1. `keyval`
          2. `i`
          3. `val`
   37. `_diff_key`
       1. `N`
       2. `iters`
       3. `key`
       4. `__next__`
          1. `val`
          2. `items`
          3. `keys`
          4. `i`
   38. `_diff_identity`
       1. `N`
       2. `iters`
       3. `__next__`
          1. `val`
          2. `val2`
          3. `items`
          4. `i`
   39. `c_diff`
       1. `seqs`
       2. `default`
       3. `key`
   40. `topk`
       1. `i`
       2. `item`
       3. `val`
       4. `top`
       5. `it`
       6. `_heapreplace`
       7. `pq`
   41. `random_sample`
       1. `iter_seq`
       2. `prob`
       3. `random_func`
       4. `__next__`
          1. `item`
5. `humpyToolz.recipes`
   1. `partitionby`
      1. `iter_groupby`
      2. `__next__`
         1. `key`
         2. `val`

### Inventory of import aliases

- `_sigs`: `humpyToolz._signatures`
- `assoc`: `humpyToolz.dicttoolz.associateKeyValue`
- `c_dissoc`: `humpyToolz.dicttoolz.c_dissociatePile`
- `comp`: `humpyToolz.functoolz.compose`
- `concatv`: `itertools.chain`
- `count`: `more_itertools.ilen`
- `dissoc`: `humpyToolz.dicttoolz.dissociatePile`
- `interpose`: `more_itertools.intersperse`
- `isdistinct`: `more_itertools.all_unique`
- `itemfilter`: `humpyToolz.dicttoolz.filterItem`
- `itemmap`: `humpyToolz.dicttoolz.mapItem`
- `keyfilter`: `humpyToolz.dicttoolz.filterKey`
- `keymap`: `humpyToolz.dicttoolz.mapKey`
- `merge_sorted`: `heapq.merge`
- `remove`: `itertools.filterfalse`
- `SupportsBool`: `optype.CanBool`
- `SupportsDunderGT`: `optype.CanGt`
- `SupportsDunderLT`: `optype.CanLt`
- `SupportsGetItem`: `optype.CanGetitem`
- `syntacticCurry`: `humpyToolz.functoolz.curry`
- `unique`: `more_itertools.unique_everseen`
- `valfilter`: `humpyToolz.dicttoolz.filterValue`
- `valmap`: `humpyToolz.dicttoolz.mapValue`
