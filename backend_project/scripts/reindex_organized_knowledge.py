#!/usr/bin/env python3
"""
Canonical Reindexing Script for Organized Knowledge Base

Reads:
- data/organized_knowledge/papers.json
- data/organized_knowledge/datasets.json
- data/organized_knowledge/algorithms.json
- data/organized_knowledge/projects.json

Normalizes metadata, generates/reuses Gemini embeddings (gemini-embedding-001),
and idempotently indexes all records into ChromaDB collection 'research_papers'.
"""

import sys
import os
import shutil
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.vector_db.chroma_db import client, collection
from app.services.embedding_service import embedding_service

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("reindex_organized_knowledge")

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "organized_knowledge"
CHROMA_DIR = BASE_DIR / "chroma_db"
BACKUP_DIR = BASE_DIR / "chroma_db_backup"

SOURCE_CONFIGS = [
    {
        "filename": "papers.json",
        "primary_type": "paper",
        "id_field": "paper_id",
    },
    {
        "filename": "datasets.json",
        "primary_type": "dataset",
        "id_field": "dataset_id",
    },
    {
        "filename": "algorithms.json",
        "primary_type": "algorithm",
        "id_field": "algorithm_id",
    },
    {
        "filename": "projects.json",
        "primary_type": "project",
        "id_field": "project_id",
    },
]


def backup_chromadb():
    """Create a safe backup of the ChromaDB directory if it exists."""
    if CHROMA_DIR.exists():
        try:
            if BACKUP_DIR.exists():
                shutil.rmtree(BACKUP_DIR)
            shutil.copytree(CHROMA_DIR, BACKUP_DIR)
            logger.info(f"ChromaDB backup created successfully at: {BACKUP_DIR}")
        except Exception as e:
            logger.warning(f"Failed to create ChromaDB backup: {e}")
    else:
        logger.info("No existing ChromaDB directory found to backup.")


