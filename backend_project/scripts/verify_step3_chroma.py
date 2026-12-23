# scripts/verify_step3_chroma.py

import sys
from collections import Counter
import chromadb

client = chromadb.PersistentClient(path="./chroma_db")
collections = client.list_collections()
coll = client.get_collection("research_papers")
total = coll.count()

data = coll.get(include=["metadatas"])
ids = data["ids"]
metas = data["metadatas"]

types = Counter(m.get("type") for m in metas)
missing_type = sum(1 for m in metas if not m.get("type"))
missing_domain = sum(1 for m in metas if not m.get("domain"))
missing_title = sum(1 for m in metas if not (m.get("title") or m.get("name")))
duplicate_ids = len(ids) - len(set(ids))

print("=== CHROMADB INTEGRITY REPORT ===")
print(f"Total records: {total}")
print(f"Papers: {types.get('paper', 0)}")
print(f"Datasets: {types.get('dataset', 0)}")
print(f"Algorithms: {types.get('algorithm', 0)}")
print(f"Projects: {types.get('project', 0)}")
print(f"Missing type: {missing_type}")
print(f"Missing domain: {missing_domain}")
print(f"Missing title: {missing_title}")
print(f"Duplicate IDs: {duplicate_ids}")

assert total == 616, f"Expected 616 records, found {total}"
assert types.get("paper") == 303, f"Expected 303 papers, found {types.get('paper')}"
assert types.get("dataset") == 145, f"Expected 145 datasets, found {types.get('dataset')}"
assert types.get("algorithm") == 128, f"Expected 128 algorithms, found {types.get('algorithm')}"
assert types.get("project") == 40, f"Expected 40 projects, found {types.get('project')}"
assert missing_type == 0, f"Expected 0 missing type, found {missing_type}"
assert missing_domain == 0, f"Expected 0 missing domain, found {missing_domain}"
assert missing_title == 0, f"Expected 0 missing title, found {missing_title}"
assert duplicate_ids == 0, f"Expected 0 duplicate IDs, found {duplicate_ids}"

print("=== ALL CHROMADB INTEGRITY CHECKS PASSED PERFECTLY ===")
