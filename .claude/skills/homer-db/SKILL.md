---
name: homer-db
description: "Designs, creates, reviews and checks SQLite .db files the Homer way, as DbDo opens them: plural lower-case table names, an integer key named for the singular, the standard fields added, edited, notes, tags, url, look, prime and marked in their fixed order, DbDo's field types (TEXTLINE, TEXTMEMO, TEXTMARKDOWN, TEXTDATE, TEXTTIME, TEXTDATETIME), the defs and maps tables, pick lists, a database's own folder with its .inix settings, reports and scripts, a checkDb script that reports where a database departs from all of this, an auditTemplates script for the shown columns, sort and full-text index of every template, and publishing to DbDo's Library. Use this skill whenever the user wants to design a database, add or change a table or field, build a Trail template, write SQL or a script against a DbDo database, import data into one, audit the templates, publish or rename a Library database, or asks why DbDo does not see or speak something in a .db file -- even if they only say “a table for my books”."
license: MIT
metadata:
  author: Jamal Mazrui
  group: Data and Directories
  short-description: "Design or check a SQLite database for DbDo"
  source: https://github.com/JamalMazrui/HomerDev
---

# Homer databases

A Homer database is one SQLite file that DbDo can open and speak well. The
conventions below are the ones DbDo's own generator and its Trail templates
use. Follow them and DbDo needs no configuration to show, edit, relate and
merge the data; depart from them and DbDo copes, but says less.

Before writing DDL, read [references/conventions.md](references/conventions.md)
for the exact statements. After any change, run `scripts/checkDb` (from the
kit, `checkDb <file or folder>`): it only reads, and its log lists every
finding.

Building a database from a collection someone already keeps -- a magazine,
a set of directory pages, a folder of guides -- so DbDo can search, play and
open every item? Go through
[references/knowledge-base-checklist.md](references/knowledge-base-checklist.md)
before the design and again before the first full build.

## A table, in its fixed order

1. `<singular>_id INTEGER PRIMARY KEY AUTOINCREMENT` -- the English singular of
   the table name: `job_id` in `jobs`, `story_id` in `stories`.
2. `added` and `edited`, each `TEXTDATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP`.
   Times are SQLite's own form, `yyyy-MM-dd HH:mm:ss`, so they sort as text.
3. The data fields, in the order a person would fill them in.
4. Foreign keys, named for the table they point at in the singular:
   `job_id` points at `jobs`.
