# Homer database conventions in detail

## Contents

- A user table, as DbDo makes it
- defs, maps and views
- Seeded vocabularies
- Where the shipped databases differ (2 October 2026)
- Naming DbDo's own tables (4 November 2026)
- Indexes and full-text search (7 December 2026)

## A user table, as DbDo makes it

For a table `books` with fields `title` and `author`, look and prime on both:

    CREATE TABLE "books" (
      "book_id" INTEGER PRIMARY KEY AUTOINCREMENT,
      added TEXTDATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
      edited TEXTDATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
      "title" TEXTLINE,
      "author" TEXTLINE,
      notes TEXTMARKDOWN,
      tags TEXTMEMO,
      url TEXTURL,
      look TEXT GENERATED ALWAYS AS (rtrim(
        iif("title" IS NOT NULL AND length(CAST("title" AS TEXT))>0, CAST("title" AS TEXT) || ' | ', '') ||
        iif("author" IS NOT NULL AND length(CAST("author" AS TEXT))>0, CAST("author" AS TEXT) || ' | ', ''),
        ' | ')) STORED,
      prime TEXT GENERATED ALWAYS AS (
        coalesce(CAST("title" AS TEXT),'') || '|' || coalesce(CAST("author" AS TEXT),'')) STORED,
      marked INTEGERBOOL NOT NULL DEFAULT 0
    );
    CREATE TRIGGER "trg_books_edited" AFTER UPDATE OF "title", "author", "notes", "tags"
      ON "books" FOR EACH ROW
      WHEN OLD."title" IS NOT NEW."title" OR OLD."author" IS NOT NEW."author"
        OR OLD."notes" IS NOT NEW."notes" OR OLD."tags" IS NOT NEW."tags"
      BEGIN UPDATE "books" SET edited = CURRENT_TIMESTAMP WHERE "book_id" = NEW."book_id"; END;
    CREATE UNIQUE INDEX "idx_books_prime" ON "books" (prime);

When the database has a maps table, each user table also carries the two
triggers that keep links whole (tested with SQLite 3.45: a stored generated
`prime` is available to AFTER triggers as NEW.prime and OLD.prime):

    CREATE TRIGGER "trg_books_maps" AFTER UPDATE ON "books" FOR EACH ROW
      WHEN OLD.prime IS NOT NEW.prime
      BEGIN
        UPDATE maps SET prime1 = NEW.prime WHERE tbl1 = 'books' AND prime1 = OLD.prime;
        UPDATE maps SET prime2 = NEW.prime WHERE tbl2 = 'books' AND prime2 = OLD.prime;
      END;
    CREATE TRIGGER "trg_books_maps_delete" AFTER DELETE ON "books" FOR EACH ROW
      BEGIN
        DELETE FROM maps WHERE (tbl1 = 'books' AND prime1 = OLD.prime)
                            OR (tbl2 = 'books' AND prime2 = OLD.prime);
      END;

A foreign key, by contrast, may be declared in the usual way:

    "album_id" INTEGER REFERENCES "albums" ("album_id")

- `look` skips blank parts, so a record with no author reads "Title" rather
  than "Title |". `prime` keeps every part, so it always has the same shape.
- The fields in `look` and in `prime` need not be the same: `look` is what a
  person needs to recognize the record; `prime` is what makes it unique.
- Generated columns need SQLite 3.31 or later, and STORED keeps them
  queryable and indexable.

## defs, maps and views

    defs: def_id, added, edited, src TEXTLINE, tbl TEXTLINE,
             fld TEXTLINE, val TEXTLINE, ordinal INTEGER, descrip TEXTMEMO,
             notes, tags, url TEXTURL, look, prime, marked
             prime: src|tbl|fld|val
    maps:    map_id, added, edited, tbl1 TEXTLINE, prime1 TEXTLINE,
             kind TEXTLINE, tbl2 TEXTLINE, prime2 TEXTLINE,
             notes, tags, look, prime, marked
             prime: tbl1|prime1|kind|tbl2|prime2
             plus indexes on (tbl1, prime1) and (tbl2, prime2)
    views:   tbl TEXTLINE NOT NULL, fld TEXTLINE NOT NULL, val TEXTLINE,
             PRIMARY KEY (tbl, fld) -- the one table without the standard fields

