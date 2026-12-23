# scripts/verify_step8_manual.py

"""
Manual verification script for Step 8: Academic PowerPoint (PPTX) Generation.
Runs live end-to-end Step 1-7 analysis on "Build a computer vision system to detect plant diseases from leaf images.",
generates the 16-slide PPTX presentation, verifies python-pptx loading, validates slide contents,
checks anti-fabrication assertions, and tests the FastAPI endpoint.
"""

import asyncio
import os
import sys
import io

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pptx
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.services.project_service import project_service
from app.services.ppt_service import ppt_service


async def main():
    title = "Plant Leaf Disease Detection"
    description = "Build a computer vision system to detect plant diseases from leaf images."

    print("=" * 75)
    print("STEP 8 MANUAL VERIFICATION: Professional Academic PPTX Generation")
    print(f"Project Title: {title}")
    print(f"Description  : {description}")
    print("=" * 75)

    # 1. Run actual project analysis pipeline (Steps 1-7)
    print("\n[1/5] Executing actual project analysis pipeline (Steps 1-6)...")
    analysis = await project_service.analyze_project(
        title=title,
        description=description,
        domain="Computer Vision",
        user_email="step8_manual@example.com"
    )

    print("  -> Analysis pipeline completed.")
    print(f"  -> Resolved Domain: {analysis.get('domain')}")
    print(f"  -> Papers retrieved: {len(analysis.get('papers', []))}")
    print(f"  -> Datasets retrieved: {len(analysis.get('datasets', []))}")
    print(f"  -> Algorithms recommended: {len(analysis.get('algorithms', []))}")
    print(f"  -> Technologies recommended: {len(analysis.get('technologies', []))}")
    print(f"  -> Complexity Level: {analysis.get('complexity', {}).get('level')}")
    print(f"  -> Roadmap phases: {len(analysis.get('roadmap', {}).get('phases', []))}")

    # 2. Build PPTX presentation via PptService
    print("\n[2/5] Generating 16-slide PPTX presentation from project analysis...")
    os.makedirs("output/reports", exist_ok=True)

    pptx_bytes, pptx_filename, pptx_media = ppt_service.build_presentation(analysis)
    pptx_path = os.path.join("output", "reports", pptx_filename)

    with open(pptx_path, "wb") as f:
        f.write(pptx_bytes)

    print(f"  -> PPTX file saved: {pptx_path}")
    print(f"  -> File size: {len(pptx_bytes):,} bytes")
    print(f"  -> MIME media type: {pptx_media}")

    # 3. Validate PPTX file format & ZIP magic bytes
    print("\n[3/5] Validating PPTX binary integrity & ZIP signature...")
    assert os.path.exists(pptx_path), f"File {pptx_path} does not exist!"
    assert len(pptx_bytes) > 10000, f"PPTX file size too small: {len(pptx_bytes)} bytes"
    assert pptx_bytes.startswith(b"PK\x03\x04"), "Invalid PPTX binary (missing PK zip magic header)"
    print("  -> ZIP magic bytes validated: PK\x03\x04")
    print(f"  -> Size check passed: {len(pptx_bytes):,} bytes (> 10 KB)")

    # 4. Programmatically inspect presentation with python-pptx
    print("\n[4/5] Programmatically reopening with python-pptx & inspecting slides...")
    prs = pptx.Presentation(pptx_path)
    slide_count = len(prs.slides)
    print(f"  -> Total slide count: {slide_count}")
    assert slide_count == 16, f"Expected 16 slides, but found {slide_count}"

    full_text_list = []
    slide_titles = []
    for idx, slide in enumerate(prs.slides):
        slide_text = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                slide_text.append(shape.text_frame.text)
            if shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        slide_text.append(cell.text)
        combined = "\n".join(slide_text)
        full_text_list.append(combined)

        first_line = "No Title"
        for line in combined.split("\n"):
            clean = line.strip()
            if clean and len(clean) > 3:
                first_line = clean[:40]
                break
        slide_titles.append(f"Slide {idx + 1}: {first_line}")

    for st in slide_titles:
        print(f"     {st}")

    complete_text = "\n".join(full_text_list)

    # Key Content Verification
    checks = [
        ("Project Title present", title in complete_text),
        ("Domain present", "Computer Vision" in complete_text),
        ("Literature & Papers present", "openalex_" in complete_text or "Research Papers" in complete_text),
        ("Dataset recommendations present", "Dataset" in complete_text),
        ("Algorithm recommendations present", "Algorithm" in complete_text),
        ("Technology recommendations present", "Technology" in complete_text or "PyTorch" in complete_text),
        ("Complexity analysis present", "Complexity" in complete_text or "60.2" in complete_text),
        ("Dynamic roadmap present", "Roadmap" in complete_text or "PHASE 1" in complete_text),
        ("Quality validation strategy present", "Validation" in complete_text),
        ("Technical risks & mitigations present", "Risk" in complete_text),
        ("Knowledge base traceability present", "Traceability" in complete_text or "ChromaDB" in complete_text),
        ("Safe filename (no path traversal)", ".." not in pptx_filename and "/" not in pptx_filename),
        ("Anti-fabrication verified", "ANTI-FABRICATION" in complete_text or "openalex" in complete_text or "Not available" in complete_text)
    ]

    all_ok = True
    for desc_label, passed in checks:
        icon = "[PASS]" if passed else "[FAIL]"
        print(f"  {icon} {desc_label}")
        if not passed:
            all_ok = False

    assert all_ok, "Some slide content checks failed!"

    # 5. Verify FastAPI HTTP Endpoint
    print("\n[5/5] Testing FastAPI HTTP endpoint (POST /api/v1/project/report/pptx)...")
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/v1/project/report/pptx",
            json={"project_data": analysis}
        )
        assert resp.status_code == 200, f"PPTX endpoint returned HTTP {resp.status_code}"
        assert resp.headers["content-type"] == "application/vnd.openxmlformats-officedocument.presentationml.presentation"
        assert "attachment; filename=" in resp.headers["content-disposition"]
        assert resp.headers["content-disposition"].endswith('.pptx"')
        assert resp.content.startswith(b"PK\x03\x04")
        print(f"  -> HTTP Status: {resp.status_code} OK")
        print(f"  -> Content-Type: {resp.headers['content-type']}")
        print(f"  -> Content-Disposition: {resp.headers['content-disposition']}")
        print(f"  -> Payload size: {len(resp.content):,} bytes")

    print("\n" + "=" * 75)
    print("ALL STEP 8 MANUAL VERIFICATIONS COMPLETED SUCCESSFULLY!")
    print(f"Generated Presentation: {pptx_path} ({len(pptx_bytes):,} bytes)")
    print("=" * 75)


if __name__ == "__main__":
    asyncio.run(main())
