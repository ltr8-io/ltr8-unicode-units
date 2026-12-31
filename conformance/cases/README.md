# The conformance suite

This directory is the conformance suite of ltr8-unicode-units: cases of texts, octets and answers,
in JSON, that every port must answer as stated. Each port has one test, its reader, that reads
every file here and checks every case against the library. This README is everything a reader's
author needs. Its first sections are the contract every ltr8 hub's suite shares, held byte for
byte with ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats, options,
reasons and families.

A port reads the suite at a hub commit it pins, or from a checkout this hub's checker has passed.

The cases are written to version 3 of the case format.

## The limits

A limit is a refusal that no option moves, by the owner's rule of 2026-12-16
(ltr8-io-standards `docs/limits.md`): its receiver must store the value another way, or use
another reader. A case refused for a limit states its refusal as any other, and a reader maps
this list onto its port's kind of refusal.

No refusal of this library is a limit.

<!-- common: begin -->
## The version

This is version 3 of the case format. The version is raised when a reader written to the last one
would misread a case. The hub's README states the version its cases are written to on a line of
its own, before this contract, reading exactly `The cases are written to version N of the case
format.`, and the hub's checker holds that line to the version it checks. A reader states the
versions it reads. It finds that line first, and a suite with no such line, or of a version it
does not read, is refused as a fault whose message names the version found and the versions the
reader reads; no case of it is judged.

## Discovery

The suite is every regular file in this directory whose name ends in `.json`, matched
case-sensitively, and nothing in its subdirectories. There is no manifest and no order: a reader
lists the directory, reads each such file, and runs every case in it. A file of another name, this
README among them, is no part of the suite. Each of these is a fault: an entry whose name ends in
`.json` that is not a regular file, a directory or a symbolic link among them; a suite of no file;
a suite whose files hold no case.

## A file

A file is ASCII alone: every byte is a printable ASCII character (0x20 to 0x7E) or a line feed
(0x0A), and there is no byte order mark. It is strict JSON (RFC 8259): no object holds a key
twice, no number is `NaN` or `Infinity`, and nothing follows the object but its final line feed.
`null` appears nowhere. A reader's JSON parser may keep the last of a repeated key, so a reader is
not asked to catch one: the hub's own checker does, and a port reads a pinned commit, or a checkout
the hub's checker has passed.

A file is one JSON object with exactly these keys:

- `family`: a string equal to the file's name without `.json`.
- `about`: a string, one sentence ending in `.`, saying what the family aims at.
- `cases`: an array of cases, possibly empty.

The layout of a file is fixed, so that a port's test may read a file, write it back as text of its
own, and compare the two. A file is these lines, each ended by a line feed:

- `{"family": F, "about": A, "cases": [`, where `F` and `A` are the two strings;
- each case, one a line, each line but the last ended by `,` before its line feed;
- `]}`.

Within a line, `, ` separates the members of an object or an array, `: ` follows a key, and there
is no other space outside a string. The keys of a case, and of a refusal, are in the order this
README lists them; the keys of every other object, `options` and each object within a value, are
in ascending order of their names, compared as ASCII. A number is an integer, written in decimal
digits with `-` before a negative one, no leading zero, no fraction and no exponent, and its
magnitude is at most 9007199254740991 (2^53 - 1): a quantity that can be larger is a string, in the
form the hub's README states. In a string, `"` and `\` are written `\"` and `\\`; backspace, form
feed, line feed, carriage return and tab `\b`, `\f`, `\n`, `\r` and `\t`; every other character
below U+0020 or above U+007E `\uXXXX`, in four lower-case hexadecimal digits, a supplementary
character as the two escapes of its UTF-16 surrogate pair; every other character, `/` among them,
as itself. This is what Python's `json.dumps` writes with `ensure_ascii=True` and its default
separators. A reader's JSON parser decodes every escape alike, and judging a case needs none of
this layout.

## A case

A case is a JSON object with these keys, in this order:

- `id`: a string `FAMILY.NAME`, where `FAMILY` is its file's family and `NAME` matches
  `[a-z0-9-]+(\.[a-z0-9-]+)*`. An id is unique in the whole suite and never reused for another
  case. A reader reports a failure by it.
- `format`: a string, the question asked: one of the formats this README's table lists. A format
  reads a text to a value, writes a value as text, or both.
- `options`: absent, or an object of the options the question is asked under, each named and valued
  as this README's table of options says for the format, for its read and its write alike. An
  option the object does not name is unset, and one this README gives a default then holds it.
  Which reads and writes the question is asked of follows from the object (Judging a case). An
  option whose value is a list is the set the list holds, never a way of saying the option is unset.
  A list this README says admits what it holds admits nothing when it is empty, so no parser is made
  with it and the case refuses the options; a list that excludes what it holds excludes nothing when
  it is empty, and the parser is made as the options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it under the case's
    `options`, or under none where it holds none.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly where this README says, of the format, that an accepted read holds it. A
    format may write values, through `value` cases, while its reads hold none, as where two hosts'
    types write two texts for one value read: one that reduces a rational and one that keeps its
    terms as read;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, and `index`, an integer of zero or more. With `input` or `octets`, the
    reason is one of the format's reasons of a read in this README, and the port refuses the text
    with its syntax refusal, of that reason, at that index, and `index` is absent exactly where
    this README says the reason names no position. With `value`, the reason is a reason of a read
    of the format or one of its writer's reasons (Judging a case, A writer's reason), the port's
    write refuses the value for it, and `index` is absent: a value has no position, and the case
    states no text the write would have made. Where the reason is a read's, the port's refusal
    still carries its index into that text (Indexes and lengths), which the reader does not
    compare.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser holds
    every value to, which no option sets. The port refuses with its constraint refusal, naming that
    option or rule, and no index. What breaks it is the value read, from a text of the format,
    unless this README says that the constraint is on the text, or that it is judged of the text
    before its form, as a length in the value's unit counted from the text's size: then the text is
    refused for it whether or not it is of the format, and a text not of the format gives no value.
    With `value`, the port's write refuses the value for it: the value breaks it, or the text the
    write would write breaks a length. A port names a constraint as it names the option or the rule,
    in its own casing: `max_length` is `MAX_LENGTH` or `maxLength`, and nothing else.
  - beside a `constraint` that bounds a length, `min_length`, `max_length` or `length`, and
    beside no other, `count`: an integer of zero or more, the count the bound was held to
    (Indexes and lengths). A read's refusal for a length of two units that the text is within
    holds none.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value under the case's options: the
  value read, for a case with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points. Every string in a case is one: an `input`, a
`written`, and any string within a `value`, an `accepted` or an option. Each is written in one of
two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault where a text is, and so is a string that holds a lone surrogate. No shape a hub gives a
value holds an array of integers one of which is from 55296 to 57343 (U+D800 to U+DFFF) but as a
text, so a reader tells a text written as an array by its content. A port whose string type
cannot hold a lone surrogate declares that it lacks the capability `lone_surrogates` (below).

A text that holds a lone surrogate has no octets: no UTF-8 encodes it, and it is never read as
octets. An encoder that writes another character in its place, as JavaScript's `TextEncoder` writes
U+FFFD and Java's `String.getBytes` a question mark, gives the octets of another text, so a reader
that reads a case's `input` as its UTF-8 octets asks no such read of such an input.

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one. A port's index that falls
outside the text, or inside a character, fails the case; the reader takes for no index only the
port's sign of none, below.

A refusal's index has one rule, in every port. It counts from the start of the text, and not from
the start of a range of it that is read or written: of a read and of a write of a text, the text is
the caller's own. A refusal whose reason names no place carries no index: a port gives -1 where its
index is an integer that cannot be absent, as in Java and Go, and an absent index otherwise, as
`undefined` and `None`. A caller passes it through unchanged and reads no character by it. A write
of a text is refused as the read of that text, with the read's index. A write of a value refused for
a reason a read gives is refused as the read of the text the write would have made: the same reason,
and the same index, into that text. A case states no index for a writer's reason; a port's refusal
for one carries an index only where the hub's README says what it names, into the value the write
was given and counted as every index is, and no index otherwise. The index a caller's refusal is
handed counts from the start of the text it is handed with: where a write of a range hands it the
range's text, the index is into that text, and the library's own refusal, which carries the caller's
whole text, counts from that text's start. A case states the index of a read and of a write of a
text; it states none of a write of a value, since it states no text the write would have made, and
the reader compares none there, so that a port's own tests hold it.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