5. `notes TEXTMARKDOWN`, then `tags TEXTMEMO`.
6. `url TEXTURL`, where a record can point at something on the web.
   **image is not url** (20 December 2026, Jamal: "Clearly distinguish ... the optional, image field, and the
   standard, url field"). url is a standard field: the page most about the record, which a table offers wherever a
   record can point at the web. `image TEXTURL` is an optional field, the last of the data fields (step 3), only in a
   table whose every record is one thing with a picture a reader would want to see -- a book's cover, an album's art,
   a station's logo, a public figure's portrait -- never on events, links, text or private people. It holds the
   address of the picture itself, never its bytes, and only a picture the rights allow showing: Open Library covers,
   Wikimedia Commons files, a publisher's own publicity images. Its defs sentence says what the picture shows. The
   words about the picture sit beside it in two optional fields right after it: `image_summary TEXTLINE`, the alt
   text, and `image_details TEXTINIX`, the long description and credit as inix keys. See references/conventions.md, "The
   optional image field".
7. `look TEXT GENERATED ALWAYS AS (...) STORED` -- how the record reads when
   mentioned elsewhere: the identifying fields joined with " | " (space, bar,
   space), so a screen reader pauses between them.
8. `prime TEXT GENERATED ALWAYS AS (...) STORED` -- the fields that make the
   record unique, joined with "|" alone, guarded by a unique index. Matching,
   merging and links all compare `prime`, never the id. So a prime never holds
   an id: not the table's own, not a source's (a catalog's uuid), not a link's
   `_id` -- each is a number that differs for every record or in another
   database, so the prime could never find the record already there. The only
   exception is a table whose records are nothing but a pair of links.
9. `marked INTEGERBOOL NOT NULL DEFAULT 0`, always last: a yes or no, stored as 1 or 0 (INTEGER affinity; see ColumnTypes).

A trigger `trg_<table>_edited` sets `edited` when a data field, `notes` or
`tags` changes, and an index `idx_<table>_prime` makes `prime` unique.

## A table of people: the contact pattern

Any table of people -- contacts, a guest list, a staff roster -- uses Jamal's
contact pattern from DbDialog, whose fields were named so that each has an Alt
letter of its own on a record form built from the table. In this order, after
the id, added and edited:

title (T), first_name (F), middle_name (M), last_name (L), job (J),
enterprise (E), address1 (A), address2 (2), city (C), state (S), zip (Z),
nation (N), office_phone (O), home_phone (H), wireless_phone (W),
business_email (B), personal_email (P), date_of_birth (D), gender (G)

then the standard url (U), notes and tags. DbDialog's Extra Info is notes. A
field a table needs beyond the pattern comes right after enterprise with a
letter no other field holds: JobTrail's role (R). DbDo shows address1 and
address2 as Address 1 and Address 2, so the digit of the second begins a word
and Lbc gives it Alt+2. `scripts/contactPattern.py` holds the list and rebuilds
an existing table into the pattern, keeping every row, value, computed field,
index and trigger; ContactTrail, JobTrail and Convention.db were built with it.

## A database made by conversion

The kit's sqlite engine (Conversion.cs and conversion.py, one script) makes
a .db from any table in exactly this form, and checkDb passes it with no
warnings. Irregular plurals -- people, children, men, women -- take their true
singular, person_id, in the engine and in checkDb alike (kit 1.91.0).

## Names and types

- Lower case with underscores; plural for a table, singular for its id.
  Nothing abbreviated past recognition: `employer`, not `emp`.
- **Each user table gets its own first letter**, because the table list is
  reached by typing one.
- Field types decide the editor: `TEXTLINE` one line, `TEXTMEMO` several short
  lines, `TEXTMARKDOWN` prose, `TEXTDATE` a date alone, `TEXTTIME` a time of day,
  `TEXTDATETIME` a date and time,
  `INTEGER` a whole number, `INTEGERBOOL` a yes or no stored as 1 or 0 (not
  `BOOLEAN`, which the SQLite ODBC driver hands ADO as True or False), and
  `REAL`, `NUMERIC`, `BLOB`, `TEXT` as usual. An id is always plain `INTEGER`.

## DbDo's own tables

Three tables belong to DbDo, not to the user, and are kept off every list that
offers a table; SQL and the dot prompt still reach them.

- **defs** -- pick lists: `src`, `tbl`, `fld`, `val`, `ordinal`, `descrip`.
  A field gets a pick list when defs holds values for its exact table and
  field. Order the values alphabetically and let `ordinal` follow, so typing a
  first letter lands on the value. `tbl` `*` holds DbDo's own vocabularies.
- **maps** -- links from any record to any other record in the file:
  `tbl1`, `prime1`, `kind`, `tbl2`, `prime2`, read as "record 1 is `kind`
  record 2" (`contact_for`, `sent_for`), with the kinds kept in defs under
  `maps`.`kind`. See "Two ways to relate records" below.
- **views** -- how the database presents itself when shared: `tbl`, `fld`,
  `val`, keyed on `tbl` and `fld`.

## Two ways to relate records

DbDo supports both, in the same database or apart, and treats them alike:
Say Related (Shift+R), Related Records and Enter Child (Alt+Right) list and
follow every relationship, whichever way it is recorded.

- **Foreign keys, the traditional way.** A field holds the id of a record in
  another table. DbDo follows fields named `<singular>_id` for a table that
  exists, as the Northwind and Chinook templates name theirs. Declare the key
  with `REFERENCES` as well: Table Summary shows declared keys, checkDb reads
  them, and a database from elsewhere keeps its meaning. (Following a declared
  key whose field is named differently is planned in DbDo, not yet built.) Use a
  foreign key where the relationship is part of what the record is -- an
  order's customer, a track's album -- and for anything that happens daily.
- **maps, the Homer way.** One table links any record to any other, so an
  occasional or many-to-many relationship needs no intermediate table of its
  own. A map names each record by its table and its `prime`, not its id, so a
  link survives a merge, an export and a renumbering. Two triggers on each
  table keep links whole: when a record's `prime` changes, its links follow it;
  when a record is deleted, its links go with it.

A database from elsewhere with only foreign keys works as it is; adding a maps
table (and its defs kinds) adds the second way without changing anything
already there.

## A row is heard, not seen

DownArrow reads the next row and interrupts the last, so the deciding
information comes first and a row stays short: three fields is the target,
four the ceiling. The first column is also what first-letter navigation
searches, so make it the field a person looks a record up by. Everything else
is one keystroke away in the record view.

## The database's folder

    BookTrail\BookTrail.db      the database
    BookTrail\BookTrail.inix    which table opens first; each table's columns,
                                sort and filter, as [Table:<name>] sections
    BookTrail\report.inix       its reports, if it has any
    BookTrail\*.dbdo, *.sql     its own scripts

Settings files are `.inix`. Homer writes `.ini` only where another program
requires that name, never for its own settings.

## Blank and none

An empty value is **blank**; a value never set is **none**. Say both, never
"null" or "empty", and never leave silence for either.

## Auditing templates

To audit DbDo's templates -- fields, shown columns, sort and full-text
index -- run `scripts/auditTemplates <templates folder>` and weigh each note
against [references/template-audit.md](references/template-audit.md). Make
the fixes in the builder and the template's .inix, and an index's columns
and weights in checkTemplates' dFtsWanted too, so the next build keeps them.

## The Library

A public database reaches other people through DbDo's Library: a section in
DbDo's `configs/Library.inix` (title, kind, offer, ship, summary and the
approval keys), which the kit's `publishLibrary` turns into the registry,
library.inix, in the DbDoLibrary repository. The section name is the
database's permanent identity. To rename one, give the new section
`formerly=<old name>`: publishLibrary drops the old entry, and DbDo's
library client moves an installed copy, its manifest record and the last
session to the new name. A knowledgebase is a reference: the
app downloads its newer versions in the background (updateReferences) and
its working copy follows each one, while a trail or a sample waits for the
person's choice. Never mix ACB and NFB content in one database.

## Checking a database

`checkDb` reports, table by table: the id, the standard fields and their order,
the generated `look` and `prime`, the unique index and the `edited` trigger,
field types, foreign keys that name a real table, the triggers that keep maps
links whole, tables that share a first
letter, pick lists for fields that do not exist, and maps that point at a
record no longer there. "fail" is something DbDo relies on; "warn" is a
convention not followed. Exit code 1 when anything failed.