A map names records by their `prime`, never their id, so a link survives a
merge, an export and a renumbering.

## Seeded vocabularies

A new database's defs table holds DbDo's field types under `tbl` `*` and
`fld` `type`, and these generic `maps.kind` values: `affiliated_with`,
`located_at`, `member_of`, `part_of`, `related_to`. A template replaces them
with its own, as JobTrail does with `contact_for`, `sent_for` and `works_at`.

## Where the shipped databases differ (2 October 2026)

checkDb found these in DbDo's templates. None stops DbDo; each is worth fixing
when a template is next rebuilt.

- **No `trg_<table>_edited` trigger** in most templates' tables, so `edited`
  changes only when DbDo itself saves. A script or another program that edits
  the file leaves it stale.
- **defs and maps have no index on prime** in most templates, and JobTrail's
  tables have a plain, not unique, prime index.
- **url is not always just before notes** (CellarTrail's wines, SchoolTrail's
  students and teachers).
- **No template carries the maps triggers above**, and DbDo re-points links
  only when a table's prime definition is rebuilt, not when a record is edited.
  So editing a field that is part of a record's prime, or deleting the record,
  leaves its links pointing at nothing until DbDo or the database adds them.
- **DbDo recognizes its own tables by name alone**, so a user's own table named
  maps or defs would be hidden. (DbDo's own tables are defs and maps; a table named views,
  which kept saved columns, sort and filter, was retired on 4 November 2026.) Recognizing them by their columns too
  (maps has tbl1, prime1, kind, tbl2 and prime2) would prevent that.
- **DbDo's generator makes the id by dropping one trailing s**, which would
  give `storie_id` for `stories`. The templates rightly use `story_id`; the
  generator should take the English singular, as checkDb does.

## Naming DbDo's own tables (4 November 2026)

A DbDo system table is named with a plain English plural ending in s, and its key is the
singular plus _id: defs and def_id, maps and map_id. The name is not an SQL keyword, does not
begin like a standard field name (added, edited, id, look, marked, notes, prime, tags, url),
and where it can be, begins with a letter no common table uses, so a letter press in a list of
tables lands on it at once.

## Indexes and full-text search (7 December 2026)

DbDo reads a table whole into a client-side cursor, so an index never speeds the
grid; it serves a filter's WHERE, a saved query's ORDER BY, a join, and the
triggers' lookups. The shipped set, kept by DbDo's open sweep and the build's
checkTemplates --repair:

- **Kept:** the unique prime index on every table; maps (tbl1, prime1) and
  (tbl2, prime2); defs (tbl, fld, ordinal, val); every declared foreign key and
  every _id link; and a domain index a saved query uses (RadioTrail's
  stations_votes for Most-Voted, stations_geo for country order).
- **Retired:** single-column indexes on marked, look, tags, url, added and
  edited. tags is searched with LIKE '%word%', which no index serves; the others
  are filtered rarely, a scan of 17,000 rows takes milliseconds, and each is
  rewritten on every edit or mark. So is an index on a field holding a list
  (RadioTrail's genre).
- **Write the SQL so the index can serve it:** order by an INTEGER field as it
  is; `ORDER BY CAST(votes AS INTEGER)` keeps SQLite from using the votes index.

A full-text index is the kit's homerFts index, conformed by homerFts.conform:
external content, unicode61 with accents folded, **no prefix index**, the three
triggers with the update trigger firing only when an indexed field changes,
**notes and tags always indexed**, and **the rank stored** (title or name 10,
tags 2, others 1, unless the builder chose its own weights). A table should have
one when homerFts.recommend says so: it has a long-text field of its own
(TEXTMARKDOWN other than notes), or 500 records averaging 200 characters of
their own text. checkDb warns when an index is not yet conformed or a table
that should have one lacks it.

The costs, weighed: an external-content index adds roughly a third of the
text's size (RadioTrail: 9 MB on 26 MB of stations); every add, edit and
delete of an indexed field also writes the index; a program whose SQLite lacks
FTS5 cannot write to the table at all, since the triggers name the index; and a
table rebuilt by a tool that drops triggers leaves the index out of step until
it is rebuilt. Hence the rule, not a default for every table: a short list is
found as quickly by Keywords, which also finds letters inside words.