A refusal for a length holds its `count` in the unit of the length it bounds, but as the next
paragraph says of a length of two units. Of a read, it is the code points of the text read, counted
as above, or the value's own unit where this README says the option counts the value. Of a write, it
is the same count of the text the write would have written, or of the value where the option counts
the value. The bound the count was held to is no key of a case (Judging a case, A refusal's
figures).

A length this README says counts the text in one read and the value in another, as a `max_length`
that holds a text's code points and, of a read that makes a value of more digits than its text, the
value's digits written out, is a length of two units. A refusal for one holds its `count` where the
text itself breaks the bound: the text's code points. Where the text is within the bound and the
value written out broke it, the refusal holds no `count`: the case states none, a port's refusal
carries none, which is the absent figure of its language, and a reader holds that it is absent. A
write of a text refuses as the read does. A write's refusal of a value for such a length always
holds one: the code points of the text it would have written. For an accepted text, a text written
and a write, a length of two units is a length on the text. A read whose text breaks the bound is
refused for a constraint on the text, and is not read again. A read whose text is within the bound
is refused for a constraint on the value, which broke it: it is read again and written again
(Judging a case, Refused, with a constraint), the length left out holding its default, or the figure
this README gives the read again, and not its ceiling, and the write's refusal is taken by its
constraint and a count that breaks the case's bound, since the case states none.

## Judging a case

A case with no `options` is asked of every read and every write the port has for the format: its
plain ones, and those of a parser made with no option. A case with `options` is asked of the
parser made with them alone. A parser is what a port makes from options to read the format, and to
write it where the format writes; in a port that has formats, it is the format made from them. The
questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
port's name for each:

- a read that raises a refusal;
- a read that answers nothing where it refuses, an absent value;
- a read that answers whether the text is of the format;
- a read of octets;
- a read of a range of a larger text, where both a refusal's index and an accepted read's end
  count from the larger text's start;
- the making of a parser from options;
- the judgement of a value by the options, which answers the option or rule it breaks, or none;
- why and where a text is refused, answered without raising;
- a write of a value, of each host type the port writes for the format, into a text and, where the
  port writes octets, into octets;
- a write by parts;
- a write of a text, which writes the text as given;
- the check of a write, which answers whether a value, its parts or a text would be written.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a question
declares nothing for it and skips no case: it may have no read of a range, no refusal answered
without raising, no write by parts, no write of a text, or no check of a write. A port that has
the question but cannot ask a case of it declares a capability (below): one whose write takes no
options declares `write_options`, and skips each `value` that holds an option this README's list
of the writer's options does not. The reader holds each answer to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states none.
  The refusal answered without raising gives the same. Every other read refuses. A port that gives
  the format no raising read, only a boolean or an absent value, is held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule and carrying the case's `count` where it holds one, and no count where the
  case holds none, of a length of two units, and the refusal answered without raising gives the
  same. Every other read refuses. The judgement of the value names the same too. To have the value,
  the reader reads the text again with the case's options, leaving out each that names a constraint
  on the value. One that names a constraint on the text stays, and so does one that says how a text
  is read. The reader then asks the judgement of that value by all the case's options, and writes
  that value through every write of the parser made with them all, and of no other: no bound is
  lifted for the write again, as a spelling out of bounds lifts one, and nothing it refuses is read
  back. Each write refuses as the rule of
  a write (below) says, in the read's order: the reader takes the case's constraint, with the case's
  `count` where it holds one, and of a length of two units the case holds no count for, with a count
  that breaks the case's bound, or a refusal for a length that the case sets, which the text the
  write would write breaks, and nothing else. For such a length it compares no `count`, since the
  case states no text written. A hub writes no case refused for a constraint on the value read whose
  value, written again under all the case's options, has a text that breaks a length held by its
  default, which the case does not set. Where a format has such a value, the hub states that write
  as a `value` case of its own, refused for that length with its `count`. The hub's checker cannot
  see such a case, since a refused read states no value: the hub's generator holds it. A length this
  README says counts the value is a constraint on the value as any other: its value is read again
  and written again, and the write's `count`, of the same value, is the case's. The reader asks
  neither where the constraint is on the text, as a length that counts the text is, since no value
  is judged and a write chooses its own spelling, nor where no read of the port gives the value, as
  where each holds the rule that is broken, or where the text, read without the constraint, is
  refused. Where a constraint left out is itself a length, its default holds in the read again, as
  for any option the case does not set, and not its ceiling; where this README says the read again
  sets it to a figure of its own, as the format's greatest length, the reader reads again so.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for the
  format; the judgement of it by the case's options names nothing. Where the case holds `written`,
  every write of the parser the case is asked of, given the value read, writes exactly that text,
  but where the case is a spelling out of bounds (below). Wherever a reader asks a parser to write
  `written`, here and in a spelling out of bounds, it asks that same parser to read `written`, and
  holds the value it reads to the value the case's read gave, as the rule of a write says: the same
  value. The equality is of the values, as this README states them. Where `accepted` states a form
  and not only a value, as of a part not written or a magnitude as written, the read back is held to
  what this README says a read back of the form gives, and not to the form: a hub whose `accepted`
  is a form states that in its README. A `value` case is no part of this: its write may round. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it
  through every write of the parser the case is asked of: each writes exactly `written`, or each
  refuses as `refused` states. A refusal with a reason gives that reason; one with a constraint
  names it, with the case's `count` where it holds one. A write's refusal for a reason of a read
  names the index that read gives, into the text the write would have written (Indexes and
  lengths); a case names none, and the reader compares none.

**The rule of a write.** A write of a value appends a text that the same parser reads back as the
same value. It judges the value as that read would judge the text it would write, in the read's
order, a length first, once no writer's reason refuses it: it refuses where that read would refuse
the text, with the refusal the read would give, and it refuses a value the format cannot spell, for
a writer's reason (below). A writer's reason is judged first, before the lengths and every option: a
value the form cannot spell has no text to judge, and a value past the library's range is refused
for it whatever its text's length. So where a value read is refused for a `max`, and the text its
write would write is shorter than the case's `min_length`, the write is refused for `min_length`. A
write past a bound on a run of digits is refused for the reason `## The bounds of a run of digits`
gives, with the read's kind (The kind of a write's refusal), and no index is compared. Its one
exception is a spelling out of bounds. The cases state the rule, and the reader holds it by them and
by the questions below.

**The kind of a write's refusal.** A writer's reason, a row of `## The writer's reasons`, is given
with the port's refusal for a value it cannot write, whose name the hub's `docs/surface.md` gives,
whether a read has a reason of that name or not. A reason of a read that is no row of that table is
given with the port's syntax refusal, of that reason, or with its limit refusal where this README
lists the reason as a limit (A limit). A constraint is given with the port's constraint refusal,
naming it, or with its limit refusal where this README lists it as a limit. No index of a write's
refusal is compared. A write that refuses with another kind than this, or with another reason or
constraint, fails the case, and so does one that refuses where the case states `written`, or writes
where it states a refusal. A port that declares `write_reasons` is held to the verdict alone.

**A spelling out of bounds.** A case may hold a bound that judges a text's spelling, a length, a run
of digits or a text's exact value, by setting it or, but for a text's exact value, by its default,
which the text read keeps and `written` breaks: a duration read from `P1D` under a `max_length` of 3
is written `PT24H`. Then the write of the value read is refused for that bound. For a length, it is
refused with the constraint the bound is named for, and the code points of `written` as its `count`.
For a run of digits, it is refused with the reason this README gives the bound, and no index is
compared. For a text's exact value, it is refused with the constraint the bound is named for, and no
count, where the suite states it so (below). This README names each option of a format that bounds a
run of digits, and the reason a run out of bounds gives, under the heading
`## The bounds of a run of digits`, outside this contract, in a table of `Option`, `Of` and
`Reason`: the option in backquotes, the formats, each in backquotes, and the reason, a reason of a
read, in backquotes. The hub's checker holds the table and the bounds its `check.py` names to each
other. A hub whose formats bound no run of digits has no such section.

