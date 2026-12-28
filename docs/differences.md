# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

The owner's decisions behind these entries are in ltr8-io-standards' `docs/unicode-units-ports.md`,
What the owner decided. None changes an answer.

## Capability declarations

A port declares each capability of the suite it lacks, and its reader skips the cases that mark it
and no others ([`conformance/cases/README.md`](../conformance/cases/README.md), The
capabilities). A case marked by two declarations is skipped once.

| Port       | Declares it lacks                                                            |
| ---------- | ---------------------------------------------------------------------------- |
| Java       | none                                                                         |
| TypeScript | none                                                                         |
| Python     | `utf16_steps`                                                                |
| Go         | `lone_surrogates`, `utf16_steps`, `first_lone_surrogate`                     |
| Rust       | `lone_surrogates`, `utf16_steps`, `first_lone_surrogate`, `negative_options` |

A port's reader asserts the number of cases it runs and skips for each declaration, against the
suite it pins.

No port declares `write_reasons` or `count`, the contract's capabilities of an answer, which skip
no case. No port has a write ([`surface.md`](surface.md), Writing), and no refusal of a port is for
a length, so neither leaves a part of an answer uncompared here, and no case of the suite marks
either.

- **`lone_surrogates`.** A Go `string` holds a lone surrogate only as the octets `ED A0 80`, which
  are no UTF-8 and three maximal subparts, so every count of it in code points would differ from
  the case's. A Rust `&str` holds none. A Python `str` holds them, and counts each one.
- **`utf16_steps`.** The steps read a UTF-16 index, the unit of Java's and JavaScript's strings and
  of their loops over code points. A Python index counts code points, and a Go or Rust index
  octets, and each host has its own loop: iterating a `str`, `for range` over a `string`, and
  `str::chars`.
- **`first_lone_surrogate`.** A Go `string` and a Rust `&str` cannot hold a lone surrogate, so there
  is none to find. Python finds it, and answers a code-point index.
- **`negative_options`.** Rust's limits and indexes are `usize` and its code point a `u32`, the
  types a Rust caller holds, and neither holds a value below 0. Python's `int`, and Go's `int` and
  `int64`, hold every option of the suite.

## Ones that change an answer

None.

## Ones that change no answer

- **A high surrogate followed by a low one is two code points in Python.** A `str` holds code
  points, so it can hold the two one after the other, beside the one supplementary character they
  are in UTF-16. The Python answers them as its own two code points: two lone surrogates, each one
  code point that `first-lone-surrogate` finds and a quotation escapes, and three octets of
  `utf8-octets`, six in all. A Java `String` and a JavaScript string hold the same two units as one
  pair, of one code point and four octets. No case asks it, since the case format never holds a high
  surrogate directly followed by a low one.
- **What a text is differs, and with it what an index counts.** The Java and the TypeScript read a
  string, whose index counts UTF-16 units, and octets, whose index counts octets. The Python reads a
  `str`, whose index counts code points, and octets. The Go and the Rust read a `string` or a
  `&str`, and octets, and count octets. Each reader converts the case's code-point index into its
  port's unit, as the contract's Indexes and lengths says.
- **The TypeScript's octets are a `Uint8Array` of the caller's own realm.** A `Uint8Array` made in
  another realm, as an iframe or a `vm` context, any other typed array and a `DataView` are refused
  with a `TypeError`, before a property of them is read, as the TypeScript's other ltr8 libraries
  judge octets. A Node `Buffer`, a view at an offset into a larger buffer and a view of a
  `SharedArrayBuffer` are each a `Uint8Array`, and are read as one. A caller copies another realm's
  array in with `new Uint8Array(bytes)`. No case gives such a value, so no answer of the suite
  differs.
- **A row of [`surface.md`](surface.md) may name the host's own expression**, as Go's `len(s)`,
  Rust's `s.len()` and Python's `len(text)`, where the host answers the question exactly. The port
  then exports nothing for the row, and its reader asks the host's form, which the suite holds as it
  holds any port's.
- **The Go has no range arguments.** A range of a text is the host's own slice, `b[from:to]` or
  `s[from:to]`, so no question of the Go takes `from` and `to`. A reader that is given a range
  slices the octets, and adds `from` to a refusal's index.
- **The Rust has no range arguments and no UTF-16 string forms.** A range of a text is the host's
  own slice, `&octets[from..to]` or `&text[from..to]`, and a `&str` is UTF-8, so no question of the
  Rust takes `from` and `to` or a UTF-16 string. A reader that is given a range slices the octets,
  and adds `from` to a refusal's index.
- **An index that is refused is an `OutOfRange` value in the Rust.** `utf8_index`,
  `code_point_index`, `utf16_index`, `code_point_index_of_utf16` and `code_point_name` answer
  `Err(OutOfRange)`, a value that holds neither the index nor the text, where the Java throws an
  `IndexOutOfBoundsException` and the TypeScript a `RangeError`. A reader reads each as
  `OUT_OF_RANGE`.
