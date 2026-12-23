import json
import re
from pathlib import Path
from statistics import mean


BASE_DIR = Path(__file__).resolve().parent.parent

RESULTS_FILE = BASE_DIR / "data" / "evaluation_results.json"
GROUND_TRUTH_FILE = BASE_DIR / "data" / "evaluation_ground_truth.json"
OUTPUT_FILE = BASE_DIR / "data" / "baseline_metrics.json"


# ---------------------------------------------------------
# NORMALIZATION
# ---------------------------------------------------------

def normalize_name(value):
    """
    Normalize names/titles for reliable comparison.

    Handles:
    - uppercase/lowercase
    - underscores
    - hyphens
    - extra spaces
    - punctuation
    """

    if value is None:
        return ""

    value = str(value).strip().lower()

    value = value.replace("_", " ")
    value = value.replace("-", " ")

    value = re.sub(r"[^a-z0-9\s/]", " ", value)
    value = re.sub(r"\s+", " ", value)

    return value.strip()


# ---------------------------------------------------------
# EXTRACT RETRIEVED ITEMS
# ---------------------------------------------------------
def extract_retrieved(project_result, category):
    """
    Extract retrieved items from evaluation_results.json.

    Actual result keys:
    - retrieved_algorithms
    - retrieved_datasets
    - retrieved_papers
    - similar_projects
    """

    if category == "algorithms":
        items = project_result.get(
            "retrieved_algorithms",
            []
        )

        return [
            item.get("name", "")
            for item in items
            if item.get("name")
        ]

    if category == "datasets":
        items = project_result.get(
            "retrieved_datasets",
            []
        )

        return [
            item.get("name", "")
            for item in items
            if item.get("name")
        ]

    if category == "papers":
        items = project_result.get(
            "retrieved_papers",
            []
        )

        return [
            item.get("title", "")
            for item in items
            if item.get("title")
        ]

    if category == "similar_projects":
        items = project_result.get(
            "similar_projects",
            []
        )

        return [
            item.get("title", "")
            for item in items
            if item.get("title")
        ]

    return []

# ---------------------------------------------------------
# EXTRACT GROUND TRUTH
# ---------------------------------------------------------

GROUND_TRUTH_KEYS = {
    "algorithms": "relevant_algorithms",
    "datasets": "relevant_datasets",
    "papers": "relevant_papers",
    "similar_projects": "relevant_similar_projects",
}


def extract_ground_truth(project_ground_truth, category):
    key = GROUND_TRUTH_KEYS[category]

    return project_ground_truth.get(key, [])


# ---------------------------------------------------------
# RELEVANCE
# ---------------------------------------------------------

def is_relevant(item, ground_truth):
    """
    Check whether a retrieved item exists in ground truth.
    """

    normalized_item = normalize_name(item)

    normalized_truth = {
        normalize_name(x)
        for x in ground_truth
    }

    return normalized_item in normalized_truth


# ---------------------------------------------------------
# METRICS
# ---------------------------------------------------------

def hit_at_k(retrieved, ground_truth, k):
    """
    Hit@K:
    1 if at least one relevant item appears in top K.
    """

    if not ground_truth:
        return None

    top_k = retrieved[:k]

    for item in top_k:
        if is_relevant(item, ground_truth):
            return 1

    return 0


def precision_at_k(retrieved, ground_truth, k):
    """
    Precision@K:
    Relevant retrieved items in top K / K.

    If ground truth is empty, metric is N/A.
    """

    if not ground_truth:
        return None

    top_k = retrieved[:k]

    if not top_k:
        return 0.0

    relevant_count = sum(
        1
        for item in top_k
        if is_relevant(item, ground_truth)
    )

    denominator = min(k, len(top_k))

    return relevant_count / denominator


def recall_at_k(retrieved, ground_truth, k):
    """
    Recall@K:
    Relevant retrieved items in top K /
    number of relevant ground-truth items.
    """

    if not ground_truth:
        return None

    top_k = retrieved[:k]

    relevant_count = sum(
        1
        for item in top_k
        if is_relevant(item, ground_truth)
    )

    return relevant_count / len(ground_truth)


