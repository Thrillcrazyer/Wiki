# Obsidian Wiki Skill

Turn your Obsidian vault into a **Wikipedia-style interconnected research wiki** powered by **Claude Code**, **Codex CLI**, and **Antigravity (AGY)**.

Instead of dumping isolated summaries, this skill searches your existing vault first, weaves natural **Wikipedia-style inline `[[wikilinks]]`** directly into prose sentences, connects new insights to your ongoing projects, stages drafts safely in `temp/`, and lets you iteratively refine notes using inline `> "..."` comments.

---

## Core Philosophy

- **Wikipedia-style Inline Linking**: Links terms, papers, models, and projects right inside sentences (`[[Exact File Name|Natural Display]]`) instead of raw link lists.
- **Vault-First, Duplicate-Safe & Non-Destructive**: Always searches your vault first (avoids creating duplicates when a note already exists); stages all new notes in `temp/` without touching existing notes (except Mode E on the specific note you ask to revise, updating `updated` while preserving `created`).
- **Figures & Visual Grounding**: Downloads verified original images from official/web sources into your vault's `attachmentFolderPath` first, and falls back to clean PDF Figure/Table cropping via `scripts/extract_figure.py` when needed.
- **Obsidian Native**: Built for **Obsidian Flavored Markdown** (Properties, `aliases`, Callouts, Footnotes `[^1]`, section links `[[Note#Heading]]`) and **Obsidian Bases** (`.base` dynamic dashboards).
- **Cross-Agent Ready**: Works identically in **Claude Code** (`.claude/skills/`), **Antigravity (AGY)**, and **Codex CLI** (`.agents/skills/`).

---

## 5 Supported Modes

| Mode | Trigger / Input | Output |
| --- | --- | --- |
| **Mode A: Paper Review** | arXiv / alphaXiv URL, local PDF, or **Zotero title/collection** | Detailed review (`Abstract → Introduction → Method → Experiment → Limitation & Discussion → Linking Point → Memo → References`) + `"[[Author]]"` links + `zotero://` deep links |
| **Mode B: Knowledge Q&A** | Technical question or concept | Structured wiki note with equations, comparison tables, Mermaid diagrams, and `[^1]` Footnotes |
| **Mode C: Session Log** | Current AI session **or remote Herdr Core (`hc`) server terminal** | Durable session summary with `> 메모: [[Tool]] @ machine \| time` and maximum inline linking |
| **Mode D: YouTube Summary** | YouTube URL | Transcript-based summary with clickable inline `[MM:SS](https://youtu.be/...?t=...)` timestamp links |
| **Mode E: Inline Revision (`> "..."`)** | Existing Wiki note containing `> "question or request"` | Re-reads your note, researches & integrates each `> "..."` directive in-place, removes resolved markers, and preserves your `## Memo` |

---

## Repository Structure

```text
obsidian-wiki-skill/
├── skills/
│   └── wiki/
│       ├── SKILL.md                  # Main agent skill specification (Modes A–E)
│       └── scripts/
│           ├── zotero_lookup.py      # Zero-dependency, read-only Zotero SQLite lookup + deep links
│           └── extract_figure.py     # PDF page render / normalized bbox Figure & Table cropper
└── templates/
    ├── Paper Review Template.md      # Frontmatter template for Mode A
    ├── Knowledge Note Template.md    # Frontmatter template for Modes B/C
    ├── Temp Inbox.base               # Obsidian Bases dashboard for staging notes in temp/
    └── Papers.base                   # Obsidian Bases database for all Paper notes across the vault
```

---

## Installation

Copy `skills/wiki/` into your Obsidian vault's skill directory depending on the agent(s) you use:

### Antigravity (AGY) & Codex CLI
```bash
cp -r skills/wiki <YOUR_VAULT>/.agents/skills/wiki
```

### Claude Code
```bash
cp -r skills/wiki <YOUR_VAULT>/.claude/skills/wiki
```

> **Tip**: If you use both `.agents/skills/` and `.claude/skills/`, keep them in sync after editing `SKILL.md` or scripts (or symlink one to the other).

### Extracting Figures from Local PDFs (Mode A Fallback)
When direct web image download is unavailable, `extract_figure.py` renders a PDF page or crops a normalized bounding box (`x0 y0 x1 y1` in `[0, 1]`) into your vault's `attachmentFolderPath` (requires `pymupdf`; optional `pillow` for `--auto-trim`):

```bash
python skills/wiki/scripts/extract_figure.py --pdf paper.pdf --info
python skills/wiki/scripts/extract_figure.py --pdf paper.pdf --page 2 --bbox 0.05 0.08 0.95 0.52 --auto-trim --output attachments/paper_fig1.png
```

### Optional Companion Skills (Recommended)
Pair this skill with the official [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills):
- `obsidian-markdown` — Obsidian Flavored Markdown syntax (callouts, embeds, properties)
- `obsidian-cli` — Interact with a running Obsidian desktop app via CLI
- `obsidian-bases` — Build and customize `.base` database views

### Optional Dashboards (Obsidian Bases)
Copy `templates/Temp Inbox.base` and `templates/Papers.base` into your vault (e.g., `temp/` or vault root) and open them in Obsidian (requires the built-in **Bases** core plugin).

---

## Usage Examples

### 1. Paper Review from Zotero (Local PDF + Deep Link)
```text
"Look up 'Learning representations by back-propagating errors' in Zotero and write a Wiki review."
```
`zotero_lookup.py` reads `~/Zotero/zotero.sqlite` in **immutable read-only mode** (never locks Zotero even while it is open), extracts exact authors, venue, DOI/URL, collections, PDF path, highlights/annotations, and `zotero://open-pdf/...` / `zotero://select/...` deep links.

```bash
# Direct CLI usage of the helper script
python skills/wiki/scripts/zotero_lookup.py --recent 5
python skills/wiki/scripts/zotero_lookup.py --query "Latent Diffusion"
python skills/wiki/scripts/zotero_lookup.py --collection "WorldModel"
```

> Set `ZOTERO_DATA_DIR` (or pass `--zotero-dir`) if your Zotero data directory is not `~/Zotero`.

### 2. Knowledge Q&A Wiki Note
```text
"Research Compressed Latent spaces derived from Beyond the Words and turn it into a Wiki note."
```

### 3. Remote Session Pull via Herdr Core (`hc`)
```text
"Pull the training session from gpu-server (t57 / t5x) via hc and log it to Wiki."
```

### 4. Inline Revision Pass (`> "..."`)
While reading any generated Wiki note in Obsidian, insert questions or revision requests anywhere in the note:
```markdown
> "Add a comparison table contrasting this with JEPA's non-reconstructive objective."
```
Then ask your agent:
```text
"Re-compile Compressed Latent with my inline > \"...\" comments."
```
The agent re-reads the entire note, integrates each requested change in place, cleans up the resolved `> "..."` markers, and leaves your `## Memo` untouched.

---

## Customization

Edit `skills/wiki/SKILL.md` to match your personal vault:
- **Folder layout**: Adjust `temp/`, `Project/`, `LiteratureNotes/`, `Area/`, `Resource/`, `Archive/` to your own taxonomy.
- **Property keys**: Change `categories` if your existing vault uses a custom property name.
- **Language**: Set your preferred prose language while keeping technical terms in English.

---

## License

MIT License — see [LICENSE](./LICENSE).
