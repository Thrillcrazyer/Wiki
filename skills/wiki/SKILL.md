---
name: wiki
description: 'Build or revise Wikipedia-style Obsidian wiki notes in temp/ (or in-place via > "..." inline comments) from a detailed paper review (including local Zotero lookup + deep links), a knowledge Q&A prompt, a local or remote Herdr Core (hc) session, or a YouTube URL. Searches the whole vault first, uses inline Wikipedia-style wikilinks and Obsidian Flavored Markdown, connects insights to ongoing projects, includes a clean Memo section, and logs usage.'
argument-hint: 'Give a paper link/title/PDF or Zotero title, a concept question, a YouTube URL, a local/remote session to log, or an existing note with > "..." comments to re-compile.'
---

# Obsidian Wiki Skill

Use this skill when the user wants to turn:
1. **Mode A — Detailed Paper Review**: a paper (arXiv/alphaXiv URL, PDF, title, or **Zotero library item**) into a detailed, research-connected review note,
2. **Mode B — Knowledge Q&A Wiki Note**: a concept, technical question, or curiosity into a structured, interconnected wiki note,
3. **Mode C — Session Log**: the current AI agent conversation (Claude Code, Codex, Antigravity) — **or a remote Herdr Core (`hc`) machine's agent terminal pulled via `hc ls` / `hc read`** — into a durable, linked wiki note,
4. **Mode D — YouTube Video Summary**: a YouTube URL into a structured, timestamp-linked wiki note extracted from its transcript, or
5. **Mode E — Inline Revision Pass (`> "..."`)**: re-read an existing Wiki note (in `temp/` or already moved elsewhere in the vault), find every `> "..."` user directive embedded in the note, research and integrate each request in place, and clean up resolved markers.

All new notes (Modes A–D) are staged in `temp/` first, to be reviewed and moved later into your vault folders (e.g., PARA: `Project/`, `Area/`, `Resource/`, `Archive/`, `LiteratureNotes/`).

## Core Rules

- **Vault-first**: Search and read relevant vault notes across `Project/`, `LiteratureNotes/`, `Area/`, `Resource/`, `Archive/`, and `temp/` before writing.
- **Logs & Vocabulary first**: If `logs/log.md` and `logs/tag.md` exist in the vault (or your configured log path), read them before drafting, reuse existing tag vocabulary first, and append updates when done.
- **CLI first**: Use the `obsidian` CLI (`obsidian search`, `obsidian read`, `obsidian create`, `obsidian tags sort=count counts`) when Obsidian is running; otherwise read/write vault Markdown files directly.
- **Template fidelity**: Follow your vault's frontmatter conventions (`created`, `tags`, `categories`, `aliases`; adapt property names if your vault uses a custom key).
- **Stage in `temp/`**: Save every newly created note (Modes A–D) in `temp/` using clean titles without date prefixes. Put timestamps only in `created: YYYY-MM-DD HH:mm:ss`.
- **Non-destructive linking**: Do NOT modify other existing notes automatically. Insert rich links in the new note, and only suggest backlink/index updates for user approval. *(Exception: in **Mode E**, edit only the specific target note requested by the user, preserving all regular user edits and `## Memo` entries.)*
- **Wikipedia-style inline linking (link instead of re-explaining)**: Link specific terms, models, methods, papers, and project names **directly inside prose sentences** like Wikipedia — not just in a separate link list at the bottom. **Do NOT over-explain or write parenthetical textbook definitions for standard concept terms**; simply link them directly (`[[Concept]]`) so notes stay concise and modular, keeping detailed prose for the note's actual subject.
- **Obsidian Flavored Markdown (`obsidian-markdown`)**:
  - Add helpful `aliases` in frontmatter (remember internal links still resolve by filename: `[[Real Name|Alias]]`).
  - Escape wikilink aliases inside Markdown tables as `[[Note\|Alias]]` and always leave a blank line before tables.
  - Use section/block links (`[[Note#Heading|Display]]`) or embeds (`![[Note#Heading]]`) when pointing to specific sections of long notes.
  - Use Obsidian Callouts (`> [!info]`, `> [!warning]`, foldable `> [!note]-`) where they improve readability.