The parser that writes `written` is made with the case's options, each bound that `written` breaks
lifted: a `max_length` on the text, which the case sets or which holds by its default, to the
format's ceiling (A limit), since no parser of the format is made with more, and any other bound
that the case sets, a `min_length`, a `length`, a bound on a run of digits or of a text's exact
value, left out. It writes exactly `written`, and reads `written` back as the value read (Accepted).
Where `written` is longer than the ceiling, no parser can be made that reads it; where this README
states no ceiling for the case's options, as where each row of the format in the table of ceilings
names a `with` option the case does not set, the case has no figure to lift `max_length` to; and
where it breaks a bound but `max_length` that holds by its default, the case states no figure to
lift the default to: then the reader asks the refused write alone, and no parser is asked to write
`written` or to read it back. A length that this README says counts the value judges no spelling,
and is no part of this exception: the value read is the value written. The ceiling is this
exception's alone: the read again of a value refused for a constraint, and its write again, take
none (Refused, with a constraint).

A bound may judge a text's exact value where the value read is rounded, as a step does: a text that
is a multiple of the step may be read as a value whose own text is not. This README names each such
option of a format under the heading `## The bounds of a text's exact value`, outside this contract,
in a table of `Option` and `Of`: the option in backquotes, and the formats, each in backquotes. Such
a bound has no default. The hub's checker holds the table and the bounds its `check.py` names to
each other, and faults such a bound that has a default. For an accepted case that sets such a bound
and holds `written`, the parser made with the case's options but that one writes exactly `written`,
and reads it back as the value read (Accepted), and the write under the case's options follows the
rule of a write: it refuses as the read of `written` under those options refuses. The suite states
that read. Where the write is refused, it holds a case of the same format and options whose `input`
is that `written`, and whose `refused` is that bound alone. A reader looks for it by its format, its
options and its text among the cases refused for that bound: the accepted case itself, whose
`written` may be its `input`, is none, and nor is a case of another format or of other options.
Where there is one so refused, the reader expects the write of the value read refused for that
constraint, and compares no count; where there is none, the write writes `written`. A reader
computes no step. Where the hub gives its own `write`, the hub's checker holds that each accepted
case whose value it refuses for such a bound has that case.

**A write of a text.** For every case with `input`, a port that has a write of a text asks it of the
parser the case is asked of. Where the case is accepted, the write appends the input exactly as
given: not `accepted`, and not `written`. Where it is refused, the write refuses as the read does,
with the same reason and index, or the same constraint and `count`, and no count where the case
holds none. A case with `octets` asks no write of a text. A write of a range of a larger text counts
a refusal's index from the larger text's start, as a read of a range does; a caller's refusal handed
the range's text alone is handed the index into that text (Indexes and lengths). Which of this
README's formats a port's write of a text answers for is the hub's `docs/surface.md`'s to say. A
format whose value holds its text as given may be written by this write alone: where this README
says so of the format, and not of each case, no case of the format holds `written` or `value`, and a
port's write of its value is asked as the write of that text.

The suite asks a write of a value only of a value a read gives or a `value` case states. A hub
states, for each constraint of a format that writes a value, that a write of a value can break, at
least one `value` case refused for it, and the hub's checker holds it, so that a write that skips a
judgement of its format fails. The write again of a value refused for a constraint on the value
reaches such a write too. A write that skips a judgement only on a path that no case reaches passes
still, and a port's own tests hold it. This README lists each constraint of a format that writes a
value that no write of a value can break, and why, under the heading
`## The constraints no write breaks`, outside this contract, in a table of `Constraint`, `Of` and a
last cell that says why: the constraint in backquotes, and the formats, each in backquotes. No
`value` case is refused for one, and the hub's checker holds both. A README with none has no such
section.

**A write by parts.** Which parts a write takes, and in which types, is each port's own, as a
read's value function is, and no case states them. A port that has a write by parts asks it of
every case whose value its parts can be made from, a `value` or the value read, and holds it to the
case's answer. Parts that make no value, as a month of 13, are the port's own to refuse.

**One answer.** A refused write writes nothing: the text it appends to holds what it held before,
and a destination of octets the octets it held. Every write a port asks of a case gives the case's
one answer, through a host type, its parts, a destination of octets and the write of a text alike,
and the check of a write answers true exactly where the write succeeds.

**A host type that holds less than the value.** A write of a host type that holds less than the
value, as an instant holds no offset, is asked only of the values that type holds exactly, and of
each of those it gives the case's one answer. A value the type cannot hold exactly is no question of
that write: the reader asks it of the port's other writes. A read into such a type is held to the
part of `accepted` that the type holds. What the type loses, and how a caller keeps it, is in the
hub's `docs/differences.md`, as this README says for the format.

**A reader's own tests.** A port's reader proves each comparison it makes, by its own tests and
not by the suite. For each kind of answer it compares, a test gives it a planted answer of that
kind, wrong, in place of the port's, and the reader fails it: the verdict, the reason, the index,
the constraint, the kind of the refusal, the count, the bound where the port's refusal carries
one, the value read, the text written, the check of a write, and a refused write that appends to
its sink. A comparison that no planted answer fails compares nothing. The tests show, too:

- the name a reader records for each question is taken from the call it makes, and the names are
  held to the format's public surface both ways, by reflection, or where a language has none, by
  reading the source or the documentation's data in a test;
- each case is held to the set of entry points its shape must be asked through, and the suite to a
  tally of them;
- each entry point answering wrongly alone fails the reader;
- a ranged entry point is asked inside a larger text, with text on either side, and planted reading
  from the larger text's start and to its end, under each host type it is asked of;
- a caller's refusal, given where the port takes one, is proved to be the one that refuses;
- the end a write into octets answers is planted wrong, and fails the reader;
- a sink that holds text before an accepted write keeps it, and a write that clears it first fails
  the reader;
- every loop of the reader, and of the port's own tests, that advances by an answer of the library
  ends whatever the library answers, and a test plants each answer that would keep it going: a start
  before the last end, an end not past its start, and an end past the range. A fault of the library
  fails a case by name, and does not hang the run or exhaust its memory;
- the case a reader takes as the partner of a bound of a text's exact value is one refused for that
  bound: an accepted case whose `written` is its `input` is not taken for its own partner, and a
  case of another format or of other options is not taken;
- this README's sections are checked inside the entry point that every test uses.

**A writer's reason** is a reason this README lists under the heading `## The writer's reasons`, and
nothing else makes one. The hub lists there each reason a write gives for a value that no read of
the format gives: a year past 9999 where the form has four digits, a lone surrogate in a token. A
name is a writer's reason and a reason of a read only where it is the same fault in both, as a
magnitude past the library's range is, and it then takes a row, and a write gives it as a writer's
reason (The kind of a write's refusal). A reason of a read that a write gives for a value some read
gives, as a digit the case's options bound, takes none. The list is outside this contract and apart
from the reasons of a read, in a table of `Reason`, `Of` and `What is wrong`: the reason in
backquotes, then the formats it is of, each in backquotes. A hub whose formats have none says
`No format of this library has a writer's reason.` in its place. A case refused for a writer's
reason states no index (Indexes and lengths). Each that a case states is a capability of its own
name (Capabilities), and a reason of a read that is no writer's reason is none. The hub's checker
holds the table to the suite: each reason is a writer's reason of each format its row names, a
`value` of each is refused for it, but where its row says no case (below), and each writer's reason
of a format has a row. A reason a port's write gives only for a host value that no value of this
README's shape can state, as an offset with seconds where the shape holds minutes, is no writer's
reason of the suite and has no row: the hub's `docs/differences.md` names it, and the port's own
tests hold it. A value the shape can state is no
such value, however rare: its reason takes a row and a case.

A reason whose value no file of the suite can hold, as a value of more octets than a file is let be,
has a row whose last cell begins `no case:`, with the colon, and then says why. No case states it,
it marks no capability, and no port declares it; the hub's checker holds that no `value` is refused
for it. Each port's own tests hold it, as the hub's `docs/adding-a-port.md` says: the greatest value
written, the next refused for the reason, and the refusal holding nothing of the value. The checker
cannot tell a value no file can hold from a case no one has written. The mark is for the first
alone.

