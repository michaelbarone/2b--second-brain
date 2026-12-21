---
name: publish
kind: module-op
module: vault-publishing
load-before: Operation: publish
commands:
  - {"name": "publish", "args": "[setup]", "description": "Build and check a new export of the vault for publishing"}
---

# Operation: publish

Part of Vault Publishing: read `modules/vault-publishing/module.md` first.

- `Operation: publish` builds and checks a new export.
  1. **Setup.** On the first run, or with `setup`, ask the setup questions and write the config page. Show which module exclusions apply.
  2. **Collect.** Gather in-scope pages: included folders, minus excluded folders, excluded tags, `publish: false` pages, module exclusions, and pages whose `visibility` the config's `audience` doesn't allow (counted, never named; see the module's Audience and visibility rule). If `audience` is missing from the config, ask it once now and record it. Match every `include-full` entry, showing each entry's match count, new full documents since the previous export, and matched files skipped by `publish: false`, a module exclusion or the transcript ban. Ask the one-time acknowledgment for newly matched Raw files. Then review links, embeds and citations for likely full-document candidates that the normal collection would omit or reduce, with their exclusion reasons. Record confirmed additions and acknowledgments in the config before continuing.
  3. **Resolve sources.** Trace every citation in collected pages to its Raw source and Summary, and number them for the Sources file.
  4. **Transform.** Make every note and Sources entry self-contained, per the rules above.
  5. **Bundle.** Assign notes to content files, give every matched `include-full` file its own stable exported file under `Full Documents/` (converting spreadsheets to markdown), leave those files out of the content files, and check the source budget.
  6. **Write.** Copy the latest export folder to `Published/<today>/`, rewrite only the files whose content changed, and write the About page with its Changes list.
  7. **Check.** Both checks must pass; a failure removes the new folder and reports what failed and where, leaving the previous export as the latest.
     - **Leak check:** no `[[`, `![[`, block IDs, vault paths except the intentional `include-full` source-path inventory in the About page, `obsidian://` links, text from a `publish: false` page or from an excluded page not explicitly allowlisted, or names flagged by a module's Publish behavior.
     - **Format check:** the file count is within the source budget; every file is under the word limit; every `[S#]` resolves; every quote is within the word limit; every note has a well-formed header; no file is empty; and every file matched by `include-full` and not skipped has exactly one complete exported file, recorded in the About page with its source path and the entry that matched it.
  8. **Report.** Give an upload checklist: files new, changed, unchanged and removed since the previous export. In the notebook, the user replaces only the changed files and removes the removed ones. Also list notes left out by name, Raw sources with no Summary, and any warnings. If there are more exports than `retention`, list the oldest and delete them on confirmation. Append to `Wiki/Log.md`.

## Reference

- **Export files:**
  - `00 About This Export.md` is the export's reference page. It's uploaded with the rest, so it can be read in the notebook. Its frontmatter is `export-date`, `vault`, `previous-export`, `generator-version`, `module-version`, `source-budget`, `plan`, `files`, `notes`, `sources-cited`, `full-documents`, `included-folders`, `excluded-folders`, `excluded-by-flag` (a count only), `excluded-tags`, `citation-style`, `quote-limit-words`, `retention` and `checks`. Its body, in plain text, covers: what the vault is about and who it's for; a guide to each file and what it holds, including, for every full document, its exported name, vault-relative source path and the `include-full` entry that matched it; how to read `[S#]` and meeting citations; what was left out, by category only, never naming excluded pages; and a **Changes since previous export** list of notes added, changed and removed, and which files changed.
  - `01 Sources.md` is a numbered list of the sources that exported notes cite (see Citing sources).
  - **Content files**, e.g. `Wiki Concepts (A-M).md` and `Wiki Entities.md`, hold many notes each. File names carry no date, so a file keeps its name from one export to the next. The date lives in the folder name and in the About page.

- **Self-contained output.** No exported file contains a wikilink, embed, block ID, vault path or `obsidian://` link.
  - Each note starts with a header line: title, type, tags and last-updated date. Its frontmatter is not copied.
  - A link to a note that's in the export becomes a reference to the file that note is in, e.g. "see *Folder Structure as Retrieval Scope* in *Wiki Concepts (A-M)*".
  - A link to a note that isn't in the export becomes "[unpublished note]".
  - An embedded note is pulled in as text if it's published, and becomes "[unpublished note]" otherwise. An embedded image becomes "[image: <alt text or file name>]".

- **Citing sources:**
  - Each cited `Raw/` source is one entry in `01 Sources.md`: number, title, creator, year, source type, original URL, and the text of its Summary page (made self-contained by the same rules). A source with no Summary gets its details only, and the publish report lists it.
  - Citations in exported text become `[S12]`-style markers that resolve to that list.
  - **Pinpoints:**
    - **Video:** a citation with a timestamp becomes a direct link that opens at that moment (`&t=<seconds>s` for YouTube; a `^tMMSS` block ID gives the time). Without a timestamp, it's the plain link.
    - **Articles:** the URL plus a quote of at most the configured word limit (25 by default).
  - The Research module's `Bibliography.md`, where present, is the starting point for the Sources list: copied, then trimmed to the sources exported notes actually cite. It's also used to check that every marker resolves.
  - **Meeting transcripts** (`source-type: meeting-transcript`) are never exported, even as Sources entries. The context, figures and claims drawn from them are exported in the notes that use them, cited as `[Meeting transcript, <meeting-date>, ref <transcript file name>] — details available on request`. The file name lets the owner find the meeting quickly when asked.
  - A source with no public URL that isn't a meeting transcript gets its details and "not publicly available".

- **Bundling:**
  - Notes are grouped into content files by folder, then split by alphabetical range when a file would pass the size limit. The limit is 400,000 words per file, kept below Gemini Notebook's 500,000.
  - Notes keep their file from one export to the next. The previous About page records which file each range went to. When a file outgrows the limit, it's split, or a new file is added, without moving notes between other files. An edit to one note changes only the file it's in.
  - If the export needs more files than the source budget, stop before writing anything. Show the count and the plan limits (Free 50, Plus 100, Pro 300, Ultra 500 to 600), and ask the user which plan they're on, or what to drop. Record the answer in the config.