- **Language & canonical terms**: Write prose in the user's language (e.g., Korean or English), **keeping standard technical/ML/CS terms in English** (e.g., `Diffusion`, `Flow Matching`, `Autoregression`, `Classifier-Free Guidance`, `Embedding`, `Latent`). Reuse the same canonical term consistently instead of mixing synonyms.
- **Clean `## Memo` rule**: Across Modes A–D, leave `## Memo` with only `- ` (do NOT place placeholder `> ...` guide blockquotes under `## Memo`, so `> "..."` stays unambiguously reserved for Mode E inline revision directives).
- **Explanation depth and audience**: Write for a fourth-year undergraduate majoring in Artificial Intelligence (or equivalent domain reader). Assume familiarity with linear algebra, probability, and introductory machine learning. Focus deep explanation and worked examples on the **note's central new idea/mechanism** — for standard background concepts, link them directly (`[[Concept]]`) instead of expanding definitions inline. Explain why the central idea works and anchor it in a concrete case, worked example, or verified result (label illustrative numbers as hypothetical and cite empirical results). For key equations, define the symbols and show how important steps connect.
- **Visual figures & images (download-first, PDF crop fallback)**: Include key figures, diagrams, or tables when they genuinely aid understanding of the architecture, mechanism, or results (avoid decorative filler).
  - **Mode-by-mode guidance**: **Mode A (Paper)** — prefer 1 core architecture/method figure + 1 key result plot/table; **Mode B (Knowledge Q&A)** — download a verified official diagram if available, otherwise use `mermaid`; **Mode D (YouTube)** — capture frames only when slides/equations are essential beyond the transcript.
  - **Priority 1 — Web / external original image download**: When a reliable, directly accessible original image URL exists (e.g., arXiv HTML/source figure, official project page, docs, or technical blog), download the image into your vault's configured attachment folder (`.obsidian/app.json` `attachmentFolderPath`, e.g., `attachments/`) with a clean, collision-free filename (`<short-name>_<description>.<ext>`). Prefer `png`/`webp`/`jpg` over fragile external SVGs, and reuse an existing matching file in the attachment folder instead of re-downloading.
  - **Priority 2 — PDF Figure/Table crop fallback**: If external download fails, is unavailable, or the source is a local/Zotero PDF (Mode A), use `python <skill-dir>/scripts/extract_figure.py --pdf <path> --page <N> --bbox x0 y0 x1 y1 --auto-trim --output <dest.png>` (or `--info` first to inspect page count/sizes; fallback to `pdftoppm` + `PIL` if `pymupdf` is unavailable).
  - **Embed, verify & cite**: Visually inspect saved images before embedding, confirm captions and Figure numbers match the actual image content, embed locally via Obsidian wikilink `![[filename.ext]]` (or `![[filename.ext|650]]` for wide figures), and add a concise caption below (`*Figure 1. <description> (Source: [^1])*`) referencing `## References`. Do NOT hotlink fragile external URLs directly or leave placeholder/broken links. If neither download nor PDF crop is possible, omit the image and use a `mermaid` diagram or Markdown table where appropriate.

## Default Paths (Customize to Your Vault)

- Staging output: `temp/`
- Attachments / Images: configured `attachmentFolderPath` in `.obsidian/app.json` (e.g., `attachments/`)
- Vault search scope: `Project/`, `LiteratureNotes/`, `Area/`, `Resource/`, `Archive/`, `temp/`
- Templates: `Templates/`
- Logs (optional): `logs/log.md`, `logs/tag.md`

## Filename Rules