**A refusal's figures** are stated by rule, and only a length's count by a key. A length's bound is
the option the constraint names, as the case sets it or by the default this README states. A limit's
bound is the figure of this README's list of limits (A limit). A bound on the value is the option as
the case sets it, and so is a figure this README states of an option, as an integer's width. A
reader holds a port's count and its bound to these where the port's refusal carries them. Every
library's own refusal for a length carries its count beside its bound, so every port's refusal
carries the count, but a refusal for a length of two units that the value written out broke and the
text did not, which carries the absent figure; a port whose refusal does not carry it yet declares
`count` (Capabilities). The hub's checker holds a count to break its bound, and, where the length
counts the text, to be the code points of the case's text. Of a length of two units it holds a
read's refusal to hold the text's code points where the text breaks the bound and no count where the
text is within it, and a write's to hold a count that breaks the bound. It cannot count the value's
own unit, an identifier after its form or the octets an encoded text decodes to, nor the text a
refused write would have written, nor a run of digits. It cannot judge a `value` by a bound on the
value, set or by default. A hub's `check.py` may give a format its own means of a write, `write`,
and the checker then holds every `value` case of the format to it, both ways: whether it is written
or refused, the reason or the constraint, the text and the count. Without one, a `value` written
past a bound on the value, as a count of seconds past its default `max`, passes it. What else the
checker cannot see, the hub's own `check.py` holds where it can.

What a refusal carries, by this contract, is its reason and its index, or no index where the
reason names no place (Indexes and lengths); or its constraint, and a length's count. A port's own
refusal may also carry three things more that its format hands a caller's refusal beside the text
and its range: the format's form, a host's reason, and a UUID's variant and version bits. It may
carry nothing more of what a caller's refusal is handed, and no case states the three. A refusal
holds nothing of the input, in every port, and is safe to log. Its message states the reason, the
index, counted from the start of the text, and a length or a count. No message, field or cause holds
a character or an octet of the input, quoted or otherwise: no field returns the text, and no
refusal keeps a host's error as its cause. An argument the caller gave, a limit, an index or a code
point, is outside the rule, and so are the three. None of them is a character or an octet of the
input. A UUID's version is four bits of the value and its variant up to three: they are facts of
the value the constraint judged, and the rule against holding the input is of its characters and
octets. A caller that shows its text quotes it itself, with ltr8-unicode-units' quotation. The
words of a message are each port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask, or a part of an answer some cases state, that a port may
be unable to give. A case's content marks each capability it asks, and there are six kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason, one of its
  format's writer's reasons, a reason of a read too or not. A port whose value cannot hold what the
  writer refuses for that reason lacks it. A `value` refused for a reason of a read that is no
  writer's reason marks none.
- `write_options`: a `value` case holding an option that this README's list of the writer's
  options does not hold for its format. The list is under the heading `## The writer's options`,
  outside this contract, in a table of `Option` and `Of`: the option in backquotes, then the
  formats whose every port's write takes it, each in backquotes. It holds only options this README
  listed as a writer's at version 2. A hub with none says
  `No option of this library is a writer's.` in its place. The hub's checker holds the list and
  the writer's options its `check.py` names to each other. A port whose write takes no options
  lacks `write_options`.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.
- a capability of an answer: `write_reasons`, which a `value` case that is refused marks, and
  `count`, which a refusal holding `count` marks. A port lacks `write_reasons` whose write's
  refusal carries no reason or constraint as data, and `count` whose refusal for a length carries
  no count. A read's refusal for a length of two units that holds no count marks nothing.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. The two capabilities of an answer have their rows in every README, at 0 where
no case marks one. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other, but a capability of an answer skips no case: a
reader whose port declares `write_reasons` holds every refused write, of a case or asked by a rule
above, to the verdict alone, and one whose port declares `count` compares no count. A port may
declare a capability of an answer whatever the suite marks, since the rules above ask refused
writes and counts of cases that mark neither. A declaration of any other capability that marks no
case of the suite fails the reader, and so does a skip that no declaration marks. No other case is
skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default. A row's
  first cell names its formats, each in backquotes, and may go on with `with` and one or more
  options, each in backquotes, each an option of each of its formats: its default and its ceiling
  are then a case's only where the case sets each of those options, to other than `false`.
- A limit is a refusal of a read: its remedy is another reader. A writer's reason that is no
  reason of a read is no limit, and a row of one is a fault. A write refused for a limit's
  constraint, or for a limit's reason that is no writer's reason, gives the port's limit refusal,
  as its read does. A write that meets what a read calls a limit, where its name is a writer's
  reason of the format, gives it as a writer's reason (The kind of a write's refusal).
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key. A
  limit's bound is the figure the list states. A refusal for a `max_length` at its ceiling holds
  its `count` as every refusal for a length does.
- A `max_length` past its ceiling builds no parser: a case that sets one holds no `input`, `octets`
  or `value`, and is refused its options. So no parser reads a text longer than the ceiling of a
  `max_length` on the text, and none writes one: a case states of such a text a refusal alone, of a
  read, of a write of a value, or of the write of the value read where its `written` is past the
  ceiling (Judging a case, A spelling out of bounds).
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a text of each format is refused with it; each ceiling is eight times its
  default, and each option a row names after `with` is one of its formats; each format with a
  `max_length` has a row, whose default the hub's `check.py` names; and a case that sets a
  `max_length` past its ceiling holds no subject.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. A hub with no such choice has no such section. Every other
answer is the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the README: no line stating the version, or a version the reader does not read;
- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none where a text is, an `octets` that is no lower-case base16;
- a format, an option, a reason or a constraint this README does not list for the format; a writer's
  reason that is no reason of a read of the format, beside `input` or `octets`;
- a `count` beside a refusal that is not for a length, or a refusal for a length without one, but
  a read's of a length of two units that the text is within, where a `count` is the fault;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each capability of an answer it declares, each
fault with its file, and, for each case that failed, its id and what differed: the expected and
the actual verdict, reason, index, constraint, count, value or text, and the entry point that
answered so, a write among them. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## The formats

Each format asks one question of a text, of octets read as UTF-8, or of a code point, and answers
it. None writes a value as text: no case holds `value` or `written` (A format that writes nothing,
below). A format is named for the question it asks, never for a port's class or method;
[`../../docs/surface.md`](../../docs/surface.md) gives each port's names.

| Format | The question | Reads | `accepted` |
|---|---|---|---|
| `code-points` | How many code points are in a text, or in the text octets decode to | a text, and octets | an integer |
| `utf16-units` | How many UTF-16 units are in the text octets decode to | octets alone | an integer |
| `utf8-octets` | How many octets are in a text's UTF-8 | a text alone | an integer |
| `code-points-more-than` | Whether a text, or the text octets decode to, holds more than `max` code points | a text, and octets | `true` or `false` |
| `code-points-fewer-than` | Whether a text, or the text octets decode to, holds fewer than `min` code points | a text, and octets | `true` or `false` |
| `utf8-octets-more-than` | Whether a text's UTF-8 is more than `max` octets | a text alone | `true` or `false` |
| `utf8-octets-fewer-than` | Whether a text's UTF-8 is fewer than `min` octets | a text alone | `true` or `false` |
| `first-lone-surrogate` | Where a text's first lone surrogate is, if it holds one | a text alone | `{"index": N}`, or `{}` where it holds none |
| `utf8-text` | Whether octets are UTF-8, and the text they encode | octets alone | the text; or refused, with a reason and an index |
| `utf8-maximal-subpart` | How many octets are in the maximal subpart of the first sequence that is not UTF-8 | octets alone | an integer from 1 to 3, or 0 where the octets are UTF-8 |
| `quotation` | The quotation a message gives a text, or octets, that was refused | a text, and octets | the quotation, a text |
| `utf16-index-of-code-point` | The UTF-16 index of the code point of a text at `index`, or of its end | a text alone | an integer; or refused |
| `code-point-index-of-utf16` | The code-point index of the UTF-16 unit of a text at `index`, or of its end | a text alone | an integer; or refused |
| `octet-index-of-code-point` | The octet index of the first octet of the code point at `index` of the text octets decode to, or of their end | octets alone | an integer; or refused |
| `code-point-index-of-octet` | The code-point index of the octet at `index` of octets, in the text they decode to, or of their end | octets alone | an integer; or refused |
| `code-point-name` | The name of the code point `code_point`: `U+` and at least four upper-case hexadecimal digits | no text: the option alone | the name, a text; or refused |
| `code-point-at` | The code point of a text at the UTF-16 index `index` | a text alone | an integer, the code point; or refused |
| `code-point-before` | The code point of a text that ends just before the UTF-16 index `index` | a text alone | an integer, the code point; or refused |
| `next-code-point-index` | The UTF-16 index just after the code point of a text at `index` | a text alone | an integer; or refused |
| `previous-code-point-index` | The UTF-16 index at which the code point of a text that ends just before `index` starts | a text alone | an integer; or refused |
| `escape` | The text a quotation writes of a text, or octets, between its quotes, with no bound | a text, and octets | the escaped text |

