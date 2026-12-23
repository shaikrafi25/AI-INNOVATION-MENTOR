# scripts/verify_step6_manual.py

import asyncio
import json
from app.services.project_service import project_service

async def main():
    title = "Plant Leaf Disease Detection"
    description = "Build a computer vision system to detect plant diseases from leaf images."
    print("=" * 60)
    print("Running Step 6 Manual Verification...")
    print(f"Title: {title}")
    print(f"Description: {description}")
    print("=" * 60)

    try:
        result = await project_service.analyze_project(
            title=title,
            description=description,
            domain="Computer Vision",
            user_email="step6_manual@example.com"
        )

        print("\n--- 1. GENERAL PROJECT INFO ---")
        print("Project ID:", result.get("project_id"))
        print("Domain:", result.get("domain"))
        print("Detected Domain:", result.get("detected_domain"))
        print("Papers retrieved:", len(result.get("papers", [])))
        print("Datasets retrieved:", len(result.get("datasets", [])))
        print("Algorithms retrieved:", len(result.get("algorithms", [])))
        print("Technologies recommended:", len(result.get("technologies", [])))

        print("\n--- 2. STEP 5 COMPLEXITY ESTIMATION ---")
        complexity = result.get("complexity", {})
        print("Complexity Score:", complexity.get("score"))
        print("Complexity Level:", complexity.get("level"))
        print("Estimated Effort:", json.dumps(complexity.get("estimated_effort"), indent=2))

        print("\n--- 3. STEP 6 DYNAMIC PROJECT ROADMAP ---")
        roadmap = result.get("roadmap", {})
        if not roadmap:
            print("ERROR: Roadmap missing from result!")
            return

        print("Project Goal:", roadmap.get("project_goal"))
        print("Total Estimated Duration:", roadmap.get("total_estimated_duration"))
        print("Total Estimated Hours:", roadmap.get("total_estimated_hours"))
        print("Roadmap Source:", roadmap.get("source"))

        print("\nPhases Count:", len(roadmap.get("phases", [])))
        for p in roadmap.get("phases", []):
            print(f"\n  [Phase {p.get('phase')}: {p.get('name')}]")
            print(f"    - Phase ID: {p.get('phase_id')}")
            print(f"    - Objective: {p.get('objective')}")
            print(f"    - Duration: {p.get('duration')} (Hours: {p.get('duration_hours')})")
            print(f"    - Tasks ({len(p.get('tasks', []))}):")
            for t in p.get("tasks", [])[:3]:
                print(f"        * {t}")
            print(f"    - Dependencies: {p.get('dependencies')}")
            print(f"    - Deliverables: {p.get('deliverables')}")
            print(f"    - Validation: {p.get('validation')}")
            print(f"    - Milestone: {p.get('milestone')}")

        print("\nMilestones ({0}):".format(len(roadmap.get("milestones", []))))
        for m in roadmap.get("milestones", [])[:4]:
            print(f"  * {m.get('milestone_id')}: {m.get('name')} (Target: {m.get('target_phase')})")

        print("\nDependencies Count:", len(roadmap.get("dependencies", [])))
        for dep in roadmap.get("dependencies", [])[:3]:
            print(f"  * {dep.get('from_phase')} -> {dep.get('to_phase')}: {dep.get('reason')}")

        print("\nRisks & Mitigations ({0}):".format(len(roadmap.get("risks", []))))
        for r in roadmap.get("risks", []):
            print(f"  * Risk: {r.get('risk')}")
            print(f"    Phase: {r.get('phase')} | Mitigation: {r.get('mitigation')}")

        print("\nEvidence Traceability:")
        print(json.dumps(roadmap.get("evidence"), indent=2))

        print("\n=== STEP 6 MANUAL VERIFICATION COMPLETED SUCCESSFULLY ===")

    except Exception as e:
        print(f"Manual verification encountered error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
