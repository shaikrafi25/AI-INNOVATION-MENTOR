# scripts/test_api_reports.py
import urllib.request
import json
import os
import io
import docx
from pptx import Presentation

def test_reports():
    print("=" * 60)
    print("TESTING REPORT GENERATION ENDPOINTS (PDF, DOCX, PPTX)")
    print("=" * 60)

    # Load analysis data
    analysis_file = "app/tests/sample_analysis_step10.json"
    if not os.path.exists(analysis_file):
        print(f"Error: {analysis_file} not found.")
        return False

    with open(analysis_file, "r") as f:
        proj_data = json.load(f)

    title = proj_data.get("title", "")
    domain = proj_data.get("domain", "")
    print(f"Project Title: {title}")
    print(f"Domain: {domain}")

    report_payload = json.dumps({"project_data": proj_data}).encode("utf-8")
    headers = {
        "Content-Type": "application/json"
    }

    results = {}

    # 1. Test PDF
    print("\n--- 1. Testing POST /api/v1/project/report/pdf ---")
    req_pdf = urllib.request.Request(
        "http://127.0.0.1:8000/api/v1/project/report/pdf",
        data=report_payload,
        headers=headers,
        method="POST"
    )
    with urllib.request.urlopen(req_pdf) as resp_pdf:
        pdf_bytes = resp_pdf.read()
        pdf_mime = resp_pdf.headers.get("Content-Type", "")
        pdf_disp = resp_pdf.headers.get("Content-Disposition", "")
        pdf_size = len(pdf_bytes)

        is_valid_pdf = pdf_bytes.startswith(b"%PDF-")
        print(f"Status: {resp_pdf.status}")
        print(f"MIME: {pdf_mime}")
        print(f"Disposition: {pdf_disp}")
        print(f"Size: {pdf_size} bytes")
        print(f"Starts with %PDF-: {is_valid_pdf}")
        assert resp_pdf.status == 200, "PDF status must be 200"
        assert "application/pdf" in pdf_mime, f"Unexpected PDF MIME: {pdf_mime}"
        assert pdf_size > 5000, f"PDF file size too small: {pdf_size}"
        assert is_valid_pdf, "PDF signature check failed"
        results["pdf"] = {"status": "PASS", "size": pdf_size, "mime": pdf_mime}

    # 2. Test DOCX
    print("\n--- 2. Testing POST /api/v1/project/report/docx ---")
    req_docx = urllib.request.Request(
        "http://127.0.0.1:8000/api/v1/project/report/docx",
        data=report_payload,
        headers=headers,
        method="POST"
    )
    with urllib.request.urlopen(req_docx) as resp_docx:
        docx_bytes = resp_docx.read()
        docx_mime = resp_docx.headers.get("Content-Type", "")
        docx_disp = resp_docx.headers.get("Content-Disposition", "")
        docx_size = len(docx_bytes)

        # Parse with python-docx
        doc = docx.Document(io.BytesIO(docx_bytes))
        doc_text = " ".join([p.text for p in doc.paragraphs])
        table_count = len(doc.tables)
        print(f"Status: {resp_docx.status}")
        print(f"MIME: {docx_mime}")
        print(f"Disposition: {docx_disp}")
        print(f"Size: {docx_size} bytes")
        print(f"Paragraphs: {len(doc.paragraphs)}, Tables: {table_count}")
        print(f"Contains project title: {'Plant' in doc_text or 'Disease' in doc_text}")
        assert resp_docx.status == 200, "DOCX status must be 200"
        assert "wordprocessingml" in docx_mime or "docx" in docx_mime, f"Unexpected DOCX MIME: {docx_mime}"
        assert docx_size > 5000, f"DOCX file size too small: {docx_size}"
        assert len(doc.paragraphs) > 5, "DOCX content missing paragraphs"
        results["docx"] = {"status": "PASS", "size": docx_size, "mime": docx_mime, "paragraphs": len(doc.paragraphs)}

    # 3. Test PPTX
    print("\n--- 3. Testing POST /api/v1/project/report/pptx ---")
    req_pptx = urllib.request.Request(
        "http://127.0.0.1:8000/api/v1/project/report/pptx",
        data=report_payload,
        headers=headers,
        method="POST"
    )
    with urllib.request.urlopen(req_pptx) as resp_pptx:
        pptx_bytes = resp_pptx.read()
        pptx_mime = resp_pptx.headers.get("Content-Type", "")
        pptx_disp = resp_pptx.headers.get("Content-Disposition", "")
        pptx_size = len(pptx_bytes)

        prs = Presentation(io.BytesIO(pptx_bytes))
        slide_count = len(prs.slides)
        print(f"Status: {resp_pptx.status}")
        print(f"MIME: {pptx_mime}")
        print(f"Disposition: {pptx_disp}")
        print(f"Size: {pptx_size} bytes")
        print(f"Slide count: {slide_count}")
        assert resp_pptx.status == 200, "PPTX status must be 200"
        assert "presentationml" in pptx_mime or "pptx" in pptx_mime, f"Unexpected PPTX MIME: {pptx_mime}"
        assert pptx_size > 10000, f"PPTX file size too small: {pptx_size}"
        assert slide_count == 16, f"Expected 16 slides, got {slide_count}"
        results["pptx"] = {"status": "PASS", "size": pptx_size, "mime": pptx_mime, "slide_count": slide_count}

    print("\n" + "=" * 60)
    print("ALL 3 REPORT DOWNLOAD TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)
    return results

if __name__ == "__main__":
    test_reports()
