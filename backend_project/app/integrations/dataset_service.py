import logging
import re
from typing import List, Dict, Any, Optional

from app.database import get_database

logger = logging.getLogger("app.integrations.dataset_service")


class DatasetService:
    """Integration service for dataset ingestion, listing, and search."""

    def __init__(self):
        # Fallback datasets used only when MongoDB is unavailable
        # or when the database collection is empty.
        self._seed_datasets = [
            {
                "id": "ds_201",
                "name": "ImageNet-1K",
                "description": (
                    "Large-scale computer vision dataset containing "
                    "over 1.2 million annotated images across 1000 categories. "
                    "Used for image classification and visual recognition."
                ),
                "domain": "Computer Vision",
                "task": "Image Classification",
                "size": "1.2 million+ images",
                "format": "Image files",
                "source": "Public research dataset",
                "source_url": "https://www.image-net.org/",
                "license": "Check source license before use",
                "tags": [
                    "object classification",
                    "image classification",
                    "computer vision",
                    "vision",
                    "benchmark"
                ],
                "recommended_algorithms": [
                    "CNN",
                    "ResNet",
                    "Transfer Learning"
                ],
                "recommended_projects": [
                    "Image Classification",
                    "Object Recognition"
                ],
                "uploaded_by": "Member 4"
            },
            {
                "id": "ds_202",
                "name": "SQuAD 2.0",
                "description": (
                    "Reading comprehension dataset consisting of questions "
                    "posed by crowdworkers on Wikipedia articles. "
                    "Used for natural language processing and question answering."
                ),
                "domain": "Natural Language Processing",
                "task": "Question Answering",
                "size": "Over 100,000 questions",
                "format": "JSON",
                "source": "Public research dataset",
                "source_url": (
                    "https://rajpurkar.github.io/SQuAD-explorer/"
                ),
                "license": "Check source license before use",
                "tags": [
                    "nlp",
                    "question answering",
                    "reading comprehension",
                    "natural language processing"
                ],
                "recommended_algorithms": [
                    "BERT",
                    "Transformers",
                    "Question Answering Models"
                ],
                "recommended_projects": [
                    "Question Answering System",
                    "Document Understanding"
                ],
                "uploaded_by": "Member 4"
            },
            {
                "id": "ds_203",
                "name": "COCO - Common Objects in Context",
                "description": (
                    "Large-scale computer vision dataset containing images "
                    "with annotations for object detection, image segmentation, "
                    "and image captioning."
                ),
                "domain": "Computer Vision",
                "task": "Object Detection and Segmentation",
                "size": "330,000+ images",
                "format": "Images and JSON annotations",
                "source": "Public research dataset",
                "source_url": "https://cocodataset.org/",
                "license": "Creative Commons Attribution 4.0",
                "tags": [
                    "image segmentation",
                    "semantic segmentation",
                    "object detection",
                    "image captioning",
                    "computer vision",
                    "image dataset"
                ],
                "recommended_algorithms": [
                    "CNN",
                    "YOLO",
                    "Mask R-CNN",
                    "U-Net"
                ],
                "recommended_projects": [
                    "Object Detection",
                    "Image Segmentation",
                    "Image Captioning"
                ],
                "uploaded_by": "Member 4"
            }
        ]

    async def list_datasets(
        self,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Retrieve datasets from MongoDB.

        If MongoDB is unavailable or the collection is empty,
        return the built-in seed datasets.
        """

        db = get_database()

        if db is not None:
            try:
                cursor = db.datasets.find().limit(limit)
                db_datasets = []

                async for document in cursor:
                    document["id"] = str(
                        document.get("_id", document.get("id"))
                    )
                    document.pop("_id", None)
                    db_datasets.append(document)

                if db_datasets:
                    return db_datasets

            except Exception as exc:
                logger.warning(
                    "Unable to retrieve datasets from MongoDB: %s",
                    exc
                )

        return self._seed_datasets[:limit]

    async def search_datasets(
        self,
        query: str = "",
        domain: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search datasets using keyword relevance and optional
        domain filtering.

        The search checks:
        - Dataset name
        - Description
        - Task
        - Tags
        - Domain
        - Source

        Results are sorted by relevance and limited to 10 datasets.
        """

        query = (query or "").strip().lower()
        domain = (domain or "").strip().lower()

        # Retrieve datasets from MongoDB
        all_datasets = []

        db = get_database()

        if db is not None:
            try:
                cursor = db.datasets.find()

                async for document in cursor:
                    document["id"] = str(
                        document.get("_id", document.get("id"))
                    )
                    document.pop("_id", None)
                    all_datasets.append(document)

            except Exception as exc:
                logger.warning(
                    "Unable to search datasets in MongoDB: %s",
                    exc
                )

        # Use fallback datasets if MongoDB is unavailable or empty
        if not all_datasets:
            all_datasets = self._seed_datasets.copy()

        # Apply domain filtering
        if domain:
            domain_filtered = []

            for dataset in all_datasets:
                dataset_domain = str(
                    dataset.get("domain", "")
                ).lower()

                if (
                    domain in dataset_domain
                    or dataset_domain in domain
                ):
                    domain_filtered.append(dataset)

            all_datasets = domain_filtered

        # If no query is provided, return the first 10 datasets
        if not query:
            return all_datasets[:10]

        # Normalize the query
        normalized_query = re.sub(
            r"[^a-zA-Z0-9\s]",
            " ",
            query
        )

        normalized_query = re.sub(
            r"\s+",
            " ",
            normalized_query
        ).strip()

        query_words = normalized_query.split()

        # Common words that do not help relevance
        stop_words = {
            "a",
            "an",
            "the",
            "for",
            "and",
            "or",
            "of",
            "to",
            "in",
            "on",
            "with",
            "dataset",
            "datasets",
            "data"
        }

        meaningful_words = [
            word
            for word in query_words
            if word not in stop_words
        ]

        if not meaningful_words:
            return all_datasets[:10]

        scored_results = []

        for dataset in all_datasets:
            name = str(
                dataset.get("name", "")
            ).lower()

            description = str(
                dataset.get("description", "")
            ).lower()

            task = str(
                dataset.get("task", "")
            ).lower()

            dataset_domain = str(
                dataset.get("domain", "")
            ).lower()

            source = str(
                dataset.get("source", "")
            ).lower()

            tags_value = dataset.get("tags", [])

            if isinstance(tags_value, list):
                tags = " ".join(
                    str(tag).lower()
                    for tag in tags_value
                )
            else:
                tags = str(tags_value).lower()

            # Recommended projects may also help search
            projects_value = dataset.get(
                "recommended_projects",
                []
            )

            if isinstance(projects_value, list):
                recommended_projects = " ".join(
                    str(project).lower()
                    for project in projects_value
                )
            else:
                recommended_projects = str(
                    projects_value
                ).lower()

            searchable_text = " ".join([
                name,
                description,
                task,
                dataset_domain,
                source,
                tags,
                recommended_projects
            ])

            score = 0
            matched_words = 0

            # Exact phrase matching gets the highest priority
            if normalized_query in name:
                score += 120

            if normalized_query in task:
                score += 100

            if normalized_query in tags:
                score += 90

            if normalized_query in description:
                score += 60

            if normalized_query in dataset_domain:
                score += 30

            if normalized_query in recommended_projects:
                score += 70

            # Individual word matching
            for word in meaningful_words:
                word_found = False

                if word in name:
                    score += 35
                    word_found = True

                if word in task:
                    score += 30
                    word_found = True

                if word in tags:
                    score += 25
                    word_found = True

                if word in description:
                    score += 12
                    word_found = True

                if word in dataset_domain:
                    score += 8
                    word_found = True

                if word in recommended_projects:
                    score += 20
                    word_found = True

                if word in source:
                    score += 3
                    word_found = True

                if word_found:
                    matched_words += 1

            # Do not include datasets with no matching words
            if matched_words == 0:
                continue

            # Bonus when all meaningful query words match
            if matched_words == len(meaningful_words):
                score += 80

            # Bonus when more than one word matches
            if matched_words > 1:
                score += 20

            scored_results.append({
                "score": score,
                "dataset": dataset
            })

        # Sort by highest relevance score
        scored_results.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        # Return only the top 10 datasets
        results = [
            item["dataset"]
            for item in scored_results[:10]
        ]

        return results

    async def add_dataset(
        self,
        dataset_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Add dataset metadata to MongoDB.

        If MongoDB is unavailable, store the dataset in the
        in-memory seed dataset list.
        """

        db = get_database()

        if db is not None:
            try:
                result = await db.datasets.insert_one(dataset_data)
                dataset_data["id"] = str(result.inserted_id)
                dataset_data.pop("_id", None)

                return dataset_data

            except Exception as exc:
                logger.error(
                    "Failed to insert dataset into MongoDB: %s",
                    exc
                )

        dataset_data["id"] = (
            f"ds_{len(self._seed_datasets) + 201}"
        )

        self._seed_datasets.append(dataset_data)

        return dataset_data


dataset_service = DatasetService()   