- **Paper Review (Mode A)**: `ShortName (Core Method or Subtitle).md`
  - Example: `AGRPO (Amortized GRPO).md`, `Backpropagation (Rumelhart et al., 1986).md`
- **Knowledge Q&A (Mode B)**: `Concept or Topic Name.md`
  - Example: `Compressed Latent.md`, `Smith Predictor.md`
- **Session Log (Mode C)**: `Core Topic (Session).md`
  - Example: `Obsidian Wiki Skill Design (Session).md`
- **YouTube Summary (Mode D)**: `Video Topic or Title.md`
- Do **not** prepend `YYYY-MM-DD` to filenames. Record timestamps only in `created: YYYY-MM-DD HH:mm:ss`.

## Frontmatter Schemas

### 1. Paper Review (Mode A)

```yaml
---
created: YYYY-MM-DD HH:mm:ss
tags:
  - Paper
  - <reuse existing vault tags first>
title: "<Original Paper Title>"
author:
  - "[[Author 1]]"
  - "[[Author 2]]"
source: "<arXiv / Venue / Year>"
link: <arXiv / alphaXiv / DOI / URL>
zotero: <zotero://open-pdf/library/items/<ATT_KEY> or zotero://select/library/items/<KEY> (Zotero items only)>
categories:
  - "[[Domain 1]]"
  - "[[Domain 2]]"
  - "[[Related Project]]"
aliases:
  - "<Short Name or Acronym>"
---
```

### 2. Knowledge Q&A / Session Log (Mode B & C)

```yaml
---
created: YYYY-MM-DD HH:mm:ss
tags:
  - <reuse existing vault tags first>
  - <for Mode C: session + tool name (AGY/Codex/Claude)>
categories:
  - "[[Concept 1]]"
  - "[[Concept 2]]"
  - "[[Related Project]]"
aliases:
  - "<Alternative Name (optional)>"
---
```

### 3. YouTube Summary (Mode D)

```yaml
---
created: YYYY-MM-DD HH:mm:ss
tags:
  - YouTube
  - <reuse existing vault tags first>
title: "<Original Video Title>"
link: https://www.youtube.com/watch?v=<id>
categories:
  - "[[Channel Name]]"
  - "[[Topic 1]]"
  - "[[Topic 2]]"
aliases:
  - "<Short Title (optional)>"
---
```

## Linking Strategy (Hybrid + Wikipedia-Style Inline)

1. **Inline Wikipedia-style links**:
   - Whenever a sentence mentions a method, architecture, paper, dataset, theory, or project that exists in the vault (or is a core canonical concept in the domain), link it inline right where the term appears.
   - Use pipe aliases (`[[Exact Note Filename|Natural Display Text]]`) so prose flows naturally.
   - Inside Markdown tables, always escape pipes: `[[Exact Note Filename\|Display Text]]`.
   - **First-mention rule**: Link a term on its first meaningful appearance (and optionally again in a distant major section such as `## Linking Point`). Avoid linking the exact same word repeatedly in one paragraph.
2. **Verified vault notes**:
   - Search across all vault folders using English/local synonyms, acronyms, and existing tags.
   - Never fabricate a link claiming a note exists in the vault if it does not.
3. **`categories` & concept seed links**:
   - In `categories`, list high-level category/project wikilinks regardless of whether the target note already exists (e.g., `"[[LLM]]"`, `"[[Diffusion]]"`, `"[[ProjectAlpha]]"`).
   - In prose, inline links to core domain concepts not yet written as notes are allowed as future Wikipedia-style seed nodes.
4. **Obsidian Footnotes (`## References`)**:
   - Cite external sources inline with `[^1]` (or `[^key]`) and define them after a blank line under `## References` at the bottom: `[^1]: [Source Title](URL) — one-line summary`.
5. **Conditional `## Linking Point`**:
   - Include `## Linking Point` **only** when directly connected real notes exist in the vault. Omit the section entirely if none exist (never write filler like "No related notes yet").