def f1_at_k(retrieved, ground_truth, k):
    """
    F1@K from Precision@K and Recall@K.
    """

    precision = precision_at_k(
        retrieved,
        ground_truth,
        k
    )

    recall = recall_at_k(
        retrieved,
        ground_truth,
        k
    )

    if precision is None or recall is None:
        return None

    if precision + recall == 0:
        return 0.0

    return (
        2 * precision * recall
        / (precision + recall)
    )


def reciprocal_rank(retrieved, ground_truth):
    """
    Mean Reciprocal Rank component.

    Returns:
    1/rank of first relevant result.

    Returns 0 when no relevant result exists.
    """

    if not ground_truth:
        return None

    for index, item in enumerate(retrieved, start=1):

        if is_relevant(item, ground_truth):
            return 1 / index

    return 0.0


# ---------------------------------------------------------
# CATEGORY METRICS
# ---------------------------------------------------------

def calculate_category_metrics(
    retrieved,
    ground_truth
):

    result = {
        "retrieved_count": len(retrieved),
        "ground_truth_count": len(ground_truth),
        "hit_at_1": hit_at_k(
            retrieved,
            ground_truth,
            1
        ),
        "hit_at_3": hit_at_k(
            retrieved,
            ground_truth,
            3
        ),
        "hit_at_5": hit_at_k(
            retrieved,
            ground_truth,
            5
        ),
        "precision_at_5": precision_at_k(
            retrieved,
            ground_truth,
            5
        ),
        "recall_at_5": recall_at_k(
            retrieved,
            ground_truth,
            5
        ),
        "f1_at_5": f1_at_k(
            retrieved,
            ground_truth,
            5
        ),
        "mrr": reciprocal_rank(
            retrieved,
            ground_truth
        )
    }

    return result


# ---------------------------------------------------------
# AGGREGATION
# ---------------------------------------------------------

def average_metric(records, metric):
    """
    Average metric while ignoring N/A values.
    """

    values = [
        record[metric]
        for record in records
        if record.get(metric) is not None
    ]

    if not values:
        return None

    return round(mean(values), 4)


