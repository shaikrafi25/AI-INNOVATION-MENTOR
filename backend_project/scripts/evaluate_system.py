import json
import time
from datetime import datetime
from pathlib import Path

import requests


API_URL = "http://127.0.0.1:8000/api/v1/project/analyze"

# Paste a NEW valid JWT token here before running.
# Do NOT share the token with me.
JWT_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3ODg5NTM5MjIsInN1YiI6ImRlZXBpa2FAZXhhbXBsZS5jb20ifQ.Ymo-J7b-BfsXX9x_yvRofObDlIbbyguP7Bh3Xumi89M"


TEST_PROJECTS = [
    {
        "domain": "Computer Vision",
        "title": "AI-Based Traffic Sign Recognition",
        "description": (
            "A computer vision system that detects and classifies "
            "traffic signs from road images using deep learning."
        ),
    },
    {
        "domain": "Agriculture",
        "title": "AI-Based Crop Disease Detection",
        "description": (
            "A computer vision system that detects and classifies "
            "crop diseases from leaf images using deep learning."
        ),
    },
    {
        "domain": "Healthcare AI",
        "title": "AI-Based Heart Disease Prediction",
        "description": (
            "A machine learning system that predicts the risk of "
            "heart disease using patient clinical and medical data."
        ),
    },
    {
        "domain": "Cybersecurity",
        "title": "AI-Based Network Intrusion Detection System",
        "description": (
            "A machine learning system that detects malicious network "
            "traffic and identifies different types of cyber attacks "
            "using network flow features."
        ),
    },
    {
        "domain": "Education",
        "title": "AI-Based Student Performance Prediction",
        "description": (
            "A machine learning system that predicts student academic "
            "performance using attendance, study habits, previous grades, "
            "and other educational factors."
        ),
    },
    {
        "domain": "Generative AI",
        "title": "RAG-Based Research Paper Assistant",
        "description": (
            "A generative AI system that uses retrieval augmented "
            "generation to retrieve relevant research papers, understand "
            "their content, and provide grounded summaries and answers "
            "to student queries."
        ),
    },
]


def calculate_retrieval_metrics(result):
    """
    Calculate simple baseline retrieval metrics.

    These are NOT final research metrics.
    They provide an initial measurable baseline.
    """

    algorithms = result.get("algorithms", [])
    datasets = result.get("datasets", [])
    papers = result.get("papers", [])
    similar_projects = result.get("similar_projects", [])

    algorithm_scores = [
        item.get("relevance_score")
        for item in algorithms
        if isinstance(item.get("relevance_score"), (int, float))
    ]

    metrics = {
        "algorithm_count": len(algorithms),
        "dataset_count": len(datasets),
        "paper_count": len(papers),
        "similar_project_count": len(similar_projects),
        "average_algorithm_relevance": (
            round(sum(algorithm_scores) / len(algorithm_scores), 4)
            if algorithm_scores
            else 0
        ),
        "top_algorithm_relevance": (
            round(max(algorithm_scores), 4)
            if algorithm_scores
            else 0
        ),
        "algorithm_relevance_above_0_5": sum(
            1 for score in algorithm_scores if score >= 0.5
        ),
        "algorithm_relevance_above_0_7": sum(
            1 for score in algorithm_scores if score >= 0.7
        ),
    }

    return metrics


def analyze_project(project, headers):
    """
    Send one project to the real FastAPI endpoint.
    """

    start_time = time.perf_counter()

    response = requests.post(
        API_URL,
        headers=headers,
        json={
            "title": project["title"],
            "description": project["description"],
            "domain": project["domain"],
        },
        timeout=120,
    )

    elapsed = time.perf_counter() - start_time

    if response.status_code != 200:
        return {
            "domain": project["domain"],
            "title": project["title"],
            "status_code": response.status_code,
            "success": False,
            "response_time_seconds": round(elapsed, 3),
            "error": response.text,
        }

    body = response.json()
    data = body.get("data", {})

    analysis = data.get("analysis", {})

    metrics = calculate_retrieval_metrics(data)

    return {
        "domain": project["domain"],
        "title": project["title"],
        "success": True,
        "status_code": response.status_code,
        "response_time_seconds": round(elapsed, 3),

        "feasibility_score": analysis.get(
            "feasibility_score"
        ),

        "recommended_models": analysis.get(
            "recommended_models", []
        ),

        "recommended_datasets": [
            item.get("name")
            for item in analysis.get(
                "recommended_datasets", []
            )
        ],

        "research_guidance_count": len(
            analysis.get("research_guidance", [])
        ),

        "risk_count": len(
            analysis.get("risk_analysis", [])
        ),

        "improvement_count": len(
            analysis.get("improvements", [])
        ),

        "retrieval_metrics": metrics,

        "retrieved_algorithms": [
            {
                "name": item.get("metadata", {}).get(
                    "name"
                ),
                "relevance_score": item.get(
                    "relevance_score"
                ),
                "distance": item.get("distance"),
            }
            for item in data.get("algorithms", [])
        ],

        "retrieved_datasets": [
            {
                "name": item.get("metadata", {}).get(
                    "title"
                ),
                "distance": item.get("distance"),
            }
            for item in data.get("datasets", [])
        ],

        "retrieved_papers": [
            {
                "title": item.get("metadata", {}).get(
                    "title"
                ),
                "year": item.get("metadata", {}).get(
                    "year"
                ),
                "domain": item.get("metadata", {}).get(
                    "domain"
                ),
                "distance": item.get("distance"),
            }
            for item in data.get("papers", [])
        ],

        "similar_projects": [
            {
                "title": item.get("metadata", {}).get(
                    "title"
                ),
                "domain": item.get("metadata", {}).get(
                    "domain"
                ),
                "distance": item.get("distance"),
            }
            for item in data.get(
                "similar_projects", []
            )
        ],
    }


