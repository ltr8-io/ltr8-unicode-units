# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port that has it, under the name its row gives. The second column is the
format of [`../conformance/cases/README.md`](../conformance/cases/README.md) that asks it, named for
the question and never for a class or a method, so that a port's names can change and the suite's
cannot. A name a port adds or changes is added or changed here in the same change.

The names are those of the two implementations that exist, neither released, each in its port's
repository: the Java's in `io.ltr8.unicode.units`, in ltr8-unicode-units-java, and the TypeScript's
in ltr8-unicode-units-typescript. They were first built in ltr8-io-tson-java's `ltr8-unicode-units`
module and ltr8-io-tson-typescript's `packages/tson/src/unicode-units`, which hold frozen copies; a
change is made in the port. In Java each question has a whole form and a range form `(…, from, to)`,
and each that reads octets takes a `byte[]` or a `ByteBuffer`, the buffer read by absolute index
from its position to its limit. In TypeScript `from` and `to` are optional arguments of the one
function, and octets are a `Uint8Array`. The TypeScript's modules are the Java's classes,
`codePoints.ts`, `utf8.ts`, `utf16.ts` and `quote.ts`, each exporting plain functions whose names
carry the unit, from one entry point.

## Counting

| Question                                             | Format        | Java                                                | TypeScript                    |
| ---------------------------------------------------- | ------------- | --------------------------------------------------- | ----------------------------- |
| The code points in a text                            | `code-points` | `CodePoints.length(CharSequence)` → `int`           | `codePointLength(string)`     |
| The code points in the text UTF-8 octets decode to   | `code-points` | `CodePoints.length(byte[])`, `(ByteBuffer)` → `int` | `codePointLength(Uint8Array)` |
| The UTF-16 units in the text UTF-8 octets decode to  | `utf16-units` | `Utf16.length(byte[])`, `(ByteBuffer)` → `int`      | `utf16Length(Uint8Array)`     |
| The octets of a text's UTF-8, a lone surrogate three | `utf8-octets` | `Utf8.length(CharSequence)` → `long`                | `utf8Length(string)`          |

## Bounds

| Question                                                            | Format                   | Java                                                                       | TypeScript                                              |
| ------------------------------------------------------------------- | ------------------------ | -------------------------------------------------------------------------- | ------------------------------------------------------- |
| Whether a text, or UTF-8 octets, holds more than `max` code points  | `code-points-more-than`  | `CodePoints.isLongerThan(CharSequence \| byte[] \| ByteBuffer, long max)`  | `isLongerThanCodePoints(string \| Uint8Array, max)`     |
| Whether a text, or UTF-8 octets, holds fewer than `min` code points | `code-points-fewer-than` | `CodePoints.isShorterThan(CharSequence \| byte[] \| ByteBuffer, long min)` | `isShorterThanCodePoints(string \| Uint8Array, min)`    |
| Whether a text's UTF-8 is more than `max` octets                    | `utf8-octets-more-than`  | `Utf8.isLongerThan(CharSequence, long max)`                                | `isLongerThanUtf8Bytes(string, max)`                    |
| Whether a text's UTF-8 is fewer than `min` octets                   | `utf8-octets-fewer-than` | `Utf8.isShorterThan(CharSequence, long min)`                               | `isShorterThanUtf8Bytes(string, min)`                   |
| A limit below zero                                                  | `choice-negative-limit`  | answered: more than it is `true`, fewer than it `false`                    | answered: more than it is `true`, fewer than it `false` |

## Lone surrogates

| Question                                            | Format                 | Java                                                             | TypeScript                                           |
| --------------------------------------------------- | ---------------------- | ---------------------------------------------------------------- | ---------------------------------------------------- |
| The index of a text's first lone surrogate, or none | `first-lone-surrogate` | `Utf16.loneSurrogateIndex(CharSequence)` → a UTF-16 index, or -1 | `loneSurrogateIndex(string)` → a UTF-16 index, or -1 |

## UTF-8

| Question                                                                   | Format                              | Java                                                                                                        | TypeScript                                                  |
| -------------------------------------------------------------------------- | ----------------------------------- | ----------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| The text UTF-8 octets encode, raising a refusal                            | `utf8-text`                         | `Utf8.decode(byte[] \| ByteBuffer)` → `String`                                                              | `decodeUtf8(Uint8Array)`                                    |
| Whether octets are UTF-8, raising a refusal and making no text             | `utf8-text`                         | `Utf8.check(byte[] \| ByteBuffer)`                                                                          | `checkUtf8(Uint8Array)`                                     |
| Whether octets are UTF-8                                                   | `utf8-text`                         | `Utf8.isValid(byte[] \| ByteBuffer)`                                                                        | `isValidUtf8(Uint8Array)`                                   |
| Octets read to the caller's value, or the refusal answered without raising | `utf8-text`, `utf8-maximal-subpart` | `Utf8.read(byte[] \| ByteBuffer, Utf8Value, Utf8Refusal)`, which hands the refusal to the caller's function | `utf8Refusal(Uint8Array)` → a `Utf8Refusal`, or `undefined` |
| The refusal raised                                                         | `utf8-text`                         | `Utf8SyntaxException`, an `IllegalArgumentException`                                                        | `Utf8SyntaxError`, a `SyntaxError`                          |
| Its reason                                                                 | `utf8-text`                         | `reason()` → `Utf8SyntaxException.Reason`: `INVALID_START`, `INVALID_CONTINUATION`, `TRUNCATED`             | `reason` → `Utf8Reason`, the same three strings             |
| Its index, the first octet of the sequence refused                         | `utf8-text`                         | `index()`                                                                                                   | `index`                                                     |
| The octets of the sequence's maximal subpart                               | `utf8-maximal-subpart`              | `length()`                                                                                                  | `length`                                                    |
| The caller's value of well-formed octets                                   | `utf8-text`                         | `Utf8Value<S, T>`: `T value(S octets, int from, int to)`                                                    | —                                                           |
| The refusal that raises what `check` raises                                | `utf8-text`                         | `Utf8Refusal.throwing()`                                                                                    | `new Utf8SyntaxError(refusal, octets)`                      |
| The words of a refusal, as its message has them                            | `utf8-text`                         | `Utf8Refusal.detail(byte[] \| ByteBuffer, from, to, reason, index, length)` → `String`                      | `new Utf8SyntaxError(refusal, octets).message`              |

