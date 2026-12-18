# Auditing template databases

Use this list when asked to audit DbDo's templates, or before a template's
first release. Run `scripts/auditTemplates <templates folder>` first: it
reads every database and its .inix and notes what to weigh. Each note is a
judgment call, not a failure; the reasons below say how to decide.

## Fields

- **Set.** Every field is one a person would look up, read or narrow by. A
  field nobody fills on most records is a candidate to drop, unless a later
  build fills it.
- **Sequence.** The id, added, edited, then data fields in data-entry order
  (what a person types first comes first), foreign keys, then notes, tags,
  url, look, prime and marked. checkDb fails a table that departs.
- **Subtypes.** A line is TEXTLINE; a paragraph TEXTMEMO; a page with
  headings, lists or links TEXTMARKDOWN; a date TEXTDATE; a web address
  TEXTURL, or a field ending in `_url`; a yes or no INTEGERBOOL; a count or
  a year INTEGER. A Markdown field means Browse HTML shows it and the
  full-text rule wants an index.

## Shown columns (SelectFields, else look's fields)

- Three fields is the target, four the ceiling. More is heard as noise on
  every Down Arrow; the rest are a keystroke away in the record.
- A table heard by one field when it has three or more short fields is
  missing what a person asks next: a film's director, a winner's country,
  a creator's role.
- The longest field (a list of genres, a description) goes last, so Down
  Arrow cuts it off.
- A foreign key shown first (`film_id`) is fine: DbDo says the linked
  record's look.

## Sort (OrderFields, else prime's fields)

- The first shown column is what typing a letter searches, so it should be
  the first sort field, or the last field of a grouped sort ("category,
  title"), or the list is by date on purpose (newest first).
- People sort by surname; show the surname first too.
- A code that says nothing by ear (an ACT rule's id, a hash) is a poor sort.

## Settings file

- One `[Table:<name>]` section to a table. A repeated section hides a
  decision; checkTemplates fails it.
- A dated comment above each choice says why, so a later change can be
  weighed against it.

## Full-text index

- **When.** homerFts.recommend: a TEXTMARKDOWN field of its own, or 500
  records averaging 200 characters of their own text. A small table of short
  fields does without: Filter Records with LIKE is instant.
- **Columns.** The words a person looks a record up by: the name or title,
  who made it, its kind, its summary and long text, then notes and tags.
  Wikidata's description, occupation and awards belong in a person's index.
- **Weights.** bm25 with the name or title 10, a person or code (presenter,
  call sign) 5 to 8, a kind or group 3 to 4, a summary or description 2 to 3,
  long text and notes 1, tags 2. Every column but the first at 1 ranks a
  passing mention in a transcript level with the presenter.
- **Where.** The builder makes the index; checkTemplates' dFtsWanted holds
  the audited columns and weights and remakes an older build's index to
  match, so a template is right whichever ran last.
- **Checks.** Sample searches in the build's log, an integrity check, no
  prefix index, the kit's tokenizer.

## The audit of 17 December 2026

36 templates. Fixed: BlindCreations' and BlindSkills' repeated sections (the
apps and books columns chosen 13 October restored); MLB's rows of five to
seven fields cut to four; a third field for the award winners, films and
the creators; surname first for contacts and employees; BookTrail by author;
RadioTrail's genres last; RecipeTrail, OpenKnowledge and northwind fuller
rows; WCAG's ACT rules by title; the award winners' and creators' indexes
given description, occupation and awards; TechTraining's and RadioTrail's
weights. Left as they are: BestBooks2026's writers (most fields blank), the
grouped and dated sorts, and every table without an index, none of which
meets the rule.