def main():
    print("=" * 70)
    print("AI INNOVATION MENTOR - BASELINE EVALUATION")
    print("=" * 70)

    if JWT_TOKEN == "PASTE_YOUR_NEW_TOKEN_HERE":
        print()
        print("ERROR: Please add a fresh JWT token.")
        print()
        print("Get a new token from:")
        print("POST /api/v1/auth/login")
        print()
        return

    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {JWT_TOKEN}",
        "Content-Type": "application/json",
    }

    results = []

    total_start = time.perf_counter()

    for index, project in enumerate(
        TEST_PROJECTS,
        start=1,
    ):
        print()
        print("-" * 70)
        print(
            f"[{index}/{len(TEST_PROJECTS)}] "
            f"{project['domain']}"
        )
        print(
            f"Project: {project['title']}"
        )
        print("-" * 70)

        result = analyze_project(
            project,
            headers,
        )

        results.append(result)

        if result["success"]:
            print("Status: SUCCESS")
            print(
                f"HTTP Status: "
                f"{result['status_code']}"
            )
            print(
                f"Response Time: "
                f"{result['response_time_seconds']} seconds"
            )
            print(
                f"Feasibility Score: "
                f"{result['feasibility_score']}"
            )

            print(
                "Recommended Models:"
            )
            for model in result[
                "recommended_models"
            ]:
                print(f"  - {model}")

            metrics = result[
                "retrieval_metrics"
            ]

            print(
                f"Algorithms Retrieved: "
                f"{metrics['algorithm_count']}"
            )
            print(
                f"Datasets Retrieved: "
                f"{metrics['dataset_count']}"
            )
            print(
                f"Papers Retrieved: "
                f"{metrics['paper_count']}"
            )
            print(
                f"Similar Projects: "
                f"{metrics['similar_project_count']}"
            )

            print(
                "Top Algorithms:"
            )

            for algorithm in result[
                "retrieved_algorithms"
            ][:3]:
                print(
                    f"  - "
                    f"{algorithm['name']} "
                    f"("
                    f"{algorithm['relevance_score']}"
                    f")"
                )

        else:
            print("Status: FAILED")
            print(
                f"HTTP Status: "
                f"{result['status_code']}"
            )
            print(
                f"Error: "
                f"{result['error']}"
            )

    total_elapsed = (
        time.perf_counter()
        - total_start
    )

    successful = sum(
        1
        for result in results
        if result["success"]
    )

    failed = len(results) - successful

    successful_times = [
        result["response_time_seconds"]
        for result in results
        if result["success"]
    ]

    average_response_time = (
        sum(successful_times)
        / len(successful_times)
        if successful_times
        else 0
    )

    average_feasibility = (
        sum(
            result["feasibility_score"]
            for result in results
            if result["success"]
            and isinstance(
                result["feasibility_score"],
                (int, float),
            )
        )
        / successful
        if successful
        else 0
    )

    summary = {
        "evaluation_type": "baseline",
        "evaluation_date": datetime.now().isoformat(),
        "api_url": API_URL,
        "total_projects": len(TEST_PROJECTS),
        "successful_projects": successful,
        "failed_projects": failed,
        "success_rate": round(
            successful / len(TEST_PROJECTS) * 100,
            2,
        ),
        "average_response_time_seconds": round(
            average_response_time,
            3,
        ),
        "total_execution_time_seconds": round(
            total_elapsed,
            3,
        ),
        "average_feasibility_score": round(
            average_feasibility,
            2,
        ),
        "results": results,
    }

    output_path = Path(
        "data/evaluation_results.json"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        output_path,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            summary,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print()
    print("=" * 70)
    print("BASELINE EVALUATION COMPLETED")
    print("=" * 70)

    print(
        f"Total Projects: {len(TEST_PROJECTS)}"
    )
    print(
        f"Successful: {successful}"
    )
    print(
        f"Failed: {failed}"
    )
    print(
        f"Success Rate: "
        f"{summary['success_rate']}%"
    )
    print(
        f"Average Response Time: "
        f"{summary['average_response_time_seconds']} seconds"
    )
    print(
        f"Average Feasibility Score: "
        f"{summary['average_feasibility_score']}"
    )

    print()
    print(
        f"Results saved to:"
    )
    print(
        f"{output_path}"
    )

    print("=" * 70)


if __name__ == "__main__":
    main()