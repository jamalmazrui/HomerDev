# Homer database conventions in detail

## Contents

- A user table, as DbDo makes it
- defs, maps and views
- Seeded vocabularies
- Where the shipped databases differ (2 October 2026)
- Naming DbDo's own tables (4 November 2026)
- Indexes and full-text search (7 December 2026)
- SQL views: names, reports and read-only windows (8 December 2026)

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
    views:   RETIRED 4 November 2026 (a table of saved column settings, now in
             the .inix); not to be confused with SQL views, below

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
- **The optional image field, and how it differs from url** (20 December 2026).
  Two fields of the same type, TEXTURL, with different jobs:
  - **url** is standard. It is the web page most about the record -- its home page, its
    Wikipedia article, its catalog entry -- and nearly every table may have one. A person
    opens it to read; Open url (Control+Shift+U) and Say url (Shift+U) serve it.
  - **image** is optional. It is the address of one picture of the record -- a cover, an
    album's art, a logo, a public figure's portrait -- and a table has it only when every
    record is one thing with such a picture. It is the last of the data fields, before the
    foreign keys and notes. It holds an address, never the picture's bytes, so a .db stays
    small, and only a picture its rights allow showing (Open Library covers, Wikimedia
    Commons files, a publisher's publicity images); a private person's photo never goes in
    a shared template. Its defs sentence says what the picture shows ("the book's cover").
  - **Its two optional companions** (21 December 2026, Jamal approved): the words about
    the picture go beside it, never inside it, so image stays a plain address every tool
    can use. **image_summary** TEXTLINE is the alt text, one line of at most 250
    characters; **image_details** TEXTINIX holds the long description, the author, license
    and source a license such as CC BY-SA asks to be shown, as inix keys (description,
    author, license, license_url, source, source_url). Inix, not Markdown: they are
    key/value facts, and a second Markdown field would make Browse HTML and Hear Text
    ask which field to use; Picture.imageDetailsText and imageDetailsMarkdown read it. Both come right after
    image, both are optional, and neither appears without image. Markdown or inix inside
    image itself was weighed and rejected: every filter, export and outside SQLite tool
    would have to parse it, and the declared type would no longer name what the field is.
  - **How DbDo uses image:** Image Actions (Alt+I) describes it (image_summary and
    image_details first, then the publisher's words, the picture file's own, and a local
    vision model's last), opens it in Windows' viewer, or copies its address; Open url
    lists it with the record's other addresses; Browse HTML (Control+Shift+H) shows it at
    the top of the page with image_summary as its alt text and image_details after the
    heading. A report shows it inside the record's heading link with empty alt text when
    the title beside it names it (WCAG technique H2), or with image_summary or the record's
    look as its alt text where it stands alone. No field named cover_url, picture, photo or
    logo: the name is image.
  - **Filled by** a builder from its source, or for any table with Wikidata ids by DbDo's
    addImages build step, from Wikidata's image property (Wikimedia Commons files only),
    which also fills image_summary and image_details from Commons' own record of the file.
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

## SQL views: names, reports and read-only windows (8 December 2026)

An SQL view is a read-only table the database computes when it is opened. Homer
uses views as dashboards built into a database: counts, totals and rankings,
usually across tables through maps.

- **Name.** `view_` then snake_case words saying what one row is and how rows are
  grouped: `view_wins_by_prize`, `view_article_counts_by_writer`,
  `view_issues_by_size`. Common practice prefixes v_ or vw_ and then names the
  result; Homer spells the prefix out so a view stands apart from a table at the
  dot prompt. The UI hides the prefix and says underscores as spaces ("wins by
  prize"); DbDoManager.displayName does it in DbDo.
- **Order inside.** A view carries its own ORDER BY, largest first for a count,
  with a name as the tie-breaker, since DbDo opens it as SELECT *.
- **Across tables through maps.** Follow a map with
  `JOIN maps m ON m.tbl1 = 'people' AND m.prime1 = p.prime AND m.kind = 'wrote'
  AND m.tbl2 = 'songs' JOIN songs s ON s.prime = m.prime2`; count one kind of map
  per record with a correlated subquery on maps.
- **Described in defs.** A row with tbl = the view's name, fld and val empty, and
  descrip one sentence on what the view shows; src names who wrote it.
- **Plain SQLite only.** No function an extension supplies, so the database opens
  in any reader (publishLibrary's audit refuses a view that will not prepare).
- **Read-only window.** DbDo opens a view with Open View (Control+Shift+T,
  [DbDo openView] in SuiteCommands.inix). Its window leaves on only reading,
  moving, searching, filtering, ordering, statistics, export, copy and print.
- **Tested in the build.** DbDo keeps each template's views in
  scripts\templateViews.py; checkTemplates --repair creates or replaces a view
  whose SELECT changed, tests it, and leaves out and logs one that fails or finds
  no rows, so a broken view never ships. A copy of a template gains the
  template's views at its next open, as it gains a new field.