## Body Templates

> **Shared formatting rules across Modes A–D**:
> - Do NOT duplicate the filename as a top-level `# Title` heading.
> - Start with a Wikipedia-style lead section **`## Abstract`** (2–4 concise sentences covering **problem → core idea → delta vs. prior work → significance**) and keep all section headings in **English**.
> - Do NOT write top metadata bullets for `Author`, `Venue`, `Keywords`, or `Related Notes` — authors/source belong in frontmatter (`author` as `"[[Name]]"` without affiliation), keywords in `tags`, and related notes in inline links + `## Linking Point`.

### Mode A: Detailed Paper Review

```markdown
## Abstract
<Wikipedia-style lead (2–4 sentences): problem, core idea, delta vs. prior work, and significance, with inline [[wikilinks]] and [^1] footnotes.>

## Introduction
- Concrete problem setup and why it matters (inline [[wikilinks]] and `[^1]` citations).

## Background & Prior Work
- Trace the prior-work lineage: *Approach A (limitation) → Approach B (limitation) → where this paper sits*, linking [[Prior Papers]] and [[Methods]] directly instead of re-explaining background concepts.
- Include a compact comparison table (blank line before table, escape pipes `[[Note\|Alias]]`) showing what changes relative to key predecessors.

## Method
### 1. Intuition & Design Choices
- 2–3 lines on why the authors chose this design over obvious alternatives.
### 2. Problem Formulation
- Inputs/outputs, objective, assumptions, and key notation.
### 3. Core Mechanism
- Algorithmic steps, key equations (`$$ ... $$`), loss terms, and train/inference differences in detail.
- Walk through a minimal concrete/toy example (label hypothetical numbers explicitly) so the reader can trace one step directly.

## Experiment
- **Datasets / Benchmarks**: ...
- **Baselines**: ...
- **Main Results**: Quantitative results, comparison tables (blank line before table, escape pipes `[[Note\|Alias]]`), and key ablations.
- **What this proves / doesn't prove**: One concise takeaway line separating demonstrated claims from untested gaps.

## Limitation & Discussion
- Explicit or structural limitations, open questions, and practical caveats (use `> [!warning]` callouts where helpful).

## Linking Point
*(Include only when directly connected real vault notes exist.)*
- Connect directly to relevant project/research notes in the vault via inline [[wikilinks]] and explain concrete transfer, overlap, or tension.

## Memo
- 

## References

[^1]: [Paper / Source Title](URL) — one-line summary
[^2]: [Open in Zotero](zotero://open-pdf/library/items/<ATT_KEY>) — local Zotero deep link (when sourced from Zotero)
```

### Mode B: Knowledge Q&A Wiki Note

```markdown
## Abstract
<Wikipedia-style lead (2–4 sentences): core answer/definition, problem solved, delta vs. neighboring concepts, and significance, with inline [[wikilinks]] and [^1] footnotes.>

## Overview
- Origin, historical development, and predecessor concepts (brief lineage with inline [[wikilinks]]).

## Core Concepts
### 1. <Subheading>
- Equations (`$$ ... $$`), minimal worked example, step-by-step flow, Mermaid diagrams, or comparison tables. Link standard terms directly (`[[Concept]]`) rather than over-explaining them.

## Contrast & Boundaries
- Distinguish from easily confused concepts (comparison table where helpful), common misconceptions, and conditions where it breaks down.

## Applications
- Practical use cases and trade-offs.

## Linking Point
*(Include only when directly connected real vault notes exist.)*
- Connect to relevant project/research notes in the vault.

## Memo
- 

## References

[^1]: [Source Title](URL) — one-line summary
```

### Mode C: Session Log (Local or Remote Herdr Core)

> **Header rule**: Record only the tool (`AGY` / `Codex` / `Claude Code`), optional remote machine (`@ <machine>`), and session time range in a single top memo line. Maximize Wikipedia-style inline linking across every section.

