# scripts/verify_step2.py

import sys
import os
sys.path.insert(0, os.path.abspath("."))

import asyncio
import json
import chromadb
from app.services.project_service import project_service
from app.utils.domain_taxonomy import resolve_project_domain
from app.services.llm_service import llm_service


async def verify_step2():
    print("=" * 75)
    print("STEP 2 VERIFICATION — DOMAIN IDENTIFICATION & DOMAIN-AWARE PAPER RETRIEVAL")
    print("=" * 75)

    examples = [
        {
            "name": "1. Crop Disease Detection",
            "title": "AI-Based Crop Disease Detection",
            "description": "Build an AI system to detect diseases from crop leaf images using convolutional neural networks.",
            "domain": None,
        },
        {
            "name": "2. RAG Research Document Chatbot",
            "title": "Document QA Assistant",
            "description": "Build a chatbot that answers questions from research documents using RAG.",
            "domain": None,
        },
        {
            "name": "3. Explicit Computer Vision Domain",
            "title": "Autonomous Drone Navigation",
            "description": "Visual SLAM and obstacle avoidance for indoor aerial navigation.",
            "domain": "Computer_Vision",
        },
        {
            "name": "4. Unknown/Low-Confidence Idea",
            "title": "Miscellaneous Project",
            "description": "Do some miscellaneous stuff with various random things.",
            "domain": None,
        },
    ]

    for ex in examples:
        print(f"\n" + "-" * 75)
        print(f"EXAMPLE: {ex['name']}")
        print(f"Input Title       : {ex['title']}")
        print(f"Input Description : {ex['description']}")
        print(f"Supplied Domain   : {ex['domain']}")

        # 1. Domain Resolution Check
        canonical_domain, domain_source, was_gemini_called = await resolve_project_domain(
            title=ex["title"],
            description=ex["description"],
            supplied_domain=ex["domain"],
            llm_service=llm_service,
        )

        # 2. Knowledge Retrieval via ProjectService
        query = f"Project Title: {ex['title']}\nProject Description: {ex['description']}\nProject Domain: {canonical_domain}"
        knowledge = await project_service._retrieve_knowledge(
            query=query,
            domain=canonical_domain,
        )

        papers = knowledge.get("relevant_papers", [])
        retrieval_mode = knowledge.get("paper_retrieval_mode", "unknown")

        print(f"Detected / Normalized Domain : {canonical_domain}")
        print(f"Resolution Source            : {domain_source}")
        print(f"Was Gemini Called for Domain : {was_gemini_called}")
        print(f"Paper Retrieval Mode         : {retrieval_mode}")
        print(f"Number of Papers Retrieved   : {len(papers)}")
        print("Titles of Returned Papers    :")
        for idx, p in enumerate(papers, 1):
            meta = p.get("metadata", {})
            print(f"  {idx}. [{meta.get('domain', 'N/A')}] {meta.get('title')}")

    print("\n" + "=" * 75)
    print("CHROMADB INTEGRITY CHECK (Ensuring Step 1 records are completely unchanged)")
    print("=" * 75)

    client = chromadb.PersistentClient(path="./chroma_db")
    collection = client.get_or_create_collection(name="research_papers")

    total_count = collection.count()
    data = collection.get(include=["metadatas"])
    metas = data.get("metadatas", [])
    ids = data.get("ids", [])

    from collections import Counter
    type_counts = Counter()
    missing_type = 0
    missing_domain = 0
    missing_title = 0

    id_counts = Counter()
    for doc_id in ids:
        id_counts[doc_id] += 1
    duplicate_ids = sum(1 for c in id_counts.values() if c > 1)

    for m in metas:
        if not m:
            missing_type += 1
            missing_domain += 1
            missing_title += 1
            continue
        t = m.get("type")
        if not t:
            missing_type += 1
        else:
            type_counts[t] += 1

        if not m.get("domain"):
            missing_domain += 1
        if not m.get("title"):
            missing_title += 1

    print(f"Total ChromaDB Records : {total_count} (Expected: 616)")
    print(f"  - Papers             : {type_counts.get('paper', 0)} (Expected: 303)")
    print(f"  - Datasets           : {type_counts.get('dataset', 0)} (Expected: 145)")
    print(f"  - Algorithms         : {type_counts.get('algorithm', 0)} (Expected: 128)")
    print(f"  - Projects           : {type_counts.get('project', 0)} (Expected: 40)")
    print(f"Missing Type           : {missing_type}")
    print(f"Missing Domain         : {missing_domain}")
    print(f"Missing Title          : {missing_title}")
    print(f"Duplicate IDs          : {duplicate_ids}")

    assert total_count == 616
    assert type_counts["paper"] == 303
    assert type_counts["dataset"] == 145
    assert type_counts["algorithm"] == 128
    assert type_counts["project"] == 40
    assert missing_type == 0
    assert missing_domain == 0
    assert duplicate_ids == 0

    print("\nALL VERIFICATIONS PASSED SUCCESSFULLY!")
    print("=" * 75)


if __name__ == "__main__":
    asyncio.run(verify_step2())