- **`ErrOutOfRange` is a constant in the Go.** An index or a code point that is refused answers
  `ErrOutOfRange`, a constant of an unexported string type, found by `errors.Is` and by `==`. It
  is no variable, which a caller could assign and so make every other caller's `errors.Is` false
  for the rest of the program, and no change after a tag could mend that. It holds neither the
  index nor the text. A reader reads it as `OUT_OF_RANGE`.
- **A Go `string` is decoded by `Check`, then the host's `string(b)`.** The Go has no function
  that returns a text from octets: a caller checks them, with `Check`, which refuses with a
  `*SyntaxError` of the reason, the index and the subpart's length, and converts with the host's
  `string(b)`, which copies. `Check` asks the host's `utf8.Valid` first and goes on to the
  library's own scan of Table 3-7 only for octets that are refused, for the reason and the place:
  an accepted text costs the host's pass, and a refusal the host's pass to the fault and the scan.
- **A Go `string` that is not UTF-8 is answered as the text its octets decode to, by the owner's
  decision of 2026-12-15.** A `string` may hold any octets. The Go reads one that is no UTF-8 as a
  decoder that writes one U+FFFD for each maximal subpart does: it counts each subpart one code
  point and one UTF-16 unit, and `utf8-octets` is its length, `len(s)`, which is the octets of the
  string and not of the text it decodes to. No case asks any of these of a string, since the case
  format holds only texts. The decision is recorded in ltr8-io-standards'
  `docs/unicode-units-ports.md`, and the Go's README states it. A later version may revisit it.
- **`decode_utf8` returns the `&str` with no copy in the Rust.** The text borrows the octets, where
  the Java and the TypeScript build a `String`. A refusal costs no more than a decode that is
  accepted, and builds nothing the size of the input.
- **A `Utf8Error` of the Rust carries the reason, the index and the subpart's length**, as the
  Java's and the TypeScript's do. The Rust works the reason out from the host's `Utf8Error`, which
  tells where the octets end inside a sequence (`error_len()` is `None`: `TRUNCATED`) and no more:
  for any other, the octet at `valid_up_to()` is `INVALID_CONTINUATION` from `C2` to `F4`, and
  `INVALID_START` otherwise.
- **The Rust declares four capabilities** (`lone_surrogates`, `utf16_steps`, `first_lone_surrogate`
  and `negative_options`), for the reasons in Capability declarations above. A `&str` holds no lone
  surrogate, the steps read a UTF-16 index that a `&str` has none of, and a `usize` and a `u32`
  hold no value below 0.
- **A range clamps as Python's `re` clamps it.** `pos` and `endpos` are clamped to the text, a `pos`
  past the end is the end, and a negative one is 0, as `Pattern.search` reads them, but for a value
  outside the range of a `Py_ssize_t`, above `sys.maxsize` or below `-sys.maxsize - 1`, which `re`
  refuses with an `OverflowError` and the Python clamps; no question of the Python refuses a range.
  The Java and the TypeScript refuse a range outside the text. A reader that is given a range passes
  it as it is.
- **A `Utf8SyntaxError` is a `ValueError` in the Python.** It is no `UnicodeDecodeError`, whose
  `object` would hold the octets, and it holds the reason, the index and the subpart's length, with
  a message of numbers alone, as the contract's refusal holds nothing of its input.
- **An index of the whole counts from the start of the whole, in a range.** A UTF-16 or an octet
  index is absolute: a refusal's index and the answer of `utf16_index` and `utf8_index` count from
  the start of the text or octets given, not from `pos`. A code-point index counts from `pos`, but
  for the one that `lone_surrogate_index` answers, which counts from the start of the whole text, as
  the Java's does. So a read of a range far into a text pays for the prefix: a UTF-16 index counts
  the units of the text before `pos`, which `utf16_index` and `code_point_index_of_utf16` read a
  piece at a time.
- **A Python question over text or octets takes both.** `code_point_length`, `quote`, `escape` and
  the code-point bounds read a `str` or octets, where the Java has a form for each and the Rust,
  for the bounds, a name for each: `is_longer_than_code_points` of a `&str` and
  `is_longer_than_code_points_bytes` of octets, and likewise for `is_shorter_than_code_points`. The
  Rust's `code_point_length` takes octets, and a `str`'s count is the host's. A `str` subclass is
  read as the `str` it is, its own methods not run.
- **The Python declares `utf16_steps` alone.** A step reads a UTF-16 index, and a Python `str` has
  none of its own. The other capabilities it holds: `lone_surrogates`, `first_lone_surrogate` and
  the negative options. A released `memoryview` is a `ValueError`, as the host raises it.
