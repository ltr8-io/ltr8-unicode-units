# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port that has it, under the name its row gives. The second column is the
format of [`../conformance/cases/README.md`](../conformance/cases/README.md) that asks it, named for
the question and never for a class or a method, so that a port's names can change and the suite's
cannot. A name a port adds or changes is added or changed here in the same change.

The names are those of the five implementations, each released as 1.0.0, each in its port's
repository: the Java's in `io.ltr8.unicode.units`, in ltr8-unicode-units-java, the TypeScript's in
ltr8-unicode-units-typescript, the Rust's in the crate `ltr8-unicode-units`, in
ltr8-unicode-units-rust, the Python's in the distribution `ltr8-unicode-units`, imported as
`ltr8.unicode_units`, in ltr8-unicode-units-python, and the Go's in the module
`ltr8.io/unicode-units`, package `units`, in ltr8-unicode-units-go. The Java and the TypeScript were
first built in ltr8-io-tson-java's `ltr8-unicode-units` module and ltr8-io-tson-typescript's
`packages/tson/src/unicode-units`, which hold frozen copies; a change is made in the port. In Java
each question has a whole form and a range form `(…, from, to)`, and each that reads octets takes a
`byte[]` or a `ByteBuffer`, the buffer read by absolute index from its position to its limit. In
TypeScript `from` and `to` are optional arguments of the one function, and octets are a
`Uint8Array`. The TypeScript's modules are the Java's classes, `codePoints.ts`, `utf8.ts`,
`utf16.ts` and `quote.ts`, each exporting plain functions whose names carry the unit, from one entry
point. In Rust the functions are the crate's root, a question over octets takes
`&(impl AsRef<[u8]> + ?Sized)`, so a `str`, a `[u8]`, a `String` or a `Vec<u8>` by reference,
unless its row names a `&[u8]`, the two UTF-16 indexes take a `&str`, and a range is the host's
own slice, so no question has a range form. The two code-point
bounds have a form of a `&str` and a form of octets, as Go's have two names, since Rust has no
overloading and a `&str` is counted faster than octets that may be ill-formed. The crate is
`no_std`, and exports 17 items: these functions, `Utf8Error`, `Utf8Reason` and `OutOfRange`.
`quote`, `escape` and `code_point_name` are behind the Cargo feature `alloc`, on by default, and
the other 14 need no allocator. Where the Rust's cell names the
host's expression, the port exports nothing for the row ([The host's own](#the-hosts-own)); where it
reads "none", the row is a capability that the port declares it lacks
([`differences.md`](differences.md)). In Python each question has one function, and a range is its
`pos` and `endpos`, clamped as `re` clamps them; a question that reads text takes a `str` and one
that reads octets takes `bytes`, a `bytearray` or a `memoryview`, and `quote`, `escape`,
`code_point_length` and the code-point bounds take either. A code-point index counts from `pos`, but
for `lone_surrogate_index`'s, which counts from the start of the whole text as the Java's does, and
a UTF-16 or an octet index counts from the start of the whole. The package exports 22 names, and a
refusal is a `Utf8SyntaxError`, a `ValueError` with the reason, the index and the subpart's length
as its attributes. In Go each question over text is a function of a `string` and, where it reads
octets, a function of a `[]byte` beside it; a limit is an `int64` and an index an `int`; a range is
the host's own slice, so no question has a range form; and a refusal is a `*SyntaxError` returned as
an `error`, with the reason, the index and the subpart's length as its fields.

## Counting

| Question                                             | Format        | Java                                                | TypeScript                    | Python                                              | Rust                                            | Go                                                     |
| ---------------------------------------------------- | ------------- | --------------------------------------------------- | ----------------------------- | --------------------------------------------------- | ----------------------------------------------- | ------------------------------------------------------ |
| The code points in a text                            | `code-points` | `CodePoints.length(CharSequence)` → `int`           | `codePointLength(string)`     | `len(text)`                                         | `text.chars().count()`                          | `CodePointsInString(string)` → `int`                   |
| The code points in the text UTF-8 octets decode to   | `code-points` | `CodePoints.length(byte[])`, `(ByteBuffer)` → `int` | `codePointLength(Uint8Array)` | `code_point_length(octets, /, pos, endpos)` → `int` | `code_point_length(&[u8])` → `usize` | `CodePoints([]byte)` → `int`                           |
| The UTF-16 units in the text UTF-8 octets decode to  | `utf16-units` | `Utf16.length(byte[])`, `(ByteBuffer)` → `int`      | `utf16Length(Uint8Array)`     | `utf16_length(octets, /, pos, endpos)` → `int`      | `utf16_length(&(impl AsRef<[u8]> + ?Sized))` → `usize`      | `UTF16Len([]byte)`, `UTF16LenInString(string)` → `int` |
| The octets of a text's UTF-8, a lone surrogate three | `utf8-octets` | `Utf8.length(CharSequence)` → `long`                | `utf8Length(string)`          | `utf8_length(text, /, pos, endpos)` → `int`         | `text.len()`                                    | `len(s)`                                               |

## Bounds

| Question                                                            | Format                   | Java                                                                       | TypeScript                                              | Python                                                                          | Rust                                                                 | Go                                                                                                   |
| ------------------------------------------------------------------- | ------------------------ | -------------------------------------------------------------------------- | ------------------------------------------------------- | ------------------------------------------------------------------------------- | -------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Whether a text, or UTF-8 octets, holds more than `max` code points  | `code-points-more-than`  | `CodePoints.isLongerThan(CharSequence \| byte[] \| ByteBuffer, long max)`  | `isLongerThanCodePoints(string \| Uint8Array, max)`     | `is_longer_than_code_points(text_or_octets, maximum, /, pos, endpos)` → `bool`  | `is_longer_than_code_points(&str, max: usize)`, `is_longer_than_code_points_bytes(&[u8], max: usize)` → `bool`  | `LongerThanCodePoints(string, max int64)`, `LongerThanCodePointsBytes([]byte, max int64)` → `bool`   |
| Whether a text, or UTF-8 octets, holds fewer than `min` code points | `code-points-fewer-than` | `CodePoints.isShorterThan(CharSequence \| byte[] \| ByteBuffer, long min)` | `isShorterThanCodePoints(string \| Uint8Array, min)`    | `is_shorter_than_code_points(text_or_octets, minimum, /, pos, endpos)` → `bool` | `is_shorter_than_code_points(&str, min: usize)`, `is_shorter_than_code_points_bytes(&[u8], min: usize)` → `bool` | `ShorterThanCodePoints(string, min int64)`, `ShorterThanCodePointsBytes([]byte, min int64)` → `bool` |
| Whether a text's UTF-8 is more than `max` octets                    | `utf8-octets-more-than`  | `Utf8.isLongerThan(CharSequence, long max)`                                | `isLongerThanUtf8Bytes(string, max)`                    | `is_longer_than_utf8(text, maximum, /, pos, endpos)` → `bool`                   | `text.len() > max`                                                   | `int64(len(s)) > max`                                                                                |
| Whether a text's UTF-8 is fewer than `min` octets                   | `utf8-octets-fewer-than` | `Utf8.isShorterThan(CharSequence, long min)`                               | `isShorterThanUtf8Bytes(string, min)`                   | `is_shorter_than_utf8(text, minimum, /, pos, endpos)` → `bool`                  | `text.len() < min`                                                   | `int64(len(s)) < min`                                                                                |
| A limit below zero                                                  | `choice-negative-limit`  | answered: more than it is `true`, fewer than it `false`                    | answered: more than it is `true`, fewer than it `false` | answered: more than it is `True`, fewer than it `False`                         | none: declared `negative_options`                                    | answered: more than it is `true`, fewer than it `false`                                              |

## Lone surrogates

| Question                                            | Format                 | Java                                                             | TypeScript                                           | Python                                                                       | Rust                                                      | Go                                                           |
| --------------------------------------------------- | ---------------------- | ---------------------------------------------------------------- | ---------------------------------------------------- | ---------------------------------------------------------------------------- | --------------------------------------------------------- | ------------------------------------------------------------ |
| The index of a text's first lone surrogate, or none | `first-lone-surrogate` | `Utf16.loneSurrogateIndex(CharSequence)` → a UTF-16 index, or -1 | `loneSurrogateIndex(string)` → a UTF-16 index, or -1 | `lone_surrogate_index(text, /, pos, endpos)` → a code-point index, or `None` | none: a `str` holds none; declared `first_lone_surrogate` | none: a `string` holds none; declared `first_lone_surrogate` |

## UTF-8

| Question                                                                   | Format                              | Java                                                                                                        | TypeScript                                                  | Python                                                                                 | Rust                                                                            | Go                                                                                       |
| -------------------------------------------------------------------------- | ----------------------------------- | ----------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- | -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| The text UTF-8 octets encode, raising a refusal                            | `utf8-text`                         | `Utf8.decode(byte[] \| ByteBuffer)` → `String`                                                              | `decodeUtf8(Uint8Array)`                                    | `decode_utf8(octets, /, pos, endpos)` → `str`                                          | `decode_utf8(&[u8])` → `Result<&str, Utf8Error>`, the text borrowing the octets | `Check([]byte)`, then the host's `string(b)`                                             |
| Whether octets are UTF-8, raising a refusal and making no text             | `utf8-text`                         | `Utf8.check(byte[] \| ByteBuffer)`                                                                          | `checkUtf8(Uint8Array)`                                     | `check_utf8(octets, /, pos, endpos)` → `None`                                          | `decode_utf8(&[u8])`, the text dropped                                          | `Check([]byte)`, `CheckString(string)` → `error`                                         |
| Whether octets are UTF-8                                                   | `utf8-text`                         | `Utf8.isValid(byte[] \| ByteBuffer)`                                                                        | `isValidUtf8(Uint8Array)`                                   | `is_valid_utf8(octets, /, pos, endpos)` → `bool`                                       | `core::str::from_utf8(octets).is_ok()`                                          | `utf8.Valid([]byte)`, `utf8.ValidString(string)`                                         |
| Octets read to the caller's value, or the refusal answered without raising | `utf8-text`, `utf8-maximal-subpart` | `Utf8.read(byte[] \| ByteBuffer, Utf8Value, Utf8Refusal)`, which hands the refusal to the caller's function | `utf8Refusal(Uint8Array)` → a `Utf8Refusal`, or `undefined` | `utf8_refusal(octets, /, pos, endpos)` → `Utf8Refusal` or `None`                       | `decode_utf8(&[u8])`, a `Result` that holds either                              | `Check([]byte)`, an `error` that is a `*SyntaxError` and holds the refusal as data       |
| The refusal raised                                                         | `utf8-text`                         | `Utf8SyntaxException`, an `IllegalArgumentException`                                                        | `Utf8SyntaxError`, a `SyntaxError`                          | `Utf8SyntaxError`, a `ValueError`                                                      | `Utf8Error`, an `Err` value that implements `core::error::Error`                | `*SyntaxError`, an `error`                                                               |
| Its reason                                                                 | `utf8-text`                         | `reason()` → `Utf8SyntaxException.Reason`: `INVALID_START`, `INVALID_CONTINUATION`, `TRUNCATED`             | `reason` → `Utf8Reason`, the same three strings             | `reason` → `Utf8Reason`: `'INVALID_START'`, `'INVALID_CONTINUATION'`, `'TRUNCATED'`    | `reason()` → `Utf8Reason`: `InvalidStart`, `InvalidContinuation`, `Truncated`   | `Reason` → `Reason`: `InvalidStart`, `InvalidContinuation`, `Truncated`, with `String()` |
| Its index, the first octet of the sequence refused                         | `utf8-text`                         | `index()`                                                                                                   | `index`                                                     | `index` → `int`, of the whole octets                                                   | `index()` → `usize`                                                             | `Index` → `int`                                                                          |
| The octets of the sequence's maximal subpart                               | `utf8-maximal-subpart`              | `length()`                                                                                                  | `length`                                                    | `length` → `int`                                                                       | `subpart_len()` → `usize`                                                       | `Length` → `int`                                                                         |
| The caller's value of well-formed octets                                   | `utf8-text`                         | `Utf8Value<S, T>`: `T value(S octets, int from, int to)`                                                    | —                                                           | —                                                                                      | —                                                                               | —                                                                                        |
| The refusal that raises what `check` raises                                | `utf8-text`                         | `Utf8Refusal.throwing()`                                                                                    | `new Utf8SyntaxError(refusal)`                              | a `Utf8Refusal` holds the `reason`, `index` and `length` of the error, and is no error | the `Utf8Error` itself                                                          | the `*SyntaxError` itself                                                                |
| The words of a refusal, as its message has them                            | `utf8-text`                         | `Utf8Refusal.detail(reason, index, length)` → `String`                                                      | `new Utf8SyntaxError(refusal).message`                      | `str(error)`, numbers alone                                                            | `Utf8Error`'s `Display`, `to_string()`                                          | `Error()` of the `*SyntaxError`                                                          |

## Quoting

| Question                                                                    | Format            | Java                                               | TypeScript                            | Python                                           | Rust                                                        | Go                                                  |
| --------------------------------------------------------------------------- | ----------------- | -------------------------------------------------- | ------------------------------------- | ------------------------------------------------ | ----------------------------------------------------------- | --------------------------------------------------- |
| The quotation of a text                                                     | `quotation`       | `Quote.of(CharSequence)` → `String`                | `quote(string)`                       | `quote(text_or_octets, /, pos, endpos)` → `str`  | `quote(&(impl AsRef<[u8]> + ?Sized))` → `String`, of `text.as_bytes()`  | `Quote(string)` → `string`                          |
| The quotation of UTF-8 octets                                               | `quotation`       | `Quote.of(byte[] \| ByteBuffer)` → `String`        | `quote(Uint8Array)`                   | `quote(text_or_octets, /, pos, endpos)` → `str`  | `quote(&(impl AsRef<[u8]> + ?Sized))` → `String`                        | `QuoteBytes([]byte)` → `string`                     |
| The escapes a quotation writes of a text, with no quotes and no bound       | `escape`          | `Quote.escape(CharSequence)` → `String`            | `escape(string)`                      | `escape(text_or_octets, /, pos, endpos)` → `str` | `escape(&(impl AsRef<[u8]> + ?Sized))` → `String`, of `text.as_bytes()` | `Escape(string)` → `string`                         |
| The escapes a quotation writes of UTF-8 octets, with no quotes and no bound | `escape`          | `Quote.escape(byte[] \| ByteBuffer)` → `String`    | `escape(Uint8Array)`                  | `escape(text_or_octets, /, pos, endpos)` → `str` | `escape(&(impl AsRef<[u8]> + ?Sized))` → `String`                       | `EscapeBytes([]byte)` → `string`                    |
| A code point's name, `U+` and at least four upper-case hexadecimal digits   | `code-point-name` | `CodePoints.name(int codePoint)` → `String`        | `codePointName(codePoint)` → `string` | `code_point_name(code_point, /)` → `str`         | `code_point_name(u32)` → `Result<String, OutOfRange>`       | `CodePointName(rune)` → `(string, error)`           |
| A value that is no code point, refused                                      | `code-point-name` | `IllegalArgumentException`, read as `OUT_OF_RANGE` | `RangeError`, read as `OUT_OF_RANGE`  | a `ValueError`, read as `OUT_OF_RANGE`           | `OutOfRange`, read as `OUT_OF_RANGE`                        | `ErrOutOfRange`, a constant, read as `OUT_OF_RANGE` |

## Indexes

| Question                                                                 | Format                                                   | Java                                                                     | TypeScript                                                           | Python                                                                  | Rust                                                                                   | Go                                                                                        |
| ------------------------------------------------------------------------ | -------------------------------------------------------- | ------------------------------------------------------------------------ | -------------------------------------------------------------------- | ----------------------------------------------------------------------- | -------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| The UTF-16 index of a text's code point at an index, or of its end       | `utf16-index-of-code-point`                              | `Utf16.index(CharSequence text, int codePointIndex)` → `int`             | `utf16Index(text: string, codePointIndex)` → `number`                | `utf16_index(text, code_point_index, /, pos, endpos)` → `int`           | `utf16_index(&str, code_point_index: usize)` → `Result<usize, OutOfRange>`             | `UTF16Index(string, cp int)` → `(int, error)`                                             |
| The code-point index of a text's UTF-16 unit at an index, or of its end  | `code-point-index-of-utf16`                              | `CodePoints.index(CharSequence text, int utf16Index)` → `int`            | `codePointIndex(text: string, utf16Index)` → `number`                | `code_point_index_of_utf16(text, utf16_index, /, pos, endpos)` → `int`  | `code_point_index_of_utf16(&str, utf16_index: usize)` → `Result<usize, OutOfRange>`    | `CodePointIndexOfUTF16(string, i int)` → `(int, error)`                                   |
| The octet index of UTF-8 octets' code point at an index, or of their end | `octet-index-of-code-point`                              | `Utf8.index(byte[] \| ByteBuffer octets, int codePointIndex)` → `int`    | `utf8Index(octets: Uint8Array, codePointIndex)` → `number`           | `utf8_index(octets, code_point_index, /, pos, endpos)` → `int`          | `utf8_index(&(impl AsRef<[u8]> + ?Sized), code_point_index: usize)` → `Result<usize, OutOfRange>`  | `ByteIndex([]byte, cp int)`, `ByteIndexInString(string, cp int)` → `(int, error)`         |
| The code-point index of UTF-8 octets' octet at an index, or of their end | `code-point-index-of-octet`                              | `CodePoints.index(byte[] \| ByteBuffer octets, int octetIndex)` → `int`  | `codePointIndex(octets: Uint8Array, octetIndex)` → `number`          | `code_point_index_of_utf8(octets, octet_index, /, pos, endpos)` → `int` | `code_point_index(&(impl AsRef<[u8]> + ?Sized), octet_index: usize)` → `Result<usize, OutOfRange>` | `CodePointIndex([]byte, i int)`, `CodePointIndexInString(string, i int)` → `(int, error)` |
| An index below 0 or past the end, refused                                | each index format                                        | `IndexOutOfBoundsException`, read as `OUT_OF_RANGE`                      | `RangeError`, read as `OUT_OF_RANGE`                                 | an `IndexError`, read as `OUT_OF_RANGE`                                 | `OutOfRange`, read as `OUT_OF_RANGE`; an index below 0 is no `usize`                   | `ErrOutOfRange`, read as `OUT_OF_RANGE`                                                   |
| An index inside a character                                              | `code-point-index-of-utf16`, `code-point-index-of-octet` | answers the start of the character the index falls in, with no exception | answers the start of the character the index falls in, with no error | answers the start of the character the index falls in, with no error    | answers the start of the character the index falls in, with no error                   | answers the start of the character the index falls in, with no error                      |

Each has a range form `(…, from, to, index)`, in which the code-point index counts from `from` and
the UTF-16 or octet index is absolute. A reader maps `IndexOutOfBoundsException` and `RangeError`
to `OUT_OF_RANGE`.

## Stepping

| Question                                                          | Format                      | Java                                                                    | TypeScript                                                       | Python                       | Rust                         | Go                           |
| ----------------------------------------------------------------- | --------------------------- | ----------------------------------------------------------------------- | ---------------------------------------------------------------- | ---------------------------- | ---------------------------- | ---------------------------- |
| The code point at a UTF-16 index                                  | `code-point-at`             | `CodePoints.at(CharSequence text, int index[, int to])` → `int`         | `codePointAt(text: string, index[, to])` → `number`              | none: declared `utf16_steps` | none: declared `utf16_steps` | none: declared `utf16_steps` |
| The code point that ends just before a UTF-16 index               | `code-point-before`         | `CodePoints.before(CharSequence text, [int from,] int index)` → `int`   | `codePointBefore(text: string, [from,] index)` → `number`        | none: declared `utf16_steps` | none: declared `utf16_steps` | none: declared `utf16_steps` |
| The UTF-16 index just after the code point at an index            | `next-code-point-index`     | `CodePoints.next(CharSequence text, int index[, int to])` → `int`       | `nextCodePointIndex(text: string, index[, to])` → `number`       | none: declared `utf16_steps` | none: declared `utf16_steps` | none: declared `utf16_steps` |
| The UTF-16 index of the code point that ends just before an index | `previous-code-point-index` | `CodePoints.previous(CharSequence text, [int from,] int index)` → `int` | `previousCodePointIndex(text: string, [from,] index)` → `number` | none: declared `utf16_steps` | none: declared `utf16_steps` | none: declared `utf16_steps` |
| An index a step cannot read from, refused                         | each step                   | `IndexOutOfBoundsException`, read as `OUT_OF_RANGE`                     | `RangeError`, read as `OUT_OF_RANGE`                             | none: declared `utf16_steps` | none: declared `utf16_steps` | none: declared `utf16_steps` |
| An index between a pair's halves                                  | each step                   | reads the half it meets as itself, with no exception                    | reads the half it meets as itself, with no error                 | none: declared `utf16_steps` | none: declared `utf16_steps` | none: declared `utf16_steps` |

A step's range is on the side it reads toward: `to` for `at` and `next`, `from` for `before` and
`previous`, and a pair is judged within it. Over a whole text the JDK's `Character.codePointAt`,
`Character.codePointBefore` and `Character.offsetByCodePoints` by 1 and by -1 answer the same; the
port's own forms add the range.

## Writing

No question of this library writes a value as text, so no port has what the case format calls a
write: no write of a value under options, no write of a text, no write by parts and no check of a
write, and no refusal for a value a write cannot write. Of the questions the contract's Judging a
case lists, each port answers its reads alone, under the names above. The quotation, the escape and
a code point's name each answer a text, and are reads of the rows above; none takes an option that
bounds what it answers. No question refuses for a length, so no port's refusal carries a count.

## The host's own

A port answers a question with its host's own implementation wherever that is faster than the port's
scan, for every question of this library: a strict UTF-8 decoder, a code-point count, a length in
UTF-8. Faster is measured on the runtimes the port supports, at sizes from a short token to a
megabyte, and holds at the short sizes too, which are most of what a caller asks.

The host's implementation is used only where it answers alike: it refuses what the suite refuses and
nothing else, keeps a byte order mark, and counts a lone surrogate and a maximal subpart as the
suite counts them. That is easy to miss: Java's `String.getBytes(UTF_8)` writes an unpaired
surrogate as `?`, one octet, where the suite counts three, so its length is not `utf8-octets`;
JavaScript's `TextEncoder` writes U+FFFD, three, and agrees.

Where the host's implementation throws, the port's scan answers, the text or the refusal: the host's
throw is never itself the port's answer. A host's decoder that refuses names no reason or index, and
may throw where it cannot read the input at all, as a browser's `TextDecoder` does for a view of
shared memory; the scan finds what the octets are. Octets the host reads are never scanned.

A bound answers from the text's length wherever the length settles it, reading nothing, however long
the text. Only where it does not, where the text is no longer than a few times the limit, may a
host's count of the whole text take the place of the scan.

A port asks whether its host has the implementation where a host may not, and a JavaScript runtime
without `TextDecoder` is read by the port's own scan. A port with such a fallback asks the suite of
both paths. Which of the host's implementations a port uses, and the measurements that chose it, are
the port's to record, in its README or, until it has one, where the port is held.

## Beyond the suite

A port exports the questions above and nothing else: for a library this stable an export is a
promise every port keeps, so a question becomes one only with a form in every port and cases
here. A form may be the host's own expression, as Go's `len(s)` for the octets of a text's UTF-8,
where the host answers the question exactly; the port then exports nothing for it, and its reader
asks the host's form. A port lacks a form only for a question its declarations mark
([`differences.md`](differences.md)).

Each port may hold more for its own use and its own tests, unexported. The TypeScript holds, in its
modules and marked internal, a pair's code point, a code point's UTF-16 and UTF-8 lengths, the
surrogate and scalar-value predicates, whether the unit at an index is a lone surrogate, a decode
that answers nothing where it refuses, the length of one sequence, `encodeUtf8`, the quotation's
bound, and the ASCII predicate and lower-casing. Which of them a caller needs, and so whether one
becomes a question, is for the owner to decide.