The four bounds answer whether: `accepted` is `true` or `false`, and no case of theirs refuses.
`utf8-text` refuses octets that are not UTF-8, the four index formats an index outside the text,
the four steps an index they cannot read from, and `code-point-name` a value that is no code point.
No other format refuses.

### A format that writes nothing

What the contract says of a write, a write under options, a write's refusal and its order, a
writer's reason, a spelling out of bounds, the write of a text, a value written again, a write by
parts and the check of a write, asks nothing of this suite: no format of this library writes a
value as text, and no port has a write of one. `quotation`, `escape` and `code-point-name` each
answer a text, but as a read answers, in `accepted`: `quotation` and `escape` of a text or of
octets, under no option, and `code-point-name` of the empty text, under its option `code_point`.
None of the three refuses for a length or for a constraint, and none takes an option that bounds
what it answers: the 40 code points of a quotation are where it stops quoting, and nothing is
refused past them. So the suite states each of them as a read, as it did at version 2.

### Texts and octets

- **A format that reads a text and octets** is asked of an `input` as a text, and again as the
  input's UTF-8 octets, unless the input holds a lone surrogate, which has no octets (the
  contract's Text values). It is asked of an `octets` case as octets alone.
- **A format that reads octets alone** is asked of an `input` as the input's UTF-8 octets. No input
  of such a format holds a lone surrogate, and the checker holds that.
- **A format that reads a text alone** has no `octets` case.
- **`code-point-name` reads no text**: it names the code point its option `code_point` states. The
  contract gives every case it answers a subject, so each case of it holds the empty text as its
  `input`, which a reader passes to no read; the checker holds that.
- **Octets that are UTF-8 are written as the text they encode**, in `input`, as the contract
  requires, and `octets` holds only octets that are not. So every `octets` case of `utf8-text` is
  refused, and every `input` case is accepted with its input as the text.

### UTF-8

Octets are UTF-8 as RFC 3629 defines it, judged as the Unicode Standard judges them in Table 3-7,
Well-Formed UTF-8 Byte Sequences (section 3.9): one octet at a time, from the left, each against
the range the table gives it in its place.

| Code points | First octet | Second | Third | Fourth |
|---|---|---|---|---|
| U+0000 to U+007F | 00 to 7F | | | |
| U+0080 to U+07FF | C2 to DF | 80 to BF | | |
| U+0800 to U+0FFF | E0 | A0 to BF | 80 to BF | |
| U+1000 to U+CFFF | E1 to EC | 80 to BF | 80 to BF | |
| U+D000 to U+D7FF | ED | 80 to 9F | 80 to BF | |
| U+E000 to U+FFFF | EE to EF | 80 to BF | 80 to BF | |
| U+10000 to U+3FFFF | F0 | 90 to BF | 80 to BF | 80 to BF |
| U+40000 to U+FFFFF | F1 to F3 | 80 to BF | 80 to BF | 80 to BF |
| U+100000 to U+10FFFF | F4 | 80 to 8F | 80 to BF | 80 to BF |

So an overlong form, an encoded surrogate and a value past U+10FFFF are each refused for the first
octet the table refuses, and are never decoded first: `C0 AF` and `F5 80 80 80` for their first
octet (`INVALID_START`), `E0 80 AF`, `ED A0 80` and `F4 90 80 80` for their second
(`INVALID_CONTINUATION`). Either way the index is the sequence's first octet.

A **maximal subpart** is section 3.9's: where no well-formed sequence begins, the longest run of
octets from there that begins one, a prefix of a sequence the table admits, or the first octet
alone where none does. `E2 82 41` is the subpart `E2 82` and then `A`. `ED A0 80` is three subparts
of one octet each, since the table admits no `A0` after `ED`, and `F0 80 80 80` four.

- **`code-points` and the code-point bounds** count each well-formed sequence of octets one, and
  each maximal subpart one: the code points of the text a decoder makes that writes one U+FFFD for
  each subpart, as section 3.9's "U+FFFD Substitution of Maximal Subparts" describes and the WHATWG
  Encoding Standard's UTF-8 decoder, Python's and Rust's do.
- **`utf16-units`** counts that text's UTF-16 units: two for a sequence of four octets, and one for
  each other sequence and each subpart.
- **`utf8-text`** refuses octets that are not UTF-8 at the first octet of the first sequence the
  table refuses, for the reason below. Where the octets are UTF-8, `accepted` is the text they
  encode, a U+FEFF that begins them kept.
- **`utf8-maximal-subpart`** answers the length of that sequence's maximal subpart, the length
  that `utf8-text`'s refusal does not state (below). A caller that reads on from the refusal's
  index plus that length skips exactly the octets section 3.9 replaces with one U+FFFD.
- **`quotation`** quotes octets as the text above, each subpart one U+FFFD.

### The length of a refusal

The contract's refusal for a reason holds the reason and an index and nothing else, and a reader
holds a port's refusal to exactly those. Its `count` is of a refusal for a length alone, and no case
of this library is refused for one (The options). The length of the maximal subpart refused, which
each port's refusal carries beside its reason and index, is no such count. It is asked by a format
of its own: `utf8-maximal-subpart`, whose value is that length, 0 where the octets are UTF-8. A port
answers it from the refusal of its raising read, or of its refusal answered without raising. It is
an integer answered for every input, so no reader misreads it, and the contract needs no key for it;
the reason and the index are stated once, by `utf8-text`. Every case of `utf8-text` that refuses has
a case of `utf8-maximal-subpart` of the same octets, whose id differs only in the format:
`table-3-7.e0.utf8-text.4` and `table-3-7.e0.utf8-maximal-subpart.4`. The checker holds that.

### Counting a text

