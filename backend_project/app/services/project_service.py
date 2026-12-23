import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

from app.services.rag_service import rag_service
from app.services.vector_service import vector_service
from app.services.llm_service import llm_service
from app.services.complexity_service import complexity_service
from app.database import get_database
from app.utils.domain_taxonomy import (
    normalize_domain,
    get_chromadb_domain_filter,
    resolve_project_domain,
)


logger = logging.getLogger("app.services.project")

_in_memory_projects: List[dict] = []


class ProjectService:
    """
    Main AI Innovation Mentor project service.

    Responsibilities:

    1. Retrieve similar project ideas
    2. Retrieve suitable algorithms
    3. Retrieve relevant datasets
    4. Retrieve relevant research papers
    5. Generate AI project analysis
    6. Generate project roadmap
    7. Store project history in MongoDB
    """

    # ============================================================
    # PAPER DOMAIN MAPPING
    # ============================================================

    PAPER_DOMAIN_MAP = {
        "Healthcare AI": "Healthcare_Medical_AI",
        "Computer Vision": "Computer_Vision",
        "Generative AI": "LLM_RAG",
    }

    # ============================================================
    # ALGORITHM RELEVANCE SCORING
    # ============================================================

    @staticmethod
    def _calculate_algorithm_score(
        result: Dict[str, Any],
        query: str,
        domain: str
    ) -> float:
        """
        Calculate an explicit relevance score for an algorithm.

        The score combines:

        1. Semantic similarity
        2. Domain/application relevance
        3. Problem-type relevance
        4. Direct application overlap
        5. Domain/task-specific suitability

        Healthcare projects are handled in a task-aware way:

        - Tabular clinical prediction:
            Random Forest
            XGBoost
            Logistic Regression

        - Medical image tasks:
            CNN
            ResNet
            Transfer Learning
        """

        metadata = result.get(
            "metadata",
            {}
        )

        content = result.get(
            "content",
            ""
        )

        distance = result.get(
            "distance"
        )

        # --------------------------------------------------------
        # Semantic similarity
        # --------------------------------------------------------

        if distance is None:

            semantic_score = 0.0

        else:

            semantic_score = 1.0 / (
                1.0 + float(distance)
            )

        # --------------------------------------------------------
        # Normalize text
        # --------------------------------------------------------

        query_text = query.lower()

        domain_text = domain.lower()

        algorithm_name = str(
            metadata.get(
                "name",
                ""
            )
        ).lower()

        category = str(
            metadata.get(
                "category",
                ""
            )
        ).lower()

        problem_types = str(
            metadata.get(
                "problem_types",
                ""
            )
        ).lower()

        applications = str(
            metadata.get(
                "recommended_applications",
                ""
            )
        ).lower()

        content_text = content.lower()

        # --------------------------------------------------------
        # Domain relevance
        # --------------------------------------------------------

        domain_score = 0.0

        domain_keywords = []

        if domain == "Computer Vision":

            domain_keywords = [
                "computer vision",
                "image",
                "image classification",
                "image recognition",
                "object detection",
                "traffic sign",
                "medical image",
                "plant disease"
            ]

        elif domain in ("Healthcare AI", "Healthcare / Medical AI"):

            domain_keywords = [
                "healthcare",
                "medical",
                "medical image",
                "disease",
                "diagnosis",
                "patient",
                "clinical",
                "clinical data",
                "health prediction",
                "risk prediction"
            ]

        elif domain == "Cybersecurity":

            domain_keywords = [
                "cybersecurity",
                "network",
                "intrusion",
                "anomaly",
                "fraud",
                "security"
            ]

        elif domain == "Education":

            domain_keywords = [
                "education",
                "student",
                "academic",
                "learning",
                "performance"
            ]

        elif domain in ("Generative AI", "LLM / RAG"):

            domain_keywords = [
                "generative ai",
                "llm",
                "language model",
                "rag",
                "retrieval",
                "document analysis",
                "question answering"
            ]

        elif domain == "Natural Language Processing":

            domain_keywords = [
                "nlp",
                "natural language",
                "text",
                "sentiment",
                "translation",
                "summarization",
                "classification"
            ]

        elif domain == "Agriculture":

            domain_keywords = [
                "agriculture",
                "plant",
                "crop",
                "disease detection",
                "leaf",
                "farming"
            ]

        for keyword in domain_keywords:

            if keyword in applications:

                domain_score += 1.0

            elif keyword in content_text:

                domain_score += 0.5

        if domain_score > 1.0:

            domain_score = 1.0

        # --------------------------------------------------------
        # Problem/task relevance
        # --------------------------------------------------------

        task_score = 0.0

        task_keywords = [
            "classification",
            "recognition",
            "detection",
            "prediction",
            "regression",
            "clustering",
            "anomaly",
            "intrusion",
            "text",
            "image",
            "question answering",
            "recommendation",
            "semantic search",
            "document analysis",
            "risk prediction",
            "medical diagnosis",
            "disease prediction",
            "clinical prediction"
        ]

        for keyword in task_keywords:

            if keyword in query_text:

                if keyword in problem_types:

                    task_score += 0.20

                elif keyword in content_text:

                    task_score += 0.10

        if task_score > 1.0:

            task_score = 1.0

        # --------------------------------------------------------
        # Direct application match
        # --------------------------------------------------------

        application_score = 0.0

        if applications:

            query_words = set(
                query_text.replace(
                    ",",
                    " "
                ).replace(
                    ".",
                    " "
                ).split()
            )

            application_words = set(
                applications.replace(
                    ",",
                    " "
                ).split()
            )

            common_words = (
                query_words &
                application_words
            )

            meaningful_words = {
                word
                for word in common_words
                if len(word) >= 4
            }

            if meaningful_words:

                application_score = min(
                    1.0,
                    len(meaningful_words) * 0.15
                )

        # ========================================================
        # HEALTHCARE TASK TYPE DETECTION
        # ========================================================

        tabular_healthcare_keywords = [
            "patient data",
            "patient clinical data",
            "clinical data",
            "medical data",
            "health data",
            "healthcare data",
            "patient records",
            "clinical records",
            "medical records",
            "age",
            "blood pressure",
            "blood sugar",
            "cholesterol",
            "heart disease",
            "heart disease prediction",
            "disease prediction",
            "disease risk",
            "risk prediction",
            "risk of disease",
            "prediction using patient",
            "predicts the risk",
            "predict disease"
        ]

        image_healthcare_keywords = [
            "medical image",
            "medical images",
            "image classification",
            "image detection",
            "x-ray",
            "xray",
            "mri",
            "ct scan",
            "ct scans",
            "ultrasound",
            "retinal image",
            "microscopy image",
            "scan image",
            "radiology image",
            "tumor image",
            "skin lesion image",
            "histopathology image"
        ]

        is_healthcare_tabular = (
            domain in ("Healthcare AI", "Healthcare / Medical AI")
            and any(
                keyword in query_text
                for keyword in tabular_healthcare_keywords
            )
        )

        is_healthcare_image = (
            domain in ("Healthcare AI", "Healthcare / Medical AI")
            and any(
                keyword in query_text
                for keyword in image_healthcare_keywords
            )
        )

        # --------------------------------------------------------
        # Special algorithm suitability rules
        # --------------------------------------------------------

        suitability_bonus = 0.0

        # ========================================================
        # COMPUTER VISION
        # ========================================================

        if domain == "Computer Vision":

            if algorithm_name in {
                "convolutional neural network (cnn)",
                "resnet",
                "transfer learning"
            }:

                suitability_bonus += 0.35

        # ========================================================
        # HEALTHCARE AI
        # ========================================================

        elif domain in ("Healthcare AI", "Healthcare / Medical AI"):

            # ----------------------------------------------------
            # TABULAR / CLINICAL PREDICTION
            # ----------------------------------------------------

            if is_healthcare_tabular:

                if algorithm_name == "random forest":

                    suitability_bonus += 0.40

                elif algorithm_name == "xgboost":

                    suitability_bonus += 0.40

                elif algorithm_name == "logistic regression":

                    suitability_bonus += 0.35

                elif algorithm_name in {
                    "convolutional neural network (cnn)",
                    "resnet",
                    "transfer learning"
                }:

                    suitability_bonus -= 0.20

            # ----------------------------------------------------
            # MEDICAL IMAGE PROJECT
            # ----------------------------------------------------

            elif is_healthcare_image:

                if algorithm_name == "convolutional neural network (cnn)":

                    suitability_bonus += 0.40

                elif algorithm_name == "resnet":

                    suitability_bonus += 0.40

                elif algorithm_name == "transfer learning":

                    suitability_bonus += 0.35

                elif algorithm_name in {
                    "random forest",
                    "xgboost",
                    "logistic regression"
                }:

                    suitability_bonus -= 0.10

            # ----------------------------------------------------
            # GENERIC HEALTHCARE
            # ----------------------------------------------------

            else:

                if algorithm_name in {
                    "random forest",
                    "xgboost",
                    "logistic regression"
                }:

                    suitability_bonus += 0.20

                elif algorithm_name in {
                    "convolutional neural network (cnn)",
                    "resnet",
                    "transfer learning"
                }:

                    suitability_bonus += 0.10

        # ========================================================
        # CYBERSECURITY
        # ========================================================

        elif domain == "Cybersecurity":

            if algorithm_name in {
                "isolation forest",
                "random forest",
                "xgboost"
            }:

                suitability_bonus += 0.35

        # ========================================================
        # EDUCATION
        # ========================================================

        elif domain == "Education":

            if algorithm_name in {
                "random forest",
                "xgboost",
                "logistic regression",
                "k-means clustering"
            }:

                suitability_bonus += 0.35

        # ========================================================
        # GENERATIVE AI / LLM / RAG
        # ========================================================

        elif domain in ("Generative AI", "LLM / RAG", "Natural Language Processing"):

            if algorithm_name in {
                "rag",
                "semantic search",
                "embeddings",
                "transformer",
                "bert"
            }:

                suitability_bonus += 0.35

        # ========================================================
        # AGRICULTURE
        # ========================================================

        elif domain == "Agriculture":

            if algorithm_name in {
                "convolutional neural network (cnn)",
                "resnet",
                "transfer learning"
            }:

                suitability_bonus += 0.30

        # --------------------------------------------------------
        # Final score (negative suitability_bonus penalties are preserved
        # and the final composite score is clamped to [0.0, 1.0])
        # --------------------------------------------------------

        final_score = (
            (semantic_score * 0.30)
            + (domain_score * 0.25)
            + (task_score * 0.20)
            + (application_score * 0.10)
            + suitability_bonus
        )

        final_score = max(
            0.0,
            min(
                1.0,
                final_score
            )
        )

        return round(
            final_score,
            4
        )

    # ============================================================
    # FORMAT + RANK ALGORITHMS
    # ============================================================

    @classmethod
    def _rank_algorithms(
        cls,
        results: Dict[str, Any],
        query: str,
        domain: str
    ) -> List[Dict[str, Any]]:

        formatted = cls._format_results(
            results
        )

        for result in formatted:

            result["relevance_score"] = (
                cls._calculate_algorithm_score(
                    result=result,
                    query=query,
                    domain=domain
                )
            )

        formatted.sort(
            key=lambda item: item.get(
                "relevance_score",
                0
            ),
            reverse=True
        )

        return formatted[:5]

    # ============================================================
    # DATASET RELEVANCE SCORING
    # ============================================================

    @staticmethod
    def _calculate_dataset_score(
        result: Dict[str, Any],
        query: str,
        domain: str
    ) -> float:
        """
        Calculate an explicit relevance score for a dataset.

        The score combines:

        1. Semantic similarity
        2. Domain relevance
        3. Task relevance
        4. Direct query match
        5. Domain-specific suitability
        """

        metadata = result.get(
            "metadata",
            {}
        )

        content = result.get(
            "content",
            ""
        )

        distance = result.get(
            "distance"
        )

        # --------------------------------------------------------
        # Semantic similarity
        # --------------------------------------------------------

        if distance is None:

            semantic_score = 0.0

        else:

            semantic_score = 1.0 / (
                1.0 + float(distance)
            )

        # --------------------------------------------------------
        # Normalize text
        # --------------------------------------------------------

        query_text = query.lower()

        domain_text = domain.lower()

        dataset_name = str(
            metadata.get(
                "name",
                ""
            )
        ).lower()

        dataset_description = str(
            metadata.get(
                "description",
                ""
            )
        ).lower()

        dataset_task = str(
            metadata.get(
                "task",
                ""
            )
        ).lower()

        dataset_domain = str(
            metadata.get(
                "domain",
                ""
            )
        ).lower()

        source = str(
            metadata.get(
                "source",
                ""
            )
        ).lower()

        content_text = content.lower()

        combined_text = (
            dataset_name
            + " "
            + dataset_description
            + " "
            + dataset_task
            + " "
            + dataset_domain
            + " "
            + source
            + " "
            + content_text
        )

        # --------------------------------------------------------
        # Domain relevance
        # --------------------------------------------------------

        domain_score = 0.0

        domain_keywords = []

        if domain == "Computer Vision":

            domain_keywords = [
                "computer vision",
                "image",
                "images",
                "image classification",
                "object detection",
                "traffic sign",
                "visual recognition"
            ]

        elif domain == "Agriculture":

            domain_keywords = [
                "agriculture",
                "crop",
                "plant",
                "leaf",
                "plant disease",
                "crop disease",
                "farming",
                "agricultural"
            ]

        elif domain in ("Healthcare AI", "Healthcare / Medical AI"):

            domain_keywords = [
                "healthcare",
                "medical",
                "patient",
                "clinical",
                "disease",
                "heart disease",
                "medical imaging",
                "health"
            ]

        elif domain == "Cybersecurity":

            domain_keywords = [
                "cybersecurity",
                "network",
                "intrusion",
                "malware",
                "attack",
                "security",
                "anomaly",
                "cyber"
            ]

        elif domain == "Education":

            domain_keywords = [
                "education",
                "student",
                "academic",
                "learning",
                "school",
                "student performance",
                "educational"
            ]

        elif domain in ("Generative AI", "LLM / RAG", "Natural Language Processing"):

            domain_keywords = [
                "generative ai",
                "llm",
                "large language model",
                "language model",
                "nlp",
                "natural language",
                "text",
                "document",
                "documents",
                "question answering",
                "question-answering",
                "retrieval",
                "rag",
                "research paper",
                "research papers"
            ]

        for keyword in domain_keywords:

            if keyword in dataset_domain:

                domain_score += 0.30

            elif keyword in dataset_task:

                domain_score += 0.20

            elif keyword in dataset_description:

                domain_score += 0.10

            elif keyword in dataset_name:

                domain_score += 0.10

            elif keyword in content_text:

                domain_score += 0.05

        domain_score = min(
            1.0,
            domain_score
        )

        # --------------------------------------------------------
        # Task relevance
        # --------------------------------------------------------

        task_score = 0.0

        task_keywords = [
            "classification",
            "detection",
            "prediction",
            "regression",
            "clustering",
            "question answering",
            "question-answering",
            "qa",
            "retrieval",
            "semantic search",
            "document understanding",
            "document analysis",
            "text generation",
            "text summarization",
            "summarization",
            "language modeling",
            "natural language processing",
            "nlp",
            "embedding",
            "embeddings"
        ]

        for keyword in task_keywords:

            if keyword in query_text:

                if keyword in dataset_task:

                    task_score += 0.20

                elif keyword in dataset_description:

                    task_score += 0.10

                elif keyword in combined_text:

                    task_score += 0.05

        task_score = min(
            1.0,
            task_score
        )

        # --------------------------------------------------------
        # Direct query match
        # --------------------------------------------------------

        query_words = set(
            query_text.replace(
                ",",
                " "
            ).replace(
                ".",
                " "
            ).replace(
                ":",
                " "
            ).split()
        )

        dataset_words = set(
            combined_text.replace(
                ",",
                " "
            ).replace(
                ".",
                " "
            ).replace(
                ":",
                " "
            ).replace(
                "/",
                " "
            ).split()
        )

        common_words = (
            query_words &
            dataset_words
        )

        meaningful_words = {
            word
            for word in common_words
            if len(word) >= 4
        }

        direct_match_score = min(
            1.0,
            len(meaningful_words) * 0.10
        )

        # --------------------------------------------------------
        # Domain-specific suitability
        # --------------------------------------------------------

        suitability_bonus = 0.0

        # ========================================================
        # GENERATIVE AI
        # ========================================================

        if domain in ("Generative AI", "LLM / RAG", "Natural Language Processing"):

            generative_dataset_keywords = [
                "arxiv",
                "research paper",
                "research papers",
                "document",
                "documents",
                "question answering",
                "question-answering",
                "qa",
                "squad",
                "retrieval",
                "rag",
                "llm",
                "language model",
                "text",
                "nlp",
                "natural language",
                "embedding",
                "semantic search"
            ]

            matched_keywords = sum(
                1
                for keyword in generative_dataset_keywords
                if keyword in combined_text
            )

            if matched_keywords >= 3:

                suitability_bonus += 0.30

            elif matched_keywords >= 2:

                suitability_bonus += 0.20

            elif matched_keywords >= 1:

                suitability_bonus += 0.10

            # Research-paper dataset priority.

            if (
                "arxiv_small_nougat"
                in dataset_name
                or "arxiv" in dataset_name
            ):

                suitability_bonus += 0.30

            # Question-answering dataset priority.

            if (
                "squad"
                in dataset_name
                or "question answering"
                in combined_text
                or "question-answering"
                in combined_text
            ):

                suitability_bonus += 0.20

        # ========================================================
        # COMPUTER VISION
        # ========================================================

        elif domain == "Computer Vision":

            if any(
                keyword in combined_text
                for keyword in [
                    "image",
                    "images",
                    "object detection",
                    "image classification"
                ]
            ):

                suitability_bonus += 0.20

        # ========================================================
        # AGRICULTURE
        # ========================================================

        elif domain == "Agriculture":

            if any(
                keyword in combined_text
                for keyword in [
                    "crop",
                    "plant",
                    "plant disease",
                    "crop disease",
                    "agriculture"
                ]
            ):

                suitability_bonus += 0.20

        # ========================================================
        # HEALTHCARE AI
        # ========================================================

        elif domain in ("Healthcare AI", "Healthcare / Medical AI"):

            if any(
                keyword in combined_text
                for keyword in [
                    "patient",
                    "clinical",
                    "medical",
                    "healthcare",
                    "disease"
                ]
            ):

                suitability_bonus += 0.20

        # ========================================================
        # CYBERSECURITY
        # ========================================================

        elif domain == "Cybersecurity":

            if any(
                keyword in combined_text
                for keyword in [
                    "intrusion",
                    "network",
                    "cybersecurity",
                    "malware",
                    "security"
                ]
            ):

                suitability_bonus += 0.20

        # ========================================================
        # EDUCATION
        # ========================================================

        elif domain == "Education":

            if any(
                keyword in combined_text
                for keyword in [
                    "student",
                    "education",
                    "academic",
                    "learning"
                ]
            ):

                suitability_bonus += 0.20

        # --------------------------------------------------------
        # Final dataset score
        # --------------------------------------------------------

        final_score = (
            (semantic_score * 0.30)
            + (domain_score * 0.30)
            + (task_score * 0.15)
            + (direct_match_score * 0.10)
            + suitability_bonus
        )

        final_score = max(
            0.0,
            min(
                1.0,
                final_score
            )
        )

        return round(
            final_score,
            4
        )

    # ============================================================
    # FORMAT + RANK DATASETS
    # ============================================================

    @classmethod
    def _rank_datasets(
        cls,
        results: Dict[str, Any],
        query: str,
        domain: str
    ) -> List[Dict[str, Any]]:
        """
        Format and rank dataset results.
        """

        formatted = cls._format_results(
            results
        )

        for result in formatted:

            result["relevance_score"] = (
                cls._calculate_dataset_score(
                    result=result,
                    query=query,
                    domain=domain
                )
            )

        # Highest relevance first.

        formatted.sort(
            key=lambda item: item.get(
                "relevance_score",
                0
            ),
            reverse=True
        )

        return formatted[:5]

    # ============================================================
    # KNOWLEDGE RETRIEVAL
    # ============================================================

    async def _retrieve_knowledge(
        self,
        query: str,
        domain: str
    ) -> Dict[str, Any]:

        logger.info(
            "Starting knowledge retrieval..."
        )

        logger.info(
            "Target project domain: %s",
            domain
        )

        # ========================================================
        # 1. SIMILAR PROJECTS
        # ========================================================

        try:

            project_results = await vector_service.search(
                query=query,
                n_results=5,
                document_type="project",
                domain=get_chromadb_domain_filter(domain)
            )

            similar_projects = self._format_results(
                project_results
            )

            logger.info(
                "Retrieved %d domain-matched projects",
                len(similar_projects)
            )

        except Exception as e:

            logger.exception(
                "Project retrieval failed: %s",
                e
            )

            similar_projects = []

        # ========================================================
        # 2. TASK-AWARE DOMAIN-FILTERED ALGORITHM RETRIEVAL
        # ========================================================

        algorithm_retrieval_mode = "domain_filtered"
        try:

            algorithm_query = f"""
Project Domain:
{domain}

Project Requirements:
{query}

Find machine learning algorithms,
deep learning models, architectures,
and techniques that are suitable for
this project.

Prioritize algorithms that match:

1. Project domain
2. Problem type
3. Input data type
4. Prediction or classification task
5. Recommended application

Prefer algorithms that can realistically
be implemented for this project.
"""

            logger.info(
                "Running domain-aware algorithm retrieval for domain '%s'...",
                domain
            )

            algo_domain_filter = get_chromadb_domain_filter(domain)

            algorithm_results = await vector_service.search(
                query=algorithm_query,
                n_results=10,
                document_type="algorithm",
                domain=algo_domain_filter
            )

            docs = algorithm_results.get("documents", [[]])
            has_results = bool(docs and docs[0])

            if not has_results:
                logger.info(
                    "Domain-filtered algorithm retrieval returned 0 records for '%s'. Retrying with semantic unfiltered retrieval...",
                    domain
                )
                algorithm_results = await vector_service.search(
                    query=algorithm_query,
                    n_results=10,
                    document_type="algorithm",
                    domain=None
                )
                algorithm_retrieval_mode = "fallback_unfiltered"
            else:
                algorithm_retrieval_mode = "domain_filtered"

            recommended_algorithms = (
                self._rank_algorithms(
                    results=algorithm_results,
                    query=query,
                    domain=domain
                )
            )

            logger.info(
                "Retrieved and ranked %d algorithms (mode: %s)",
                len(recommended_algorithms),
                algorithm_retrieval_mode
            )

        except Exception as e:

            logger.exception(
                "Algorithm retrieval failed: %s",
                e
            )

            recommended_algorithms = []
            algorithm_retrieval_mode = "failed"

        # ========================================================
        # 3. DATASETS
        # ========================================================

        try:

            logger.info(
                "Running task-aware dataset retrieval..."
            )

            # Retrieve 10 candidates first.
            # The ranking stage will select the best 5.

            dataset_results = await vector_service.search(
                query=query,
                n_results=10,
                document_type="dataset"
            )

            relevant_datasets = self._rank_datasets(
                results=dataset_results,
                query=query,
                domain=domain
            )

            logger.info(
                "Retrieved and ranked %d datasets",
                len(relevant_datasets)
            )

        except Exception as e:

            logger.exception(
                "Dataset retrieval failed: %s",
                e
            )

            relevant_datasets = []

        # ========================================================
        # 4. RESEARCH PAPERS (Domain-Aware with Fallback)
        # ========================================================

        paper_retrieval_mode = "domain_filtered"

        try:

            domain_filter = get_chromadb_domain_filter(
                domain
            )

            logger.info(
                "Paper retrieval domain filter: %s",
                domain_filter
            )

            paper_results = await vector_service.search(
                query=query,
                n_results=5,
                document_type="paper",
                domain=domain_filter
            )

            relevant_papers = self._format_results(
                paper_results
            )

            if not relevant_papers:
                logger.info(
                    "Domain-filtered paper retrieval returned 0 papers for '%s'. Retrying unfiltered semantic retrieval...",
                    domain
                )
                fallback_results = await vector_service.search(
                    query=query,
                    n_results=5,
                    document_type="paper",
                    domain=None
                )
                relevant_papers = self._format_results(
                    fallback_results
                )
                paper_retrieval_mode = "fallback_unfiltered"
            else:
                paper_retrieval_mode = "domain_filtered"

            logger.info(
                "Retrieved %d papers (mode: %s)",
                len(relevant_papers),
                paper_retrieval_mode
            )

        except Exception as e:

            logger.exception(
                "Paper retrieval failed: %s",
                e
            )

            relevant_papers = []
            paper_retrieval_mode = "failed"

        # ========================================================
        # 5. COMBINE KNOWLEDGE
        # ========================================================

        knowledge = {

            "similar_projects":
                similar_projects,

            "recommended_algorithms":
                recommended_algorithms,

            "relevant_datasets":
                relevant_datasets,

            "relevant_papers":
                relevant_papers,

            "paper_retrieval_mode":
                paper_retrieval_mode,

            "algorithm_retrieval_mode":
                algorithm_retrieval_mode
        }

        logger.info(
            "Knowledge retrieval completed: "
            "projects=%d, algorithms=%d, datasets=%d, papers=%d",
            len(similar_projects),
            len(recommended_algorithms),
            len(relevant_datasets),
            len(relevant_papers)
        )

        return knowledge

    # ============================================================
    # FORMAT CHROMADB RESULTS
    # ============================================================

    @staticmethod
    def _format_results(
        results: Dict[str, Any]
    ) -> List[Dict[str, Any]]:

        documents = results.get(
            "documents",
            [[]]
        )

        metadatas = results.get(
            "metadatas",
            [[]]
        )

        distances = results.get(
            "distances",
            [[]]
        )

        documents = (
            documents[0]
            if documents
            else []
        )

        metadatas = (
            metadatas[0]
            if metadatas
            else []
        )

        distances = (
            distances[0]
            if distances
            else []
        )

        raw_ids = results.get(
            "ids",
            [[]]
        )

        ids = (
            raw_ids[0]
            if raw_ids
            else []
        )

        formatted_results = []

        for index, document in enumerate(
            documents
        ):

            metadata = (
                metadatas[index]
                if index < len(metadatas)
                else {}
            )

            distance = (
                distances[index]
                if index < len(distances)
                else None
            )

            rec_id = (
                ids[index]
                if index < len(ids)
                else metadata.get("id")
            )

            formatted_results.append(
                {
                    "id": rec_id,
                    "metadata": metadata,
                    "content": document,
                    "distance": distance
                }
            )

        return formatted_results

    # ============================================================
    # PROJECT ANALYSIS
    # ============================================================

    async def analyze_project(
        self,
        title: str,
        description: str,
        domain: Optional[str] = None,
        user_email: str = "anonymous@user.com"
    ) -> Dict[str, Any]:

        logger.info(
            "Starting project analysis: %s",
            title
        )

        # ========================================================
        # 0. RESOLVE CANONICAL DOMAIN
        # ========================================================

        canonical_domain, domain_source, was_gemini_called = await resolve_project_domain(
            title=title,
            description=description,
            supplied_domain=domain,
            llm_service=llm_service
        )

        logger.info(
            "Resolved canonical domain: '%s' (source: %s, gemini_called: %s)",
            canonical_domain,
            domain_source,
            was_gemini_called
        )

        # ========================================================
        # 1. BUILD KNOWLEDGE QUERY
        # ========================================================

        knowledge_query = f"""
Project Title:
{title}

Project Description:
{description}

Project Domain:
{canonical_domain}

Find similar projects, suitable algorithms,
relevant datasets, and relevant research papers
for this project.
"""

        # ========================================================
        # 2. RETRIEVE KNOWLEDGE
        # ========================================================

        knowledge = await self._retrieve_knowledge(
            query=knowledge_query,
            domain=canonical_domain
        )

        similar_projects = knowledge.get(
            "similar_projects",
            []
        )

        recommended_algorithms = knowledge.get(
            "recommended_algorithms",
            []
        )

        relevant_datasets = knowledge.get(
            "relevant_datasets",
            []
        )

        relevant_papers = knowledge.get(
            "relevant_papers",
            []
        )

        paper_retrieval_mode = knowledge.get(
            "paper_retrieval_mode",
            "domain_filtered"
        )

        algorithm_retrieval_mode = knowledge.get(
            "algorithm_retrieval_mode",
            "domain_filtered"
        )

        # ========================================================
        # 3. GEMINI ANALYSIS
        # ========================================================

        analysis = await rag_service.generate_analysis(
            title=title,
            description=description,
            domain=canonical_domain,
            knowledge=knowledge
        )

        target_domain = analysis.get(
            "domain",
            canonical_domain
        )

        # Ensure analysis dictionary carries the domain metadata and algorithm info
        analysis["domain"] = canonical_domain
        analysis["detected_domain"] = canonical_domain
        analysis["domain_source"] = domain_source
        analysis["paper_retrieval_mode"] = paper_retrieval_mode
        analysis["papers_retrieved_count"] = len(relevant_papers)
        analysis["algorithm_retrieval_mode"] = algorithm_retrieval_mode
        analysis["algorithms_retrieved_count"] = len(recommended_algorithms)

        # Short-circuit if LLM analysis failed so we do not run extra stages
        # or persist error documents into MongoDB / in-memory history.
        if analysis.get("status") == "error":
            return {
                "title": title,
                "description": description,
                "domain": canonical_domain,
                "detected_domain": canonical_domain,
                "normalized_domain": canonical_domain,
                "domain_source": domain_source,
                "is_domain_detected": (domain_source != "supplied"),
                "paper_retrieval_mode": paper_retrieval_mode,
                "papers_retrieved_count": len(relevant_papers),
                "algorithm_retrieval_mode": algorithm_retrieval_mode,
                "algorithms_retrieved_count": len(recommended_algorithms),
                "user_email": user_email,
                "analysis": analysis,
                "similar_projects": similar_projects,
                "algorithms": recommended_algorithms,
                "datasets": relevant_datasets,
                "papers": relevant_papers,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }

        # ========================================================
        # 3b. COMPLEXITY ESTIMATION (STEP 5)
        # ========================================================

        complexity_estimate = analysis.get("complexity")
        if not complexity_estimate:
            complexity_estimate = complexity_service.estimate_complexity(
                title=title,
                description=description,
                domain=canonical_domain,
                algorithms=recommended_algorithms,
                datasets=relevant_datasets,
                papers=relevant_papers,
                similar_projects=similar_projects,
                technologies=analysis.get("recommended_technologies", []),
                recommendation_reasoning=analysis.get("recommendation_reasoning", {}),
                algorithm_retrieval_mode=algorithm_retrieval_mode
            )
            analysis["complexity"] = complexity_estimate

        # ========================================================
        # 4. DYNAMIC PROJECT ROADMAP (STEP 6)
        # ========================================================

        roadmap_response = await rag_service.generate_roadmap(
            project_title=title,
            domain=canonical_domain,
            description=description,
            algorithms=recommended_algorithms,
            technologies=analysis.get("recommended_technologies", []),
            datasets=relevant_datasets,
            papers=relevant_papers,
            similar_projects=similar_projects,
            complexity=complexity_estimate,
            recommendation_reasoning=analysis.get("recommendation_reasoning", {})
        )

        analysis["roadmap"] = roadmap_response

        # ========================================================
        # 5. PROJECT DOCUMENT
        # ========================================================

        project_doc = {

            "title": title,

            "description": description,

            "domain": canonical_domain,

            "detected_domain": canonical_domain,

            "normalized_domain": canonical_domain,

            "domain_source": domain_source,

            "is_domain_detected": (domain_source != "supplied"),

            "paper_retrieval_mode": paper_retrieval_mode,

            "papers_retrieved_count": len(relevant_papers),

            "algorithm_retrieval_mode": algorithm_retrieval_mode,

            "algorithms_retrieved_count": len(recommended_algorithms),

            "user_email": user_email,

            "analysis": analysis,

            "complexity": complexity_estimate,

            "roadmap": roadmap_response,

            "similar_projects":
                similar_projects,

            "algorithms":
                recommended_algorithms,

            "technologies":
                analysis.get("recommended_technologies", []),

            "datasets":
                relevant_datasets,

            "papers":
                relevant_papers,

            "created_at":
                datetime.now(
                    timezone.utc
                ).isoformat()
        }

        # ========================================================
        # 6. SAVE TO MONGODB
        # ========================================================

        db = get_database()

        if db is not None:

            try:

                result = await db.projects.insert_one(
                    project_doc
                )

                project_doc["project_id"] = str(
                    result.inserted_id
                )

                project_doc.pop(
                    "_id",
                    None
                )

                logger.info(
                    "Project saved to MongoDB: %s",
                    project_doc["project_id"]
                )

            except Exception as e:

                logger.exception(
                    "Failed to save project to MongoDB: %s",
                    e
                )

                raise

        else:

            project_doc["project_id"] = (
                f"proj_"
                f"{len(_in_memory_projects) + 1}"
            )

            _in_memory_projects.append(
                project_doc
            )

            logger.info(
                "Project saved to in-memory storage: %s",
                project_doc["project_id"]
            )

        return project_doc

    # ============================================================
    # PROJECT HISTORY
    # ============================================================

    async def get_project_history(
        self,
        user_email: str
    ) -> List[Dict[str, Any]]:

        db = get_database()

        if db is not None:

            cursor = db.projects.find(
                {
                    "user_email": user_email
                }
            ).sort("created_at", -1)

            history = []

            async for doc in cursor:

                doc["project_id"] = str(
                    doc.get(
                        "_id",
                        doc.get("project_id")
                    )
                )

                doc.pop(
                    "_id",
                    None
                )

                history.append(
                    doc
                )

            return history

        return sorted(
            [
                project
                for project in _in_memory_projects
                if project.get(
                    "user_email"
                ) == user_email
            ],
            key=lambda p: p.get("created_at", ""),
            reverse=True,
        )

    # ============================================================
    # RETRIEVE PROJECT BY ID
    # ============================================================

    async def get_project_by_id(
        self,
        project_id: str
    ) -> Optional[Dict[str, Any]]:
        """Retrieve stored project analysis document by ID."""
        db = get_database()
        if db is not None:
            try:
                from bson import ObjectId
                query: Dict[str, Any] = {"$or": [{"project_id": project_id}]}
                try:
                    query["$or"].append({"_id": ObjectId(project_id)})
                except Exception:
                    pass
                doc = await db.projects.find_one(query)
                if doc:
                    doc["project_id"] = str(doc.get("_id", doc.get("project_id")))
                    doc.pop("_id", None)
                    return doc
            except Exception as e:
                logger.warning("Database query by project_id failed: %s", e)

        for project in _in_memory_projects:
            if project.get("project_id") == project_id or str(project.get("_id")) == project_id:
                return project
        return None


# ================================================================
# SINGLE SERVICE INSTANCE
# ================================================================

project_service = ProjectService()

