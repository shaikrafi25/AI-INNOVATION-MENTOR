#!/usr/bin/env python3
"""
Verification script for canonical ChromaDB index.
Tests:
1. Total records and counts by type
2. Missing type, domain, title counts
3. Duplicate ID check
4. Sample metadata for each type
5. Type-filtered retrieval via vector_service
6. Domain-filtered retrieval via vector_service
"""

import sys
import os
import json
import asyncio
from typing import Dict, Any, List

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.vector_db.chroma_db import client, collection
from app.services.vector_service import vector_service


async def verify_index():
    print("=" * 70)
    print("CANONICAL INDEX VERIFICATION REPORT")
    print("=" * 70)

    # 1. Inspect collection contents
    total_count = collection.count()
    print(f"\n1. TOTAL RECORDS IN CHROMADB: {total_count}")

    data = collection.get(include=["metadatas", "documents", "embeddings"])
    ids = data.get("ids", [])
    metadatas = data.get("metadatas", [])
    embeddings = data.get("embeddings", [])

    # Duplicate check
    id_counts = {}
    for doc_id in ids:
        id_counts[doc_id] = id_counts.get(doc_id, 0) + 1
    duplicate_ids = {k: v for k, v in id_counts.items() if v > 1}
    print(f"   DUPLICATE IDS COUNT: {len(duplicate_ids)}")

    # Type & metadata statistics
    type_counts = {"paper": 0, "dataset": 0, "algorithm": 0, "project": 0, "unknown/missing": 0}
    missing_type = 0
    missing_domain = 0
    missing_title = 0
    missing_embedding = 0

    samples_by_type = {"paper": [], "dataset": [], "algorithm": [], "project": []}

    for i, meta in enumerate(metadatas):
        doc_id = ids[i]
        emb = embeddings[i] if embeddings is not None and len(embeddings) > i else None

        if emb is None or len(emb) == 0:
            missing_embedding += 1

        if not meta:
            missing_type += 1
            missing_domain += 1
            missing_title += 1
            type_counts["unknown/missing"] += 1
            continue

        doc_type = meta.get("type")
        if not doc_type:
            missing_type += 1
            type_counts["unknown/missing"] += 1
        else:
            type_counts[doc_type] = type_counts.get(doc_type, 0) + 1

        doc_domain = meta.get("domain")
        if not doc_domain or str(doc_domain).strip() == "":
            missing_domain += 1

        doc_title = meta.get("title")
        if not doc_title or str(doc_title).strip() == "":
            missing_title += 1

        if doc_type in samples_by_type and len(samples_by_type[doc_type]) < 3:
            samples_by_type[doc_type].append({"id": doc_id, "metadata": meta})

    print(f"\n2. COUNTS BY TYPE:")
    print(f"   - Papers     : {type_counts.get('paper', 0)}")
    print(f"   - Datasets   : {type_counts.get('dataset', 0)}")
    print(f"   - Algorithms : {type_counts.get('algorithm', 0)}")
    print(f"   - Projects   : {type_counts.get('project', 0)}")
    print(f"   - Unknown    : {type_counts.get('unknown/missing', 0)}")

    print(f"\n3. METADATA INTEGRITY:")
    print(f"   - Missing 'type' count      : {missing_type}")
    print(f"   - Missing 'domain' count    : {missing_domain}")
    print(f"   - Missing 'title' count     : {missing_title}")
    print(f"   - Missing 'embeddings' count: {missing_embedding}")

    print(f"\n4. SAMPLE METADATA RECORDS:")
    for t, samples in samples_by_type.items():
        print(f"\n--- Sample {t.upper()} records ({len(samples)}) ---")
        for s in samples:
            print(f"  ID: {s['id']}")
            print(f"  Metadata: {json.dumps(s['metadata'], indent=4)}")

    print("\n" + "=" * 70)
    print("5. TESTING TYPE-FILTERED RETRIEVAL VIA VECTOR_SERVICE")
    print("=" * 70)

    test_queries = [
        ("paper", "deep learning neural networks image classification"),
        ("dataset", "plant disease leaf detection crop dataset"),
        ("algorithm", "convolutional neural network feature extraction"),
        ("project", "student performance prediction machine learning"),
    ]

    for doc_type, query in test_queries:
        print(f"\n-> Query for type='{doc_type}': '{query}'")
        results = await vector_service.search(
            query=query,
            n_results=3,
            document_type=doc_type,
        )
        returned_ids = results.get("ids", [[]])[0]
        returned_metas = results.get("metadatas", [[]])[0]
        print(f"   Retrieved {len(returned_ids)} results:")
        for r_id, r_meta in zip(returned_ids, returned_metas):
            print(f"     * ID: {r_id} | Type: {r_meta.get('type')} | Domain: {r_meta.get('domain')} | Title: {r_meta.get('title')}")

    print("\n" + "=" * 70)
    print("6. TESTING DOMAIN-FILTERED RETRIEVAL VIA VECTOR_SERVICE")
    print("=" * 70)

    domain_queries = [
        ("Agriculture", "dataset", "crop disease plant leaves"),
        ("Computer_Vision", "paper", "object detection convolutional network"),
        ("Healthcare_Medical_AI", "paper", "medical diagnosis patient imaging"),
        ("LLM_RAG", "paper", "large language model retrieval generation"),
        ("Natural Language Processing", "algorithm", "transformer attention language"),
        ("Machine Learning", "project", "prediction and classification models"),
    ]

    for domain, doc_type, query in domain_queries:
        print(f"\n-> Query for domain='{domain}', type='{doc_type}': '{query}'")
        results = await vector_service.search(
            query=query,
            n_results=3,
            document_type=doc_type,
            domain=domain,
        )
        returned_ids = results.get("ids", [[]])[0]
        returned_metas = results.get("metadatas", [[]])[0]
        print(f"   Retrieved {len(returned_ids)} results:")
        for r_id, r_meta in zip(returned_ids, returned_metas):
            print(f"     * ID: {r_id} | Type: {r_meta.get('type')} | Domain: {r_meta.get('domain')} | Title: {r_meta.get('title')}")

    print("\n" + "=" * 70)
    print("VERIFICATION COMPLETED SUCCESSFULLY")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(verify_index())