- **A text is code points** (the contract's Text values), and a lone surrogate is one of them:
  `code-points` counts it one, as the code-point bounds do.
- **`utf8-octets`** counts each code point's UTF-8: one octet below U+0080, two below U+0800,
  three below U+10000, and four from there. A lone surrogate, which no UTF-8 encodes, counts three:
  the octets of the U+FFFD an encoder writes in its place, and the contract's count for an option
  that bounds a text. The count is the library's choice, and the `choice-lone-surrogate-octets`
  family holds every case that rests on it. A caller whose count must agree with what it writes
  refuses a lone surrogate first, with `first-lone-surrogate`.
- **`first-lone-surrogate`** answers the index of the first code point from U+D800 to U+DFFF in the
  text: in a string held in UTF-16, a surrogate that is half of a pair is no code point of it. A
  Python `str` holds code points, so a high surrogate followed by a low one is two lone surrogates
  there (Where the ports differ on purpose). The index counts code points, as the contract's indexes
  do, and a port converts its own, UTF-16 units in Java and JavaScript, as it converts a refusal's.
  A reader whose `pos` counts code points finds the absolute UTF-16 index of a code point as the sum
  of the UTF-16 units of the text before `pos` and of the code points from `pos` to it, a code point
  of U+10000 and over counting two units. `{}` says the text holds none, which a port says in its
  own idiom: -1 in Java and TypeScript. A port whose string cannot hold a lone surrogate, as Go's
  and Rust's, has no such read, and declares `first_lone_surrogate` (The capabilities).
- **A Go `string` that is no UTF-8** is outside the case format, which holds only texts, and the
  suite asks no case of it. By the owner's decision of 2026-12-15, a Go port answers
  `utf8-octets` of it with its length in octets, `len(s)`, and the UTF-16 formats (`utf16-units`
  and the indexes) as the text that a decoder writing one U+FFFD for each maximal subpart makes:
  each subpart is one code point and one UTF-16 unit.

### The bounds

`code-points-more-than` answers whether the count `code-points` gives is more than its option
`max`, and `code-points-fewer-than` whether it is fewer than `min`; `utf8-octets-more-than` and
`utf8-octets-fewer-than` answer the same of the count `utf8-octets` gives. Each is asked at every
limit about the count, and at the limits a port can answer from the length of its input alone,
reading nothing: a text of n UTF-16 units holds n/2 to n code points and n to 3n UTF-8 octets, and
n octets decode to n/4 to n code points. The extremes, 2^31 - 1, 2^31, 2^32 and 2^53 - 1, are for
a port whose arithmetic on a limit could overflow.

A limit below zero is answered as arithmetic answers it: every count is more than it, and none is
fewer. That a port takes such a limit at all is the library's choice, and the
`choice-negative-limit` family holds every case that rests on it. A port whose limit holds no
value below 0, as Rust's `usize`, declares `negative_options` (The capabilities), which marks a
negative index and code point too.

### The quotation

`quotation` answers the text a message quotes a refused text in: `"`, the first 40 code points of
the text, each escaped or written as itself, `...` where more follow, and `"`. Of octets, it is the
quotation of the text they decode to, each maximal subpart one U+FFFD, which is written as itself
and counts one toward the 40.

An escape is `\u` and four upper-case hexadecimal digits for a code point up to U+FFFF, and `\u{`,
its upper-case hexadecimal digits with no leading zero, and `}` for one beyond. The code points
escaped are a set that is frozen:

| Escaped | What they are |
|---|---|
| U+0000 to U+001F, U+007F to U+009F | the controls, General_Category Cc |
| U+0022 `"` and U+005C `\` | so that the quotation reads back as one |
| U+2028 and U+2029 | the line and paragraph separators |
| U+D800 to U+DFFF | the surrogates, of which a quotation meets only lone ones |
| U+00AD, U+0600 to U+0605, U+061C, U+06DD, U+070F, U+0890 to U+0891, U+08E2, U+180E, U+200B to U+200F, U+202A to U+202E, U+2060 to U+2064, U+2066 to U+206F, U+FEFF, U+FFF9 to U+FFFB, U+110BD, U+110CD, U+13430 to U+1343F, U+1BCA0 to U+1BCA3, U+1D173 to U+1D17A, U+E0001, U+E0020 to U+E007F | the format characters, General_Category Cf as Unicode 16.0 assigns it: the bidirectional controls, the zero-width characters and the tags among them |
| U+034F, U+115F to U+1160, U+17B4 to U+17B5, U+180B to U+180D, U+180F, U+3164, U+FE00 to U+FE0F, U+FFA0 | the other invisible characters, default ignorable and not Cf: the combining grapheme joiner, the Hangul fillers, the Khmer inherent vowels and the variation selectors |
| U+2065, U+FFF0 to U+FFF8, U+E0000 to U+E0FFF | the ranges Unicode reserves for default ignorable code points, so that an invisible character it assigns there later is escaped already; the variation selectors from U+E0100 to U+E01EF fall within the last |

Every other code point is written as itself: U+FFFD, the noncharacters and every unassigned code
point outside the ranges above among them. The set covers every default ignorable code point of
Unicode 16.0 to 18.0, assigned or not, and does not change with Unicode: a port asks its runtime
nothing, so every runtime and port quotes a text alike, and an invisible character Unicode assigns
outside the reserved ranges is written as itself. The quotation is a contract between the ports at
one version, which these cases hold; a minor release may change it, and the cases with it. It is
the library's own, which no standard makes, and the `choice-quotation` family holds every case of
it.

### The escape

`escape` answers the text a quotation writes between its quotes, of the whole text: each code point
escaped or written as itself as The quotation says, by the same frozen set, with no `"` about it, no
bound and no `...`. Of octets, it is the escape of the text they decode to, each maximal subpart one
U+FFFD, written as itself. So the quotation of a text of 40 code points or fewer is `"`, its escape
and `"`. The escape is the library's own, as the quotation is, and the `choice-escape` family holds
every case of it.

### Indexes

An API's index is its host's own: UTF-16 units in Java and JavaScript, octets in Go and Rust, code
points in Python. What a person reads, a message or a diagnostic, states code points. Converting
between the two, both ways, is a question of this library; the four index formats ask it.

- **Each takes `index`** in the unit it names and answers in the other: the code point at that
  index, or the UTF-16 unit or octet a code point starts at. `accepted` is the answer, an integer
  in the unit the format answers in, and a reader converts no part of it: it is a value, not one of
  the contract's indexes.
- **The end of the text is an index**, both ways: its length in that unit.
- **An index inside a character answers that character's start**, the character the index falls
  in: between a surrogate pair's halves, the pair's code point; after the first octet of a UTF-8
  sequence or of a maximal subpart, that sequence's or subpart's. So an index within a fault that
  begins the text answers 0. The conversion mostly words a position for a person while a fault is
  reported, and the character the index falls in is the truthful answer there, where a refusal
  would replace the fault with another. Rounding down is the library's choice: some hosts' counts
  round up, as Java's `String.codePointCount(0, i)` does, naming the next character. The
  `choice-inside-character` family holds every case that rests on it.
  A reader compares a refusal's index by converting the case's index into its own unit,
  `utf16-index-of-code-point`'s direction, which is exact. The other direction rounds an index
  inside a character down, and would pass a library that reports one.
- **An index below 0 or past the end** is refused `OUT_OF_RANGE`, with no index.
- **A lone surrogate is one code point**, and one UTF-16 unit, as the contract's text values hold.
  `utf16-index-of-code-point` and `code-point-index-of-utf16` read such texts; the two octet formats
  never do, since such a text has no octets.
- **Octets that are not UTF-8 count each maximal subpart one code point**, as `code-points` counts
  them: `E2 82 41` is two code points, at octets 0 and 2, and `ED A0 80` three.
- **In a read of a range**, as Java's `(…, from, to, index)`, the unit index, UTF-16 or octets, is
  absolute and the code-point index counts from `from`: a reader asking a case of a range adds the
  range's start to the unit index, the option of `code-point-index-of-utf16` and
  `code-point-index-of-octet` and the answer of the other two, and leaves the code-point index as
  the case states it.

### A code point's name

`code-point-name` answers the name the Unicode Standard writes a code point by (Appendix A,
Notational Conventions): `U+` and its upper-case hexadecimal digits, with leading zeros to four and
none beyond, as `U+0041`, `U+1F600` and `U+10FFFF`. A surrogate is named as any other code point
is, `U+D800`. A `code_point` below 0 or past U+10FFFF is refused `OUT_OF_RANGE`, with no index.

### Stepping

A loop over a text's code points steps through its UTF-16 units, as Java's and JavaScript's
strings hold them. The four steps ask it. Each takes `index`, a UTF-16 index, and answers a code
point or a UTF-16 index, as the index formats answer one: a value, of which a reader converts no
part. A port whose string has no UTF-16 index, as Python's, Go's and Rust's, has no step, and
declares `utf16_steps` (The capabilities).

- **`code-point-at`** answers the code point at `index`: a high surrogate and the low surrogate
  after it, where that low surrogate is before the end, are one code point, and a surrogate that
  pairs with none is answered as itself. **`next-code-point-index`** answers `index` + 2 where a
  pair starts at `index`, and `index` + 1 otherwise.
- **`code-point-before`** answers the code point that ends just before `index`: a low surrogate and
  the high surrogate before it, where that high surrogate is at or after the start, are one code
  point. **`previous-code-point-index`** answers `index` - 2 where a pair ends just before `index`,
  and `index` - 1 otherwise.
- **Stepping reads from the index given, and is not the index conversion's rounding.** An index
  between a pair's halves reads the half it meets as itself: `code-point-at` answers the low
  surrogate and `next-code-point-index` `index` + 1, `code-point-before` the high surrogate and
  `previous-code-point-index` `index` - 1. Java's `Character.codePointAt` and `codePointBefore`
  answer so. The answer is the library's choice, and the `choice-step-inside-pair` family holds
  every case that rests on it.
- **An index a step cannot read from** is refused `OUT_OF_RANGE`, with no index: for
  `code-point-at` and `next-code-point-index` an index below 0, at the end or past it, and for the
  other two an index of 0 or below, or past the end.
- **A lone surrogate is one code point**, and one UTF-16 unit, as the contract's text values hold,
  and the steps read such texts.
- **In a read of a range**, as Java's `(…, index, to)` and `(…, from, index)`, `index` is absolute:
  a reader asking a case of a range adds the range's start to `index` and to the answer of
  `next-code-point-index` and `previous-code-point-index`, and leaves the code point the other two
  answer as the case states it. A pair is judged within the range: a high surrogate whose low half
  is at the range's end or past it, and a low surrogate whose high half is before the range's
  start, are each answered as themselves, so a case answers alike read whole and as a range.
  A range form takes only the end a step reads toward, `to` for `code-point-at` and
  `next-code-point-index` and `from` for the other two, so an index below 0 or past the case's
  text is still inside the larger text a range is cut from, and is no refusal there: a reader asks
  a range read only of a case whose `index` is from 0 to the text's end, and asks the rest whole.

## The reasons

`utf8-text` refuses for one of three reasons: which check of Table 3-7 the sequence fails first,
its octets read in order. The index formats, the steps and `code-point-name` refuse for one,
`OUT_OF_RANGE` (Indexes, Stepping, A code point's name).

| Reason | What is wrong | `index` |
|---|---|---|
| `INVALID_START` | the octet begins no sequence: 80 to BF, which only continue one, C0, C1, or F5 to FF | that octet |
| `INVALID_CONTINUATION` | an octet after the first is outside the range the table gives it there: not 80 to BF, or after E0, ED, F0 or F4 outside that octet's narrower range | the first octet of the sequence |
| `TRUNCATED` | the octets end inside a sequence whose octets so far the table admits | the first octet of the sequence |
| `OUT_OF_RANGE` | an index format's `index` is below 0 or past the end, a step's `index` is one it cannot read from, or `code_point` is below 0 or past U+10FFFF | none: the reason names no position |

The index of the first three is always of the sequence's first octet, whichever of its octets breaks
the rule. Their names are those of Python's three (`invalid start byte`, `invalid continuation
byte`, `unexpected end of data`), whose `start` is the index. Rust's `Utf8Error` tells `TRUNCATED`
alone apart, by an `error_len()` of `None`, and its `valid_up_to()` is the index: `80` and `E0 80`
each give `error_len() == Some(1)`. The octet at `valid_up_to()` tells the other two apart, C2 to F4
being `INVALID_CONTINUATION` and any other `INVALID_START`. Section 3.9 names none of them.

## What a refusal holds

A refusal holds nothing of the input, in every port: the contract's Judging a case states the rule.
`quotation` is this library's tool for a caller that shows its input, and no refusal uses it.

## The options

The option of a bound is the limit its question is asked of, that of an index format the index it
converts, that of a step the index it reads from, and that of `code-point-name` the code point it
names; none is a parser's. No option makes a parser that refuses, and no case refuses its options
or names a constraint. No case is refused for a limit. An index outside the text, and a value that
is no code point, are refused for the reason `OUT_OF_RANGE`, which is the question's answer and not
a rule the option breaks.

No format has a `min_length`, a `max_length` or a `length`, and none refuses a text for its length:
the bounds answer whether a count passes a limit, and refuse nothing. So no case is refused for a
length, and none holds `count`. The counts this library answers are values of its formats, each in
the unit The formats names for it: code points, UTF-8 octets or UTF-16 units.

| Option | Format | Counts | Where a case does not set it |
|---|---|---|---|
| `max` | `code-points-more-than` | code points | every case sets it |
| `min` | `code-points-fewer-than` | code points | every case sets it |
| `max` | `utf8-octets-more-than` | UTF-8 octets | every case sets it |
| `min` | `utf8-octets-fewer-than` | UTF-8 octets | every case sets it |
| `index` | `utf16-index-of-code-point` | code points | every case sets it |
| `index` | `code-point-index-of-utf16` | UTF-16 units | every case sets it |
| `index` | `octet-index-of-code-point` | code points | every case sets it |
| `index` | `code-point-index-of-octet` | octets | every case sets it |
| `index` | `code-point-at`, `code-point-before`, `next-code-point-index`, `previous-code-point-index` | UTF-16 units | every case sets it |
| `code_point` | `code-point-name` | nothing: it is a code point's value | every case sets it |

A limit is an integer from -(2^53 - 1) to 2^53 - 1. An index and a code point are each an integer
from -(2^31) to 2^31 - 1, so that a port whose index is a 32-bit integer, as Java's `int` is, takes
every case. Every case of the thirteen formats holds its option, and the checker holds that.

## The writer's reasons

No format of this library has a writer's reason.

No format writes a value as text (A format that writes nothing), so no write refuses a value, and
no case is a `value` refused for a reason. `write_reasons` marks none.

## The writer's options

No option of this library is a writer's.

The list holds only options this README listed as a writer's at version 2, when no format wrote,
and it listed none. No case is a `value` case, so none marks `write_options`.

## The capabilities

| Capability | Cases it marks | A port lacks it where |
|---|---:|---|
| `octets` | 4,539 | its reads take a string, and none takes octets |
| `lone_surrogates` | 2,342 | its string cannot hold a lone surrogate, or is octets |
| `utf16_steps` | 1,552 | its string's index is no UTF-16 unit's, so it has no step over one |
| `first_lone_surrogate` | 243 | its string cannot hold a lone surrogate, so it has none to find |
| `negative_options` | 229 | its limit, index or code point is of a type that holds no value below 0 |
| `write_reasons` | 0 | its write's refusal carries no reason or constraint as data |
| `count` | 0 | its refusal for a length carries no count |

A case that two declarations mark is counted under each, so a port's skips are not the column's
sum: a reader counts a skipped case once, under the first declaration that marks it.

`utf16-units`, `utf8-text`, `utf8-maximal-subpart`, `octet-index-of-code-point` and
`code-point-index-of-octet` read octets alone, so a port that lacked
octets could ask none of their cases, those of an `input` included, which the capability `octets`
does not mark. Every port of this library reads octets.

`write_reasons` and `count` are the contract's capabilities of an answer, which skip no case. No
case of this suite marks either: no case is a refused write, and none is refused for a length. No
port of this library has a write or a refusal for a length, so none has either to declare.

`utf16_steps`, `first_lone_surrogate` and `negative_options` are this hub's own. `utf16_steps` marks
every case of the four steps, `code-point-at`, `code-point-before`, `next-code-point-index` and
`previous-code-point-index`, whose `index` counts UTF-16 units, which a port whose index counts code
points or octets has no step over. `first_lone_surrogate` marks every case of
`first-lone-surrogate`, a text that holds no lone surrogate among them, which a port whose string
cannot hold one has no read of. `negative_options` marks every case with an option below 0, a
bound's limit, an `index` or a `code_point`, which a port whose type for each holds no value below 0
cannot ask.

Java and TypeScript declare none of these. Python declares `utf16_steps`, Go `lone_surrogates`,
`utf16_steps` and `first_lone_surrogate`, and Rust those three and `negative_options`;
[`../../docs/differences.md`](../../docs/differences.md) says why, and what each skips.

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`bounds`](bounds.json) | 1,050 | The four bounds at every limit from 0 to past the most a text's units allow, or at each edge of what they allow and either side, and at the extremes | this README, The bounds |
| [`choice-byte-order-mark`](choice-byte-order-mark.json) | 35 | Octets that begin with EF BB BF, decoded and counted with the U+FEFF kept, where RFC 3629 section 6 lets a decoder take it for a signature and strip it, as the WHATWG Encoding Standard's UTF-8 decode does | this README, UTF-8 |
| [`choice-escape`](choice-escape.json) | 280 | Escapes: each escaped range at its edges and either side, the reserved ranges, code points written as themselves, texts past 40 code points with no `...`, octets that are not UTF-8, the empty text, and texts and octets drawn at random | this README, The escape |
| [`choice-inside-character`](choice-inside-character.json) | 195 | An index inside a character, answered with the start of the character it falls in: between a surrogate pair's halves, at each octet within a sequence of two, three and four octets and within a maximal subpart, a fault that begins the octets among them, and within random texts and octets | this README, Indexes |
| [`choice-lone-surrogate-octets`](choice-lone-surrogate-octets.json) | 228 | Texts holding a lone surrogate counted in UTF-8 octets, each lone surrogate three, and bounded so | this README, Counting a text |
| [`choice-negative-limit`](choice-negative-limit.json) | 110 | The four bounds at limits below zero, -1 to -(2^53 - 1), of texts and octets | this README, The bounds |
| [`choice-quotation`](choice-quotation.json) | 306 | Quotations: each escaped range at its edges and either side, the reserved ranges, code points written as themselves, the form of an escape, the 40 code points and the `...`, octets that are not UTF-8, and texts drawn at random | this README, The quotation |
| [`choice-step-inside-pair`](choice-step-inside-pair.json) | 232 | Each step at an index between a surrogate pair's halves, which reads the half it meets as itself: pairs first, between and last, beside lone halves, and in random texts | this README, Stepping |
| [`code-point-names`](code-point-names.json) | 33 | Code points named: 0, each edge of a width, the surrogates' edges and U+10FFFF, and -1, past U+10FFFF and the extremes of a 32-bit integer, refused | Unicode Appendix A; this README, A code point's name |
| [`f5-ff`](f5-ff.json) | 276 | The octets F5 to FF after a character, before one, in runs, before continuation octets, and as the octets of a UTF-16 or UTF-32 byte order mark | Unicode section 3.9, Table 3-7 |
| [`lengths`](lengths.json) | 92 | Texts of characters of each width and at each edge of a width, counted in code points, UTF-8 octets and UTF-16 units | Unicode sections 3.9 and 3.4; RFC 3629 |
| [`lone-surrogates`](lone-surrogates.json) | 224 | Texts holding lone surrogates, high and low, alone, beside letters, pairs and each other: counted, found, and bounded in code points | Unicode sections 3.4 and 3.8; this README, Counting a text |
| [`octet-indexes`](octet-indexes.json) | 192 | The octet index of each code point of a text's UTF-8 and of octets that are not UTF-8, and the code point of each octet that starts one, the end among them: `ED A0 80`, `E2 82 41`, `F0 9F 98` and `C0 AF` alone, between characters and together, and `80`, `BF` and each of those four as the first character, at 0 | this README, Indexes; Unicode section 3.9 |
| [`out-of-range-indexes`](out-of-range-indexes.json) | 88 | Each index format at -1, one past the end, and -(2^31) and 2^31 - 1, of the empty text, texts of each width, a lone surrogate and octets that are not UTF-8 | this README, Indexes |
| [`out-of-range-steps`](out-of-range-steps.json) | 180 | Each step at each of -1, 0, the end, one past it and the extremes of a 32-bit index that it refuses: of the empty text, texts of each width, pairs first and last, and lone surrogates | this README, Stepping |
| [`overlong`](overlong.json) | 216 | Code points from U+0000 to U+FFFF written in more octets than UTF-8 gives them, alone, before a letter and after one | Table 3-7; RFC 3629 section 3 |
| [`past-last`](past-last.json) | 96 | Values past U+10FFFF in four octets and in the five and six of the first UTF-8, beside U+10FFFF | Table 3-7; RFC 3629 section 3 |
| [`positions`](positions.json) | 380 | Octets that are not UTF-8 after characters of each width, so that the index counts octets, and more than one fault, refused at the first | Table 3-7; this README, The reasons |
| [`replacement-character`](replacement-character.json) | 100 | Octets that encode U+FFFD itself, which are UTF-8: alone, beside U+FFFC, U+FFFE and U+FFFF, after runs of ASCII of 6 to 17 octets, and before and after octets that are not UTF-8, so that a reader whose host's decoder writes U+FFFD for what it cannot read tells the two apart | Table 3-7; the surface, The host's own |
| [`sampled`](sampled.json) | 2,320 | Octets and texts drawn at random from a fixed seed, each counted, judged and bounded about its count | as each case's format |
| [`sampled-indexes`](sampled-indexes.json) | 592 | Texts and octets drawn at random from a fixed seed, converted at every index before a character and at the end | this README, Indexes |
| [`sampled-steps`](sampled-steps.json) | 836 | Texts drawn at random from a fixed seed, pairs and lone surrogates among them, each step asked at every index but a pair's middle | this README, Stepping |
| [`steps`](steps.json) | 304 | Each step at every index but a pair's middle: ASCII, characters of each width, pairs first, between and last, and lone halves of each kind first, between and last, beside pairs and each other | this README, Stepping; Unicode section 3.9 |
| [`surrogates`](surrogates.json) | 128 | Surrogates encoded in three octets, alone, in the pairs CESU-8 writes and cut short, and the scalar values either side | Table 3-7; RFC 3629 section 3 |
| [`table-3-7`](table-3-7.json) | 2,180 | Every octet from 00 to FF as the first of a sequence, with each later octet at each edge of the range Table 3-7 gives it and either side | Table 3-7 |
| [`truncation`](truncation.json) | 700 | A character of each row of Table 3-7 cut after each of its octets: at the end, before a letter, after one, twice, and before the whole character | Table 3-7; this README, The reasons |
| [`utf16-indexes`](utf16-indexes.json) | 162 | The UTF-16 index of each code point of a text and the code point of each UTF-16 index before one, the end among them: ASCII, characters of each width, supplementary characters first, between and last, the empty text, and lone surrogates, a lone half of each kind first among them | this README, Indexes; Unicode section 3.9 |
| Total | 11,535 | | |

Every answer is computed twice, by `../tools/write_cases.py`'s own scan, written from this README,
and by Python's codecs, which share nothing with it: octets by the UTF-8 codec, strict for the
verdict, the text and the refusal (`UnicodeDecodeError`'s reason, `start` and `end`, the last less
the first being the maximal subpart's length), and with `errors="replace"`, which writes one U+FFFD
a maximal subpart, for the counts; texts by the `utf-32-le`, `utf-16-le` and `utf-8` codecs, the
last with `surrogatepass`, which writes a lone surrogate in three octets; and quotations by
`unicodedata`'s General_Category of each code point in place of the frozen table. An index format's
answer is computed from where the scan, or the widths above, start each code point, and again by
Python's codecs an index at a time: a text's first `index` code points encoded in UTF-16, its first
`index` UTF-16 units decoded back, a pair cut in half ending in its high surrogate, and octets
decoded prefix by prefix with `errors="replace"`, whose count of code points grows where a sequence
or a maximal subpart starts and nowhere else, and less one names the character a prefix cuts; the
scan and the codecs are held to each other on those starts. A step's answer is computed from the
text's UTF-16 units, made from its code points by the widths above, and again by Python's
`utf-16-le` codec with `surrogatepass`: the units from `index` decoded and the first code point
taken, or the two before it decoded and the last taken, a pair the slice cuts decoding to its half
alone. A code point's name is written a hexadecimal digit at a time, and again by Python's `chr`
and `format`, `chr` refusing what is no code point. An escape is written by the frozen table over
the whole text, and again by the quotations' second means over each 40 code points of the text,
its quotes taken off, which holds every escape to the quotation it is written into. A case is
written only where the two agree. The reasons are named by the scan and held to Python's three.

`../tools/check.py` works every answer out a third time, by means that share no code with the
writer's two, of the hub's suite and of any directory it is given with `--cases`, and names each
case whose stated answer differs. It reads octets by the definition of UTF-8 and not by Table 3-7:
a lead octet's high bits give its sequence's length, and a run of octets from it is the prefix of a
well-formed sequence where some scalar value of that length's range, encoded in no fewer octets and
no surrogate, is encoded beginning with it. It encodes a text's code points bit by bit. It writes a
quotation and an escape by the table of escaped code points that the README beside the cases
states, read from it, so that this README and the cases are held to each other.

## The tools

They are in [`../tools/`](../tools/) and need Python 3.12 or later and nothing else: the writer's
check of the quotation asks the runtime's codecs, and 3.11's Unicode is too old for it.

```bash
python3 conformance/tools/write_cases.py        # writes the families
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, the formats, the answers, the writer
python3 conformance/tools/check.py --cases DIR  # another directory, its answers, without the writer
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
python3 conformance/tools/ltr8cases.py plant --kind write --out DIR   # nothing here to plant
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` is ltr8-io-standards' shared code, copied byte for byte; it is changed there and
synced. Its `plant --kind write` plants faults in the parts version 3 adds, a `count`, a `value`, a
`max_length` and the table of the writer's reasons, and this suite holds none of them: it copies the
suite and changes nothing, so `check.py --cases` passes the copy. A new case goes at the end of its
group in `write_cases.py`, so that no id moves: an id is its family, its group, its format and its
place among that group's cases of that format. A new family is a new file here, written by the tool,
with its row in the table above.
