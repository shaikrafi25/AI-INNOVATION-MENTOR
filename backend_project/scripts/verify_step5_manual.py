# scripts/verify_step5_manual.py

import asyncio
import json
from app.services.project_service import project_service

async def main():
    title = "Plant Leaf Disease Detection"
    description = "Build a computer vision system to detect plant diseases from leaf images."
    print("Running Step 5 manual verification...")
    print(f"Title: {title}")
    print(f"Description: {description}")
    
    try:
        result = await project_service.analyze_project(
            title=title,
            description=description,
            domain="Computer Vision",
            user_email="manual_tester@example.com"
        )
        
        print("\n--- RESULTS ---")
        print("Project ID:", result.get("project_id"))
        print("Domain:", result.get("domain"))
        print("Detected Domain:", result.get("detected_domain"))
        print("Papers count:", len(result.get("papers", [])))
        print("Datasets count:", len(result.get("datasets", [])))
        print("Algorithms count:", len(result.get("algorithms", [])))
        print("Technologies count:", len(result.get("technologies", [])))
        
        complexity = result.get("complexity")
        print("\n--- COMPLEXITY ESTIMATION ---")
        if complexity:
            print("Score:", complexity.get("score"))
            print("Level:", complexity.get("level"))
            print("Factors:")
            for f in complexity.get("factors", []):
                print(f"  - {f['factor']} (score={f['score']}, weight={f['weight']}): {f['reason']}")
            print("Estimated Effort:", json.dumps(complexity.get("estimated_effort"), indent=2))
            print("Key Challenges:", json.dumps(complexity.get("key_challenges"), indent=2))
            print("Assumptions:", json.dumps(complexity.get("assumptions"), indent=2))
            print("Limitations:", json.dumps(complexity.get("limitations"), indent=2))
            print("Evidence Traceability:", json.dumps(complexity.get("evidence"), indent=2))
        else:
            print("WARNING: Complexity field missing from result!")
            
    except Exception as e:
        print(f"Manual verification encountered exception: {e}")

if __name__ == "__main__":
    asyncio.run(main())