```markdown
> 메모: [[AGY]] [ @ gpu-server ] | YYYY-MM-DD HH:MM ~ HH:MM

## Abstract
<Wikipedia-style lead (2–4 sentences): what was explored, decided, or built, with rich inline [[wikilinks]].>

## Question & Goal
- Original question, goal, or experiment objective.

## Decisions & Trade-offs
- Focus on **what was chosen, why, and which alternatives were rejected** (table or concise bullets) with maximum inline [[wikilinks]].

## Output
- Files, checkpoints, scripts, or artifacts created/modified (omit if none).

## Open Questions / Next Steps
- Unresolved questions, failed attempts worth remembering, or concrete next actions (omit if none).

## Linking Point
*(Include only when directly connected real vault notes exist.)*
- Connect directly to vault project/research notes.

## Memo
- 

## References
*(Include only when external sources were consulted.)*

[^1]: [Source Title](URL) — one-line summary
```

### Mode D: YouTube Video Summary

> **Inline timestamp rule**: Put clickable integer-second links (`[MM:SS](https://youtu.be/<id>?t=<sec>)` or `[claim](https://youtu.be/<id>?t=<sec>)`) not only in `## Timeline` but inline inside `## Overview` and `## Key Takeaways`. Put the channel name in `categories` as `"[[Channel Name]]"`.

