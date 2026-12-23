# scripts/verify_step7_manual.py

import asyncio
import os
import sys
import io

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import docx
from app.main import app
from httpx import AsyncClient, ASGITransport
from app.services.project_service import project_service
from app.services.report_service import report_service

async def main():
    title = "Plant Leaf Disease Detection"
    description = "Build a computer vision system to detect plant diseases from leaf images."
    print("=" * 70)
    print("STEP 7 MANUAL VERIFICATION: Professional Report Generation (PDF & DOCX)")
    print(f"Title: {title}")
    print(f"Description: {description}")
    print("=" * 70)

    # 1. Run actual project analysis pipeline (Steps 1-6)
    print("\n[1/5] Running actual project analysis pipeline (Steps 1-6)...")
    analysis = await project_service.analyze_project(
        title=title,
        description=description,
        domain="Computer Vision",
        user_email="step7_manual@example.com"
    )

    project_id = analysis.get("project_id", "step7_proj")
    print(f"  -> Project analyzed successfully.")
    print(f"  -> Domain: {analysis.get('domain')}")
    print(f"  -> Papers retrieved: {len(analysis.get('papers', []))}")
    print(f"  -> Datasets retrieved: {len(analysis.get('datasets', []))}")
    print(f"  -> Algorithms recommended: {len(analysis.get('algorithms', []))}")
    print(f"  -> Technologies recommended: {len(analysis.get('technologies', []))}")
    print(f"  -> Complexity Level: {analysis.get('complexity', {}).get('level')}")
    print(f"  -> Roadmap phases: {len(analysis.get('roadmap', {}).get('phases', []))}")

    # 2. Build PDF and DOCX reports via ReportService
    print("\n[2/5] Generating PDF and DOCX reports from normalized analysis...")
    os.makedirs("output/reports", exist_ok=True)

    pdf_bytes, pdf_filename, pdf_media = report_service.build_report(analysis, "pdf")
    docx_bytes, docx_filename, docx_media = report_service.build_report(analysis, "docx")

    pdf_path = os.path.join("output", "reports", pdf_filename)
    docx_path = os.path.join("output", "reports", docx_filename)

    with open(pdf_path, "wb") as f:
        f.write(pdf_bytes)

    with open(docx_path, "wb") as f:
        f.write(docx_bytes)

    print(f"  -> PDF generated: {pdf_path} ({len(pdf_bytes):,} bytes)")
    print(f"  -> DOCX generated: {docx_path} ({len(docx_bytes):,} bytes)")

    # 3. Validate PDF format and signatures
    print("\n[3/5] Validating PDF integrity and signatures...")
    assert os.path.exists(pdf_path), "PDF file does not exist on disk"
    assert len(pdf_bytes) > 5000, f"PDF file size too small: {len(pdf_bytes)} bytes"
    assert pdf_bytes.startswith(b"%PDF-"), "Invalid PDF signature (does not start with %PDF-)"
    print("  -> PDF Magic bytes validated: %PDF-")
    print(f"  -> PDF file size: {len(pdf_bytes):,} bytes - OK")

    # 4. Validate DOCX format, structure, and text content
    print("\n[4/5] Validating DOCX structure and text content...")
    assert os.path.exists(docx_path), "DOCX file does not exist on disk"
    assert len(docx_bytes) > 2000, f"DOCX file size too small: {len(docx_bytes)} bytes"
    assert docx_bytes.startswith(b"PK\x03\x04"), "Invalid DOCX signature (does not start with PK zip header)"
    print("  -> DOCX Magic bytes validated: PK zip header")

    doc = docx.Document(docx_path)
    full_text = "\n".join([p.text for p in doc.paragraphs])
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                full_text += "\n" + cell.text

    # Verify key sections and actual content
    checks = [
        ("Project Title", title in full_text),
        ("Project Description / Objective", "leaf images" in full_text or "detect plant diseases" in full_text),
        ("Domain Identification", "Computer Vision" in full_text),
        ("Executive Summary", "Executive Summary" in full_text),
        ("Complexity Analysis", "Complexity" in full_text),
        ("Dynamic Roadmap", "Roadmap" in full_text or "Phases" in full_text),
        ("Validation Strategy", "Validation" in full_text),
        ("Risks & Mitigations", "Risk" in full_text),
        ("Knowledge Base Traceability", "Traceability" in full_text or "Provenance" in full_text),
        ("Safe filename", ".." not in pdf_filename and ".." not in docx_filename)
    ]

    all_passed = True
    for label, status in checks:
        icon = "[PASS]" if status else "[FAIL]"
        print(f"  {icon} {label}")
        if not status:
            all_passed = False

    assert all_passed, "Some content verification checks failed in generated report!"

    # 5. Verify FastAPI HTTP Endpoints
    print("\n[5/5] Testing FastAPI HTTP endpoints (POST /api/v1/project/report/pdf & docx)...")
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Test PDF endpoint
        resp_pdf = await client.post(
            "/api/v1/project/report/pdf",
            json={"project_data": analysis}
        )
        assert resp_pdf.status_code == 200, f"PDF endpoint returned status {resp_pdf.status_code}"
        assert resp_pdf.headers["content-type"] == "application/pdf"
        assert "attachment; filename=" in resp_pdf.headers["content-disposition"]
        assert resp_pdf.content.startswith(b"%PDF-")
        print(f"  -> POST /api/v1/project/report/pdf: HTTP 200 OK | Content-Type: {resp_pdf.headers['content-type']}")

        # Test DOCX endpoint
        resp_docx = await client.post(
            "/api/v1/project/report/docx",
            json={"project_data": analysis}
        )
        assert resp_docx.status_code == 200, f"DOCX endpoint returned status {resp_docx.status_code}"
        assert resp_docx.headers["content-type"] == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        assert "attachment; filename=" in resp_docx.headers["content-disposition"]
        assert resp_docx.content.startswith(b"PK\x03\x04")
        print(f"  -> POST /api/v1/project/report/docx: HTTP 200 OK | Content-Type: {resp_docx.headers['content-type']}")

    print("\n" + "=" * 70)
    print("ALL STEP 7 MANUAL VERIFICATIONS COMPLETED SUCCESSFULLY!")
    print(f"  - PDF File: {pdf_path} ({len(pdf_bytes):,} bytes)")
    print(f"  - DOCX File: {docx_path} ({len(docx_bytes):,} bytes)")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
