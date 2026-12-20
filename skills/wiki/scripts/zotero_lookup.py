#!/usr/bin/env python3
"""Read-only Zotero library lookup helper for the Obsidian Wiki skill.

Safely queries local Zotero SQLite (immutable read-only mode; never locks Zotero)
to retrieve paper metadata, authors, collections, tags, local PDF paths,
Zotero deep links (zotero://select / zotero://open-pdf), and PDF annotations.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any


def resolve_zotero_dir(explicit: str | None = None) -> Path:
    if explicit:
        return Path(explicit).expanduser()
    env_dir = os.environ.get("ZOTERO_DATA_DIR")
    if env_dir:
        return Path(env_dir).expanduser()
    return Path.home() / "Zotero"


def connect_ro(db_path: Path) -> sqlite3.Connection:
    posix = db_path.resolve().as_posix()
    uri = f"file:{posix}?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row
    return con


def load_fields(con: sqlite3.Connection, item_ids: list[int]) -> dict[int, dict[str, str]]:
    if not item_ids:
        return {}
    placeholders = ",".join("?" for _ in item_ids)
    sql = f"""
        SELECT id.itemID, f.fieldName, idv.value
        FROM itemData id
        JOIN fields f ON f.fieldID = id.fieldID
        JOIN itemDataValues idv ON idv.valueID = id.valueID
        WHERE id.itemID IN ({placeholders})
    """
    out: dict[int, dict[str, str]] = {i: {} for i in item_ids}
    for row in con.execute(sql, item_ids):
        out[row["itemID"]][row["fieldName"]] = row["value"]
    return out


def load_creators(con: sqlite3.Connection, item_ids: list[int]) -> dict[int, list[str]]:
    if not item_ids:
        return {}
    placeholders = ",".join("?" for _ in item_ids)
    sql = f"""
        SELECT ic.itemID, c.firstName, c.lastName, c.fieldMode
        FROM itemCreators ic
        JOIN creators c ON c.creatorID = ic.creatorID
        WHERE ic.itemID IN ({placeholders})
        ORDER BY ic.itemID, ic.orderIndex
    """
    out: dict[int, list[str]] = {i: [] for i in item_ids}
    for row in con.execute(sql, item_ids):
        first = (row["firstName"] or "").strip()
        last = (row["lastName"] or "").strip()
        name = last if row["fieldMode"] == 1 or not first else f"{first} {last}"
        if name:
            out[row["itemID"]].append(name)
    return out


def load_collections(con: sqlite3.Connection, item_ids: list[int]) -> dict[int, list[str]]:
    if not item_ids:
        return {}
    placeholders = ",".join("?" for _ in item_ids)
    sql = f"""
        SELECT ci.itemID, col.collectionName
        FROM collectionItems ci
        JOIN collections col ON col.collectionID = ci.collectionID
        WHERE ci.itemID IN ({placeholders})
        ORDER BY col.collectionName
    """
    out: dict[int, list[str]] = {i: [] for i in item_ids}
    for row in con.execute(sql, item_ids):
        out[row["itemID"]].append(row["collectionName"])
    return out


def load_tags(con: sqlite3.Connection, item_ids: list[int]) -> dict[int, list[str]]:
    if not item_ids:
        return {}
    placeholders = ",".join("?" for _ in item_ids)
    sql = f"""
        SELECT it.itemID, t.name
        FROM itemTags it
        JOIN tags t ON t.tagID = it.tagID
        WHERE it.itemID IN ({placeholders})
        ORDER BY t.name
    """
    out: dict[int, list[str]] = {i: [] for i in item_ids}
    for row in con.execute(sql, item_ids):
        out[row["itemID"]].append(row["name"])
    return out


def load_attachments_and_annotations(
    con: sqlite3.Connection,
    item_ids: list[int],
    zotero_dir: Path,
    include_annotations: bool,
) -> tuple[dict[int, list[dict[str, Any]]], dict[int, list[dict[str, Any]]]]:
    if not item_ids:
        return {}, {}
    placeholders = ",".join("?" for _ in item_ids)
    sql = f"""
        SELECT ia.itemID AS attID, ia.parentItemID, i.key AS attKey,
               ia.contentType, ia.path
        FROM itemAttachments ia
        JOIN items i ON i.itemID = ia.itemID
        LEFT JOIN deletedItems d ON d.itemID = ia.itemID
        WHERE ia.parentItemID IN ({placeholders})
          AND d.itemID IS NULL
    """
    attachments: dict[int, list[dict[str, Any]]] = {i: [] for i in item_ids}
    att_to_parent: dict[int, int] = {}
    for row in con.execute(sql, item_ids):
        parent_id = row["parentItemID"]
        att_id = row["attID"]
        att_key = row["attKey"]
        raw_path = row["path"] or ""
        resolved: str | None = None

        if raw_path.startswith("storage:"):
            fname = raw_path[len("storage:") :]
            candidate = zotero_dir / "storage" / att_key / fname
            if candidate.exists():
                resolved = str(candidate)
        elif raw_path:
            candidate = Path(raw_path)
            if candidate.exists():
                resolved = str(candidate)

        if not resolved:
            folder = zotero_dir / "storage" / att_key
            if folder.is_dir():
                pdfs = sorted(folder.glob("*.pdf"))
                if pdfs:
                    resolved = str(pdfs[0])

        is_pdf = (row["contentType"] == "application/pdf") or (
            resolved is not None and resolved.lower().endswith(".pdf")
        )
        if is_pdf:
            attachments[parent_id].append(
                {
                    "attachment_key": att_key,
                    "pdf_path": resolved,
                    "zotero_pdf_uri": f"zotero://open-pdf/library/items/{att_key}",
                }
            )
            att_to_parent[att_id] = parent_id

    annotations: dict[int, list[dict[str, Any]]] = {i: [] for i in item_ids}
    if include_annotations and att_to_parent:
        att_ids = list(att_to_parent.keys())
        ph = ",".join("?" for _ in att_ids)
        ann_sql = f"""
            SELECT parentItemID, pageLabel, text, comment, color, sortIndex
            FROM itemAnnotations
            WHERE parentItemID IN ({ph})
            ORDER BY parentItemID, sortIndex
        """
        for row in con.execute(ann_sql, att_ids):
            pid = att_to_parent[row["parentItemID"]]
            text = (row["text"] or "").strip()
            comment = (row["comment"] or "").strip()
            if text or comment:
                annotations[pid].append(
                    {
                        "page": row["pageLabel"],
                        "text": text,
                        "comment": comment,
                        "color": row["color"],
                    }
                )
    return attachments, annotations


def build_source(fields: dict[str, str]) -> str:
    venue = (
        fields.get("proceedingsTitle")
        or fields.get("conferenceName")
        or fields.get("publicationTitle")
        or fields.get("repository")
        or fields.get("archive")
        or ""
    ).strip()
    extra = fields.get("extra", "")
    arxiv_match = re.search(r"arXiv:\s*([0-9]{4}\.[0-9]{4,5}(?:v\d+)?)", extra, re.IGNORECASE)
    archive_id = fields.get("archiveID", "").strip()
    date = fields.get("date", "").strip()
    year_match = re.search(r"\b(19|20)\d{2}\b", date)
    year = year_match.group(0) if year_match else ""

    parts: list[str] = []
    if arxiv_match:
        parts.append(f"arXiv:{arxiv_match.group(1)}")
    elif archive_id:
        parts.append(archive_id)
    if venue and venue.lower() not in {p.lower() for p in parts}:
        parts.append(venue)
    if year and all(year not in p for p in parts):
        parts.append(year)
    return " / ".join(parts) if parts else date


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Read-only Zotero lookup for Wiki skill")
    parser.add_argument("--zotero-dir", default=None, help="Path to Zotero data directory")
    parser.add_argument("--query", "-q", default=None, help="Search title/author/collection/tag")
    parser.add_argument("--collection", "-c", default=None, help="Filter by collection name substring")
    parser.add_argument("--key", "-k", default=None, help="Exact Zotero item key")
    parser.add_argument("--recent", "-r", type=int, default=None, help="List N most recent items")
    parser.add_argument("--limit", "-n", type=int, default=10, help="Max results")
    parser.add_argument(
        "--annotations",
        action="store_true",
        help="Include Zotero PDF highlights/comments (auto-enabled for --query and --key)",
    )
    args = parser.parse_args()

    zotero_dir = resolve_zotero_dir(args.zotero_dir)
    db_path = zotero_dir / "zotero.sqlite"
    if not db_path.exists():
        print(json.dumps({"error": f"zotero.sqlite not found at {db_path}"}, ensure_ascii=False))
        return 1

    include_ann = args.annotations or bool(args.query or args.key)
    limit = args.recent if args.recent is not None else args.limit

    con = connect_ro(db_path)
    try:
        base_sql = """
            SELECT i.itemID, i.key, it.typeName, i.dateAdded, i.dateModified
            FROM items i
            JOIN itemTypes it ON it.itemTypeID = i.itemTypeID
            LEFT JOIN deletedItems d ON d.itemID = i.itemID
            WHERE d.itemID IS NULL
              AND it.typeName NOT IN ('attachment', 'note', 'annotation')
            ORDER BY i.dateAdded DESC
        """
        rows = con.execute(base_sql).fetchall()
        all_ids = [r["itemID"] for r in rows]

        fields_map = load_fields(con, all_ids)
        creators_map = load_creators(con, all_ids)
        cols_map = load_collections(con, all_ids)
        tags_map = load_tags(con, all_ids)

        matched_rows = []
        query_terms = [t.lower() for t in args.query.split()] if args.query else []
        col_filter = args.collection.lower() if args.collection else None

        for r in rows:
            iid = r["itemID"]
            if args.key and r["key"].lower() != args.key.lower():
                continue
            f = fields_map.get(iid, {})
            title = f.get("title", "")
            authors = creators_map.get(iid, [])
            cols = cols_map.get(iid, [])
            tags = tags_map.get(iid, [])

            if col_filter and not any(col_filter in c.lower() for c in cols):
                continue

            if query_terms:
                haystack = " ".join([title, " ".join(authors), " ".join(cols), " ".join(tags), r["key"]]).lower()
                if not all(term in haystack for term in query_terms):
                    continue

            matched_rows.append(r)
            if len(matched_rows) >= limit:
                break

        matched_ids = [r["itemID"] for r in matched_rows]
        att_map, ann_map = load_attachments_and_annotations(con, matched_ids, zotero_dir, include_ann)

        results = []
        for r in matched_rows:
            iid = r["itemID"]
            f = fields_map.get(iid, {})
            atts = att_map.get(iid, [])
            item_obj: dict[str, Any] = {
                "item_key": r["key"],
                "type": r["typeName"],
                "date_added": r["dateAdded"],
                "title": f.get("title", ""),
                "authors": creators_map.get(iid, []),
                "source": build_source(f),
                "date": f.get("date", ""),
                "url": f.get("url", ""),
                "doi": f.get("DOI", ""),
                "collections": cols_map.get(iid, []),
                "tags": tags_map.get(iid, []),
                "zotero_select_uri": f"zotero://select/library/items/{r['key']}",
                "attachments": atts,
            }
            if include_ann:
                item_obj["abstract"] = f.get("abstractNote", "")
                item_obj["annotations"] = ann_map.get(iid, [])
            results.append(item_obj)

        print(json.dumps({"count": len(results), "items": results}, ensure_ascii=False, indent=2))
        return 0
    finally:
        con.close()


if __name__ == "__main__":
    raise SystemExit(main())