```markdown
## Abstract
<1–2 sentence core takeaway with inline [[wikilinks]] and [^1] footnote.>

## Overview
- Problem, context, and structure of the video with inline `[MM:SS](https://youtu.be/<id>?t=<sec>)` links.

## Key Takeaways
- **<Claim 1>** ([00:23](https://youtu.be/<id>?t=23)): Core claim → supporting evidence/example (`[내용](https://youtu.be/<id>?t=<sec>)`) → one-line implication (link concepts directly via `[[wikilinks]]`).

> [!note]- Timeline
> - [00:00](https://youtu.be/<id>?t=0) — <Segment summary>

## Linking Point
*(Include only when directly connected real vault notes exist.)*
- Connect insights to existing vault project/research notes.

## Memo
- 

## References

[^1]: [<Video Title> — <Channel Name>](<YouTube URL>) — transcript-based summary
```

### Mode E: Inline Revision Pass (`> "..."`)

> **Workflow & marker rules**:
> - While reading any existing Wiki note (in `temp/` or already moved into another vault folder), the user drops inline directives using **`> "request or question"`** (or curly quotes `> “...”`) right where they want additions, comparisons, or fixes, then asks to re-compile/revise the note.
> - **Full re-read**: Read the entire target note first so manual user edits are never overwritten.
> - **In-place integration**: Find every `> "..."` directive, research the vault (and external/paper sources as needed), and weave each answer cleanly into the surrounding section using Wikipedia-style inline links, English canonical terms, `obsidian-markdown` syntax, and `[^1]` footnotes.
> - **Marker cleanup**: Remove each resolved `> "..."` directive once cleanly integrated. If a directive is ambiguous or lacks verifiable evidence, leave it in place and ask the user in chat.
> - **Protect user notes**: Never delete regular `## Memo` entries or plain blockquotes (`> ...` without quotes).
> - **Preserve `created` & update `updated`**: Keep `created` unchanged; set or refresh `updated: YYYY-MM-DD HH:mm:ss` so Obsidian Bases (`.base`) dashboards can track revisions. Optionally append a one-line entry inside a foldable `> [!note]- Revision Log` callout at the bottom (`- YYYY-MM-DD: summary of resolved directive`). Update `tags`, `categories`, `aliases`, or `## References` only when new concepts/sources are added.

## Procedure

1. **Read logs (if present)**: Check `logs/log.md` and `logs/tag.md` (or your vault's configured log paths).
2. **Determine mode**: Mode A (Paper / Zotero), Mode B (Knowledge Q&A), Mode C (Local / Remote `hc` Session), Mode D (YouTube), or Mode E (Inline `> "..."` Revision).
3. **Gather source content**:
   - **Paper URL / PDF (Mode A)**: Inspect the source thoroughly; never fabricate numbers or claims.
   - **Zotero paper (Mode A)**:
     1. Run `python <skill-dir>/scripts/zotero_lookup.py --query "<title/keyword>"` (or `--recent 10`, `--collection "<name>"`, `--key "<KEY>"`).
     2. Read the returned local `pdf_path` (plus any Zotero `annotations` highlights/comments).
     3. Write the standard Mode A review with `zotero: <zotero_pdf_uri or zotero_select_uri>` in frontmatter and a Zotero deep-link footnote under `## References`.
   - **Knowledge Q&A (Mode B)**: Distinguish established facts from vault-specific context and clearly separate evidence from interpretation.
   - **Local session (Mode C)**: Summarize the current conversation accurately while maximizing Wikipedia-style inline links.
   - **Remote Herdr Core (`hc`) session pull (Mode C)**:
     1. Run `hc machine ls` and `hc ls` (`--all` if finished) to locate `<machine>/<id>`.
     2. Read terminal output with `hc read <machine>/<id>`.
     3. If truncated or earlier context is needed, inspect remote agent transcripts via `hc exec --on <machine> ...`.
     4. Record `@ <machine>` in the top `> 메모:` line.
   - **YouTube URL (Mode D)**:
     1. Fetch `title` and `author_name` via YouTube oEmbed (`https://www.youtube.com/oembed?url=<url>&format=json`).
     2. Extract timestamped captions via `youtube-transcript-api >= 1.2.6` (`YouTubeTranscriptApi().fetch(video_id, languages=['ko', 'en'])`).
     3. If captions are unavailable or slides/equations matter, fall back to local media (`yt-dlp`) or clearly note metadata-only fallback.
   - **Inline Revision (Mode E)**: Locate and read the full target note across the vault, collect all `> "..."` directives, research and apply edits **in-place**, remove resolved directives, and log `wiki-revise`.
4. **Search the vault broadly & check for duplicates**: Search across `Project/`, `LiteratureNotes/`, `Area/`, `Resource/`, `Archive/`, and `temp/` for real notes to link inline and connect in `## Linking Point`. For Modes A–D, if a note covering the exact same paper or topic already exists in the vault, **do NOT create a duplicate in `temp/`** — report the existing note path and ask the user whether to update it in-place via Mode E.
5. **Collect & save key images (when applicable)**:
   - Reuse an already saved matching file if present in the attachment folder.
   - Otherwise try **web/external original image download** first (`png`/`webp`/`jpg` preferred, from arXiv HTML/source, official project page, docs, or blog) into your vault's configured `attachmentFolderPath` (`<short-name>_<description>.<ext>`).
   - If web download fails, is unavailable, or the source is a local/Zotero PDF (Mode A), fall back to `scripts/extract_figure.py` to render/crop the target Figure/Table into the attachment folder (`<short-name>_figN.png`).
   - Verify each saved image is valid, readable, and matches its caption and Figure number before embedding with `![[filename.ext]]` (or `![[filename.ext|650]]`) and a citation `[^1]`. Skip cleanly if no reliable image can be obtained.
6. **Create or revise the note**: Save new notes in `temp/<Clean Title>.md` (Modes A–D) or edit in-place (Mode E, setting/refreshing `updated: YYYY-MM-DD HH:mm:ss` while preserving `created`).
7. **Accuracy & completion check**: Verify table numbers, units, arXiv IDs/DOIs, URLs, and image captions/Figure numbers against the source. Confirm no duplicate note was created and no broken/placeholder/hotlinked images remain.
8. **Update logs & report concisely**: Append to `log.md` / `tag.md` (if used), and report the created/updated path, connected existing notes, applied tags/categories, and optional backlink suggestions without modifying other notes.
