# scripts/test_api_analyze.py
import urllib.request
import json
import time

def test_analyze():
    payload = {
        "title": "Plant Leaf Disease Detection",
        "description": "Build a computer vision system to detect plant diseases from leaf images."
    }

    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    req = urllib.request.Request(
        "http://127.0.0.1:8000/api/v1/project/analyze",
        data=data,
        headers=headers,
        method="POST"
    )

    start = time.time()
    try:
        with urllib.request.urlopen(req) as resp:
            duration = time.time() - start
            body = json.loads(resp.read().decode("utf-8"))
            print(f"STATUS: {resp.status} (took {duration:.2f}s)")
            proj_data = body.get("data", {})
            print(f"Project ID: {proj_data.get('project_id')}")
            print(f"Domain: {proj_data.get('domain')}")
            print(f"Papers count: {len(proj_data.get('papers', []))}")
            print(f"Datasets count: {len(proj_data.get('datasets', []))}")
            print(f"Algorithms count: {len(proj_data.get('algorithms', []))}")
            print(f"Technologies count: {len(proj_data.get('technologies', []))}")
            comp = proj_data.get("complexity", {})
            print(f"Complexity: Score={comp.get('score')}, Level={comp.get('level')}")
            roadmap = proj_data.get("roadmap", {})
            print(f"Roadmap phases count: {len(roadmap.get('phases', []))}")

            with open("app/tests/sample_analysis_step10.json", "w") as f:
                json.dump(proj_data, f, indent=2)
            print("Saved sample_analysis_step10.json successfully.")
            return True, proj_data
    except urllib.error.HTTPError as e:
        duration = time.time() - start
        err_body = e.read().decode("utf-8")
        print(f"HTTP ERROR: {e.code} (took {duration:.2f}s)")
        print(f"Error Body: {err_body}")
        return False, err_body
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False, str(e)

if __name__ == "__main__":
    test_analyze()