## Quoting

| Question                                                                    | Format            | Java                                               | TypeScript                            |
| --------------------------------------------------------------------------- | ----------------- | -------------------------------------------------- | ------------------------------------- |
| The quotation of a text                                                     | `quotation`       | `Quote.of(CharSequence)` → `String`                | `quote(string)`                       |
| The quotation of UTF-8 octets                                               | `quotation`       | `Quote.of(byte[] \| ByteBuffer)` → `String`        | `quote(Uint8Array)`                   |
| The escapes a quotation writes of a text, with no quotes and no bound       | `escape`          | `Quote.escape(CharSequence)` → `String`            | `escape(string)`                      |
| The escapes a quotation writes of UTF-8 octets, with no quotes and no bound | `escape`          | `Quote.escape(byte[] \| ByteBuffer)` → `String`    | `escape(Uint8Array)`                  |
| A code point's name, `U+` and at least four upper-case hexadecimal digits   | `code-point-name` | `CodePoints.name(int codePoint)` → `String`        | `codePointName(codePoint)` → `string` |
| A value that is no code point, refused                                      | `code-point-name` | `IllegalArgumentException`, read as `OUT_OF_RANGE` | `RangeError`, read as `OUT_OF_RANGE`  |

## Indexes

| Question                                                                 | Format                                                   | Java                                                                     | TypeScript                                                           |
| ------------------------------------------------------------------------ | -------------------------------------------------------- | ------------------------------------------------------------------------ | -------------------------------------------------------------------- |
| The UTF-16 index of a text's code point at an index, or of its end       | `utf16-index-of-code-point`                              | `Utf16.index(CharSequence text, int codePointIndex)` → `int`             | `utf16Index(text: string, codePointIndex)` → `number`                |
| The code-point index of a text's UTF-16 unit at an index, or of its end  | `code-point-index-of-utf16`                              | `CodePoints.index(CharSequence text, int utf16Index)` → `int`            | `codePointIndex(text: string, utf16Index)` → `number`                |
| The octet index of UTF-8 octets' code point at an index, or of their end | `octet-index-of-code-point`                              | `Utf8.index(byte[] \| ByteBuffer octets, int codePointIndex)` → `int`    | `utf8Index(octets: Uint8Array, codePointIndex)` → `number`           |
| The code-point index of UTF-8 octets' octet at an index, or of their end | `code-point-index-of-octet`                              | `CodePoints.index(byte[] \| ByteBuffer octets, int octetIndex)` → `int`  | `codePointIndex(octets: Uint8Array, octetIndex)` → `number`          |
| An index below 0 or past the end, refused                                | each index format                                        | `IndexOutOfBoundsException`, read as `OUT_OF_RANGE`                      | `RangeError`, read as `OUT_OF_RANGE`                                 |
| An index inside a character                                              | `code-point-index-of-utf16`, `code-point-index-of-octet` | answers the start of the character the index falls in, with no exception | answers the start of the character the index falls in, with no error |

Each has a range form `(…, from, to, index)`, in which the code-point index counts from `from` and
the UTF-16 or octet index is absolute. A reader maps `IndexOutOfBoundsException` and `RangeError`
to `OUT_OF_RANGE`.

## Stepping

| Question                                                          | Format                      | Java                                                                    | TypeScript                                                       |
| ----------------------------------------------------------------- | --------------------------- | ----------------------------------------------------------------------- | ---------------------------------------------------------------- |
| The code point at a UTF-16 index                                  | `code-point-at`             | `CodePoints.at(CharSequence text, int index[, int to])` → `int`         | `codePointAt(text: string, index[, to])` → `number`              |
| The code point that ends just before a UTF-16 index               | `code-point-before`         | `CodePoints.before(CharSequence text, [int from,] int index)` → `int`   | `codePointBefore(text: string, index[, from])` → `number`        |
| The UTF-16 index just after the code point at an index            | `next-code-point-index`     | `CodePoints.next(CharSequence text, int index[, int to])` → `int`       | `nextCodePointIndex(text: string, index[, to])` → `number`       |
| The UTF-16 index of the code point that ends just before an index | `previous-code-point-index` | `CodePoints.previous(CharSequence text, [int from,] int index)` → `int` | `previousCodePointIndex(text: string, index[, from])` → `number` |
| An index a step cannot read from, refused                         | each step                   | `IndexOutOfBoundsException`, read as `OUT_OF_RANGE`                     | `RangeError`, read as `OUT_OF_RANGE`                             |
| An index between a pair's halves                                  | each step                   | reads the half it meets as itself, with no exception                    | reads the half it meets as itself, with no error                 |

A step's range is on the side it reads toward: `to` for `at` and `next`, `from` for `before` and
`previous`, and a pair is judged within it. Over a whole text the JDK's `Character.codePointAt`,
`Character.codePointBefore` and `Character.offsetByCodePoints` by 1 and by -1 answer the same; the
port's own forms add the range.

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
becomes a question, is for the owner to decide. Its conversions between UTF-16 and code-point
indexes are to become the TypeScript forms of the Indexes questions.