def sanitize_metadata(meta: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure all metadata values are valid ChromaDB primitives (str, int, float, bool)."""
    sanitized = {}
    for k, v in meta.items():
        if v is None:
            sanitized[k] = ""
        elif isinstance(v, (str, int, float, bool)):
            sanitized[k] = v
        elif isinstance(v, (list, tuple)):
            sanitized[k] = ", ".join(str(item) for item in v if item is not None)
        elif isinstance(v, dict):
            # Skip nested dicts or serialize to json string
            continue
        else:
            sanitized[k] = str(v)
    return sanitized


def build_record_data(record: Dict[str, Any], primary_type: str) -> tuple[str, str, Dict[str, Any], bool]:
    """
    Extract deterministic ID, searchable text, and normalized metadata.
    Returns (doc_id, text, metadata, is_domain_fallback).
    """
    doc_id = str(record.get("id", "")).strip()
    if not doc_id:
        raise ValueError(f"Record is missing required 'id' field: {record}")

    orig_meta = record.get("original_metadata")
    if not isinstance(orig_meta, dict):
        orig_meta = {}

    # 1. Determine Title
    title = (
        record.get("title")
        or orig_meta.get("title")
        or orig_meta.get("name")
        or ""
    ).strip()

    # Special handling for untitled algorithms that have name in orig_meta
    if (not title or title.lower() == "untitled") and orig_meta.get("name"):
        title = str(orig_meta.get("name")).strip()

    if not title:
        title = f"Untitled {primary_type.capitalize()} {doc_id}"

    # 2. Determine Domain
    domain = (
        record.get("domain")
        or orig_meta.get("domain")
        or ""
    )
    domain_str = str(domain).strip() if domain is not None else ""

    is_domain_fallback = False
    if not domain_str:
        domain_str = "General AI"
        is_domain_fallback = True

    # 3. Base Metadata required on all records
    metadata: Dict[str, Any] = {
        "type": primary_type,
        "title": title,
        "domain": domain_str,
    }

    # 4. Source-specific metadata preservation
    year = record.get("year") or orig_meta.get("year") or ""
    if year:
        metadata["year"] = str(year).strip()

    url = record.get("url") or orig_meta.get("url") or ""
    if url:
        metadata["url"] = str(url).strip()

    if primary_type == "paper":
        metadata["paper_id"] = doc_id
        authors = record.get("authors") or orig_meta.get("authors") or ""
        if authors:
            metadata["authors"] = authors

    elif primary_type == "dataset":
        metadata["dataset_id"] = doc_id
        task = orig_meta.get("task") or ""
        if task:
            metadata["task"] = str(task).strip()

    elif primary_type == "algorithm":
        metadata["algorithm_id"] = doc_id
        name = orig_meta.get("name") or title
        metadata["name"] = str(name).strip()

        category = orig_meta.get("category") or ""
        if category:
            metadata["category"] = str(category).strip()

        complexity = orig_meta.get("complexity") or ""
        if complexity:
            metadata["complexity"] = str(complexity).strip()

        problem_types = orig_meta.get("problem_types") or ""
        if problem_types:
            metadata["problem_types"] = problem_types

        rec_apps = orig_meta.get("recommended_applications") or ""
        if rec_apps:
            metadata["recommended_applications"] = rec_apps

    elif primary_type == "project":
        metadata["project_id"] = doc_id
        difficulty = orig_meta.get("difficulty") or ""
        if difficulty:
            metadata["difficulty"] = str(difficulty).strip()

    # 5. Searchable Document Text
    original_doc = record.get("original_document")
    if original_doc and isinstance(original_doc, str) and original_doc.strip():
        text = original_doc.strip()
    else:
        # Fallback text construction
        abstract = record.get("abstract") or ""
        text_parts = [
            f"Type: {primary_type.capitalize()}",
            f"Title: {title}",
            f"Domain: {domain_str}",
        ]
        if abstract:
            text_parts.append(f"Abstract/Description: {abstract}")
        text = "\n\n".join(text_parts).strip()

    sanitized_meta = sanitize_metadata(metadata)
    return doc_id, text, sanitized_meta, is_domain_fallback


async def reindex_all(force_reembed: bool = False):
    print("=" * 70)
    print("CANONICAL ORGANIZED KNOWLEDGE REINDEXING PIPELINE")
    print("=" * 70)

    backup_chromadb()

    # Inspect current collection
    existing_count = collection.count()
    print(f"Current ChromaDB collection 'research_papers' count: {existing_count}")

    # Fetch existing embeddings cache from ChromaDB to avoid redundant API calls
    existing_embeddings = {}
    if existing_count > 0 and not force_reembed:
        print("Caching existing ChromaDB embeddings for fast and reliable indexing...")
        try:
            res = collection.get(include=["embeddings"])
            if res and res.get("ids") and res.get("embeddings") is not None:
                for doc_id, emb in zip(res["ids"], res["embeddings"]):
                    if emb is not None and len(emb) == 3072:
                        existing_embeddings[doc_id] = emb
            print(f"Cached {len(existing_embeddings)} valid existing embeddings.")
        except Exception as e:
            logger.warning(f"Could not load existing embeddings from ChromaDB: {e}")

    # Process all files
    total_processed = 0
    type_counts = {"paper": 0, "dataset": 0, "algorithm": 0, "project": 0}
    fallback_domain_count = 0
    fallback_records = []

    all_ids = []
    all_documents = []
    all_metadatas = []
    all_embeddings = []

    for cfg in SOURCE_CONFIGS:
        file_path = DATA_DIR / cfg["filename"]
        primary_type = cfg["primary_type"]

        if not file_path.exists():
            logger.error(f"Source file not found: {file_path}")
            continue

        with open(file_path, "r", encoding="utf-8") as f:
            records = json.load(f)

        print(f"\nProcessing {cfg['filename']} ({len(records)} records as type='{primary_type}')...")

        file_indexed = 0
        for record in records:
            doc_id, text, metadata, is_domain_fallback = build_record_data(record, primary_type)

            # Embedding resolution
            embedding = existing_embeddings.get(doc_id)
            if embedding is None or force_reembed:
                try:
                    embedding = await embedding_service.generate_embedding(text)
                    existing_embeddings[doc_id] = embedding
                except Exception as e:
                    logger.error(f"Failed to generate embedding for {doc_id}: {e}")
                    raise

            all_ids.append(doc_id)
            all_documents.append(text)
            all_metadatas.append(metadata)
            all_embeddings.append(embedding)

            type_counts[primary_type] += 1
            file_indexed += 1
            total_processed += 1

            if is_domain_fallback:
                fallback_domain_count += 1
                fallback_records.append((doc_id, metadata.get("title", "")))

        print(f"  -> Prepared {file_indexed} records for {primary_type}")

    print("\n" + "=" * 70)
    print(f"Upserting {len(all_ids)} records to ChromaDB in batches...")
    print("=" * 70)

    # Batch upsert to ChromaDB
    batch_size = 100
    for i in range(0, len(all_ids), batch_size):
        end_idx = min(i + batch_size, len(all_ids))
        batch_ids = all_ids[i:end_idx]
        batch_docs = all_documents[i:end_idx]
        batch_meta = all_metadatas[i:end_idx]
        batch_emb = all_embeddings[i:end_idx]

        collection.upsert(
            ids=batch_ids,
            documents=batch_docs,
            metadatas=batch_meta,
            embeddings=batch_emb,
        )
        print(f"Upserted batch {i + 1}-{end_idx} / {len(all_ids)}")

    final_count = collection.count()
    print("\n" + "=" * 70)
    print("REINDEXING SUMMARY")
    print("=" * 70)
    print(f"Previous ChromaDB Count : {existing_count}")
    print(f"Final ChromaDB Count    : {final_count}")
    print(f"Total Records Indexed   : {total_processed}")
    print(f"  - Papers              : {type_counts['paper']}")
    print(f"  - Datasets            : {type_counts['dataset']}")
    print(f"  - Algorithms          : {type_counts['algorithm']}")
    print(f"  - Projects            : {type_counts['project']}")
    print(f"Records with 'General AI' fallback domain: {fallback_domain_count}")
    if fallback_records:
        for fid, ftitle in fallback_records:
            print(f"    * {fid}: {ftitle}")
    print("=" * 70)

    return {
        "existing_count": existing_count,
        "final_count": final_count,
        "type_counts": type_counts,
        "fallback_domain_count": fallback_domain_count,
    }


if __name__ == "__main__":
    import asyncio
    force = "--force-reembed" in sys.argv
    asyncio.run(reindex_all(force_reembed=force))