def aggregate_category(category_records):

    metrics = [
        "hit_at_1",
        "hit_at_3",
        "hit_at_5",
        "precision_at_5",
        "recall_at_5",
        "f1_at_5",
        "mrr"
    ]

    result = {}

    for metric in metrics:
        result[metric] = average_metric(
            category_records,
            metric
        )

    return result


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():

    print("=" * 70)
    print("AI INNOVATION MENTOR - BASELINE RETRIEVAL METRICS")
    print("=" * 70)

    # -----------------------------------------------------
    # Load files
    # -----------------------------------------------------

    if not RESULTS_FILE.exists():

        print("ERROR:")
        print(f"Missing file: {RESULTS_FILE}")
        return

    if not GROUND_TRUTH_FILE.exists():

        print("ERROR:")
        print(f"Missing file: {GROUND_TRUTH_FILE}")
        return

    with open(
        RESULTS_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        results_data = json.load(file)

    with open(
        GROUND_TRUTH_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        ground_truth_data = json.load(file)

    evaluation_results = results_data.get(
        "results",
        []
    )

    ground_truth_projects = ground_truth_data.get(
        "projects",
        []
    )

    print(
        f"Evaluation projects: "
        f"{len(evaluation_results)}"
    )

    print(
        f"Ground-truth projects: "
        f"{len(ground_truth_projects)}"
    )

    print("-" * 70)

    # -----------------------------------------------------
    # Match projects by domain
    # -----------------------------------------------------

    ground_truth_by_domain = {
        project["domain"]: project
        for project in ground_truth_projects
    }

    domains = []

    detailed_results = []

    category_records = {
        "algorithms": [],
        "datasets": [],
        "papers": [],
        "similar_projects": []
    }

    # -----------------------------------------------------
    # Process every domain
    # -----------------------------------------------------

    for project_result in evaluation_results:

        domain = project_result.get(
            "domain",
            "Unknown"
        )

        domains.append(domain)

        ground_truth = ground_truth_by_domain.get(
            domain,
            {}
        )

        print()
        print(f"DOMAIN: {domain}")
        print(
            f"Project: "
            f"{project_result.get('title', 'Unknown')}"
        )

        domain_result = {
            "domain": domain,
            "title": project_result.get(
                "title",
                ""
            ),
            "categories": {}
        }

        for category in GROUND_TRUTH_KEYS:

            retrieved = extract_retrieved(
                project_result,
                category
            )

            expected = extract_ground_truth(
                ground_truth,
                category
            )

            metrics = calculate_category_metrics(
                retrieved,
                expected
            )

            domain_result["categories"][category] = {
                "retrieved": retrieved,
                "ground_truth": expected,
                "metrics": metrics
            }

            category_records[category].append(
                metrics
            )

            print(
                f"  {category}: "
                f"Hit@1={metrics['hit_at_1']} "
                f"Hit@3={metrics['hit_at_3']} "
                f"Hit@5={metrics['hit_at_5']} "
                f"P@5={metrics['precision_at_5']} "
                f"R@5={metrics['recall_at_5']} "
                f"F1@5={metrics['f1_at_5']} "
                f"MRR={metrics['mrr']}"
            )

        detailed_results.append(
            domain_result
        )

    # -----------------------------------------------------
    # Overall category metrics
    # -----------------------------------------------------

    overall = {}

    for category in category_records:

        overall[category] = aggregate_category(
            category_records[category]
        )

    # -----------------------------------------------------
    # Paper coverage analysis
    # -----------------------------------------------------

    paper_coverage = {}

    for project in ground_truth_projects:

        domain = project["domain"]

        expected_papers = project.get(
            "relevant_papers",
            []
        )

        paper_coverage[domain] = {
            "ground_truth_paper_count":
                len(expected_papers),
            "paper_evaluation_available":
                len(expected_papers) > 0
        }

    available_paper_domains = sum(
        1
        for item in paper_coverage.values()
        if item["paper_evaluation_available"]
    )

    total_domains = len(paper_coverage)

    # -----------------------------------------------------
    # Final output
    # -----------------------------------------------------

    output = {

        "evaluation_type":
            "baseline_retrieval_metrics",

        "source_results":
            "data/evaluation_results.json",

        "source_ground_truth":
            "data/evaluation_ground_truth.json",

        "domains_evaluated":
            domains,

        "total_domains":
            total_domains,

        "paper_evaluation_domains":
            available_paper_domains,

        "paper_coverage_note":
            "Domains with empty ground-truth paper lists "
            "are treated as N/A rather than zero accuracy.",

        "overall_metrics":
            overall,

        "per_domain":
            detailed_results,

        "paper_coverage":
            paper_coverage
    }

    # -----------------------------------------------------
    # Save
    # -----------------------------------------------------

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=2,
            ensure_ascii=False
        )

    # -----------------------------------------------------
    # Print summary
    # -----------------------------------------------------

    print()
    print("=" * 70)
    print("OVERALL BASELINE METRICS")
    print("=" * 70)

    for category, metrics in overall.items():

        print()
        print(category.upper())

        print(
            f"  Hit@1 : "
            f"{metrics['hit_at_1']}"
        )

        print(
            f"  Hit@3 : "
            f"{metrics['hit_at_3']}"
        )

        print(
            f"  Hit@5 : "
            f"{metrics['hit_at_5']}"
        )

        print(
            f"  P@5   : "
            f"{metrics['precision_at_5']}"
        )

        print(
            f"  R@5   : "
            f"{metrics['recall_at_5']}"
        )

        print(
            f"  F1@5  : "
            f"{metrics['f1_at_5']}"
        )

        print(
            f"  MRR   : "
            f"{metrics['mrr']}"
        )

    print()
    print("=" * 70)
    print("PAPER KNOWLEDGE-BASE COVERAGE")
    print("=" * 70)

    print(
        f"Domains with paper ground truth: "
        f"{available_paper_domains}/{total_domains}"
    )

    print(
        "Agriculture, Cybersecurity and Education "
        "are currently N/A for paper accuracy because "
        "their ground-truth paper lists are intentionally empty."
    )

    print()
    print("=" * 70)
    print("BASELINE METRICS CALCULATION COMPLETED")
    print("=" * 70)

    print(
        f"Results saved to:\n"
        f"{OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()
