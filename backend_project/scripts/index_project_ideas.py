import asyncio
import json
from pathlib import Path

from app.services.vector_service import vector_service


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "project_ideas.json"


async def index_project_ideas():

    print("=" * 60)
    print("AI INNOVATION MENTOR - PROJECT IDEA INDEXING")
    print("=" * 60)

    if not DATA_FILE.exists():
        print(f"ERROR: File not found: {DATA_FILE}")
        return

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        projects = json.load(f)

    print(f"Found {len(projects)} project ideas")

    indexed = 0

    for project in projects:

        project_id = project["id"]

        # Create searchable text
        text = f"""
Title: {project["title"]}
Domain: {project["domain"]}
Problem Statement: {project["problem_statement"]}
Description: {project["description"]}
Technologies: {", ".join(project["technologies"])}
Algorithms: {", ".join(project["algorithms"])}
Difficulty: {project["difficulty"]}
Dataset: {project["dataset"]}
Requirements: {", ".join(project["requirements"])}
Expected Output: {project["expected_output"]}
"""

        metadata = {
            "type": "project",
            "project_id": project_id,
            "title": project["title"],
            "domain": project["domain"],
            "difficulty": project["difficulty"]
        }

        try:
            await vector_service.add_document(
                document_id=project_id,
                text=text.strip(),
                metadata=metadata
            )

            indexed += 1

            print(f"[{indexed}/{len(projects)}] Indexed: {project['title']}")

        except Exception as e:
            print(f"ERROR indexing {project_id}: {e}")

    print("-" * 60)
    print(f"Successfully indexed: {indexed}/{len(projects)}")
    print("=" * 60)
    print("PROJECT IDEA INDEXING COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(index_project_ideas())