import asyncio
import json
from pathlib import Path

from app.database import db_manager, get_database


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PAPERS_FILE = BASE_DIR / "data" / "papers.json"


# MongoDB collection
COLLECTION_NAME = "research_papers"


# ============================================================
# IMPORT PAPERS
# ============================================================

async def import_papers():

    print("=" * 60)
    print("AI INNOVATION MENTOR - PAPER IMPORT")
    print("=" * 60)

    # --------------------------------------------------------
    # Check papers.json
    # --------------------------------------------------------

    if not PAPERS_FILE.exists():

        print("\nERROR: papers.json not found.")

        print(
            f"Expected location: "
            f"{PAPERS_FILE}"
        )

        return

    # --------------------------------------------------------
    # Read papers.json
    # --------------------------------------------------------

    try:

        with open(
            PAPERS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            papers = json.load(file)

    except Exception as e:

        print(
            "\nERROR: Could not read papers.json"
        )

        print(
            f"Reason: {e}"
        )

        return

    # --------------------------------------------------------
    # Basic JSON validation
    # --------------------------------------------------------

    if not isinstance(
        papers,
        list
    ):

        print(
            "\nERROR: papers.json must contain "
            "a JSON list."
        )

        return

    print(
        f"\nFound {len(papers)} papers "
        "in papers.json"
    )

    # --------------------------------------------------------
    # Check duplicate IDs inside JSON
    # --------------------------------------------------------

    paper_ids = [
        paper.get("id")
        for paper in papers
        if paper.get("id")
    ]

    duplicate_ids = {
        paper_id
        for paper_id in paper_ids
        if paper_ids.count(paper_id) > 1
    }

    if duplicate_ids:

        print(
            "\nERROR: Duplicate IDs found "
            "in papers.json:"
        )

        for paper_id in sorted(
            duplicate_ids
        ):

            print(
                f"  - {paper_id}"
            )

        print(
            "\nImport cancelled."
        )

        return

    # --------------------------------------------------------
    # Check duplicate titles
    # --------------------------------------------------------

    title_map = {}

    for paper in papers:

        title = (
            paper.get("title")
            or ""
        ).strip().lower()

        if title:

            title_map.setdefault(
                title,
                []
            ).append(
                paper.get("id")
            )

    duplicate_titles = {
        title: ids
        for title, ids in title_map.items()
        if len(ids) > 1
    }

    if duplicate_titles:

        print(
            "\nERROR: Duplicate titles found "
            "in papers.json:"
        )

        for title, ids in duplicate_titles.items():

            print(
                f"  - {title}"
            )

            print(
                f"    IDs: {ids}"
            )

        print(
            "\nImport cancelled."
        )

        return

    # --------------------------------------------------------
    # Connect to MongoDB
    # --------------------------------------------------------

    try:

        await db_manager.connect_to_database()

        db = get_database()

    except Exception as e:

        print(
            "\nERROR: MongoDB connection failed."
        )

        print(
            f"Reason: {e}"
        )

        return

    if db is None:

        print(
            "\nERROR: MongoDB connection failed."
        )

        print(
            "Make sure MongoDB is running."
        )

        return

    print(
        "\nMongoDB connection successful."
    )

    # --------------------------------------------------------
    # Get collection
    # --------------------------------------------------------

    collection = db[COLLECTION_NAME]

    # --------------------------------------------------------
    # Create unique ID index
    # --------------------------------------------------------

    try:

        await collection.create_index(
            "id",
            unique=True
        )

        print(
            "MongoDB ID index verified."
        )

    except Exception as e:

        print(
            "\nWARNING: Could not create "
            f"unique ID index: {e}"
        )

    # --------------------------------------------------------
    # Get existing papers
    # --------------------------------------------------------

    existing_papers = await collection.find(
        {},
        {
            "_id": 1,
            "id": 1
        }
    ).to_list(
        length=None
    )

    existing_ids = {
        paper.get("id")
        for paper in existing_papers
        if paper.get("id")
    }

    new_ids = set(paper_ids)

    print(
        f"\nExisting MongoDB papers: "
        f"{len(existing_ids)}"
    )

    print(
        f"Current JSON papers: "
        f"{len(new_ids)}"
    )

    # ========================================================
    # DELETE OBSOLETE PAPERS
    # ========================================================

    obsolete_ids = existing_ids - new_ids

    deleted = 0

    if obsolete_ids:

        print(
            "\nRemoving obsolete papers:"
        )

        for paper_id in sorted(
            obsolete_ids
        ):

            result = await collection.delete_one(
                {
                    "id": paper_id
                }
            )

            if result.deleted_count > 0:

                deleted += 1

                print(
                    f"✓ Deleted: {paper_id}"
                )

    else:

        print(
            "\nNo obsolete papers found."
        )

    # ========================================================
    # INSERT / UPDATE CURRENT PAPERS
    # ========================================================

    inserted = 0
    updated = 0
    skipped = 0

    print(
        "\nSynchronizing papers..."
    )

    for paper in papers:

        paper_id = paper.get("id")

        title = paper.get(
            "title",
            ""
        )

        # ----------------------------------------------------
        # Check ID
        # ----------------------------------------------------

        if not paper_id:

            print(
                "\nSkipping paper without ID:"
                f" {title}"
            )

            skipped += 1

            continue

        # ----------------------------------------------------
        # Check title
        # ----------------------------------------------------

        if not title:

            print(
                "\nSkipping paper without title:"
                f" {paper_id}"
            )

            skipped += 1

            continue

        # ----------------------------------------------------
        # Insert / Update
        # ----------------------------------------------------

        try:

            existing = await collection.find_one(
                {
                    "id": paper_id
                }
            )

            if existing:

                await collection.update_one(
                    {
                        "id": paper_id
                    },
                    {
                        "$set": paper
                    }
                )

                updated += 1

                print(
                    f"✓ Updated: {title}"
                )

            else:

                await collection.insert_one(
                    paper
                )

                inserted += 1

                print(
                    f"✓ Inserted: {title}"
                )

        except Exception as e:

            skipped += 1

            print(
                f"✗ Failed: {title}"
            )

            print(
                f"  Reason: {e}"
            )

    # ========================================================
    # VERIFY FINAL MONGODB COUNT
    # ========================================================

    final_count = await collection.count_documents(
        {}
    )

    final_ids = await collection.find(
        {},
        {
            "_id": 0,
            "id": 1
        }
    ).to_list(
        length=None
    )

    final_id_set = {
        paper.get("id")
        for paper in final_ids
        if paper.get("id")
    }

    missing_ids = new_ids - final_id_set

    unexpected_ids = (
        final_id_set - new_ids
    )

    # ========================================================
    # CLOSE MONGODB
    # ========================================================

    await db_manager.close_database_connection()

    # ========================================================
    # SUMMARY
    # ========================================================

    print(
        "\n" + "=" * 60
    )

    print(
        "PAPER IMPORT / SYNCHRONIZATION COMPLETE"
    )

    print(
        "=" * 60
    )

    print(
        f"JSON papers       : {len(papers)}"
    )

    print(
        f"Inserted          : {inserted}"
    )

    print(
        f"Updated           : {updated}"
    )

    print(
        f"Deleted obsolete  : {deleted}"
    )

    print(
        f"Skipped           : {skipped}"
    )

    print(
        f"MongoDB final     : {final_count}"
    )

    # ========================================================
    # FINAL VERIFICATION
    # ========================================================

    print(
        "\nMongoDB verification:"
    )

    if final_count == len(papers):

        print(
            "  ✓ MongoDB contains exactly "
            f"{len(papers)} papers"
        )

    else:

        print(
            "  ❌ MongoDB count mismatch"
        )

        print(
            f"     Expected: {len(papers)}"
        )

        print(
            f"     Found   : {final_count}"
        )

    if not missing_ids:

        print(
            "  ✓ No papers missing"
        )

    else:

        print(
            "  ❌ Missing paper IDs:"
        )

        for paper_id in sorted(
            missing_ids
        ):

            print(
                f"     - {paper_id}"
            )

    if not unexpected_ids:

        print(
            "  ✓ No obsolete papers remain"
        )

    else:

        print(
            "  ❌ Unexpected paper IDs:"
        )

        for paper_id in sorted(
            unexpected_ids
        ):

            print(
                f"     - {paper_id}"
            )

    if (
        final_count == len(papers)
        and not missing_ids
        and not unexpected_ids
        and skipped == 0
    ):

        print(
            "\n✓ MONGODB SYNCHRONIZATION "
            "SUCCESSFUL"
        )

    else:

        print(
            "\n⚠ MONGODB SYNCHRONIZATION "
            "REQUIRES ATTENTION"
        )

    print(
        "=" * 60
    )

    print()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    asyncio.run(
        import_papers()
    )