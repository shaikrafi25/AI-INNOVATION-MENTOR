# app/services/rag_service.py

"""
Canonical RAG Service for AI Innovation Mentor.

Responsibilities:
1. Receive project idea and domain
2. Receive or retrieve grounded knowledge (papers, datasets, algorithms, projects)
3. Construct grounded evidence context with algorithm and technology metadata
4. Construct rigorous Gemini prompt enforcing evidence-based reasoning (no fabrication)
5. Call LLMService (Gemini 3.8 Flash) with retry handling
6. Validate structured response and preserve source traceability for:
   - Research Papers (type='paper', URL, paper_id)
   - Datasets (type='dataset', URL/source, dataset_id)
   - Algorithms (type='algorithm', algorithm_id, complexity, problem_types, source='knowledge_base')
   - Technologies (source='knowledge_base' vs 'implementation_reasoning', category, relationship_to_algorithm)
   - Recommendation Reasoning (task_type -> algorithm_rationale -> technology_rationale)
7. Handle errors without silent failure / fake fallback responses
8. Provide dynamic architecture, roadmap, and implementation generation methods
"""

import json
import logging
from typing import Any, Dict, List, Optional

from app.config import settings
from app.services.llm_service import llm_service, LLMService


def _strip_markdown_fences(text: str) -> str:
    """Remove optional ```json / ``` markdown code fences around JSON output."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned.rsplit("```", 1)[0]
    return cleaned.strip()

logger = logging.getLogger("app.services.rag_service")


class RAGAnalysisError(Exception):
    """Exception raised when RAG analysis generation fails."""
    pass


class RAGService:
    """
    Canonical RAG Service.
    Single unified implementation for both /project/analyze and /rag/analyze.
    """

    def __init__(self, llm: Optional[LLMService] = None):
        self.llm_service = llm or llm_service
        self.service_url = settings.RAG_SERVICE_URL

    # ============================================================
    # 0. DOMAIN TECHNOLOGY GENERATOR (FALLBACK & REASONING)
    # ============================================================

    def _generate_domain_technologies(
        self,
        domain: str,
        algorithms: Optional[List[Dict[str, Any]]] = None
    ) -> List[Dict[str, Any]]:
        """
        Derives justified implementation technologies based on project domain
        and selected algorithms. All derived technologies are explicitly tagged
        with source='implementation_reasoning'.
        """
        algorithms = algorithms or []
        algo_names = [a.get("name", "") for a in algorithms if isinstance(a, dict)]
        algo_summary = ", ".join(algo_names[:2]) if algo_names else "selected models"

        norm = domain.lower()
        if "vision" in norm:
            return [
                {
                    "name": "Python",
                    "category": "Programming Language",
                    "purpose": "Primary runtime and scripting language",
                    "reason": "De-facto ecosystem standard for computer vision workflows and model pipelines.",
                    "relationship_to_algorithm": f"Executes {algo_summary} and pipeline logic.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "PyTorch",
                    "category": "Deep Learning Framework",
                    "purpose": "Deep neural network training and inference",
                    "reason": "Native support for vision backbones, GPU tensor acceleration, and automatic differentiation.",
                    "relationship_to_algorithm": f"Directly implements {algo_summary} neural layers and loss functions.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "TorchVision",
                    "category": "Computer Vision Library",
                    "purpose": "Model architectures and dataset transformations",
                    "reason": "Provides verified pretrained vision checkpoints and standard spatial transforms.",
                    "relationship_to_algorithm": f"Supplies baseline feature extractors matching {algo_summary}.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "OpenCV",
                    "category": "Computer Vision Library",
                    "purpose": "Image preprocessing and feature manipulation",
                    "reason": "High-performance C++ backend for resizing, normalization, color space conversion, and filtering.",
                    "relationship_to_algorithm": "Prepares raw input frames into clean tensor inputs for model ingestion.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "Albumentations",
                    "category": "Data Augmentation",
                    "purpose": "Spatial and pixel-level image augmentation",
                    "reason": "Prevents overfitting on limited datasets through elastic transforms, flips, and rotations.",
                    "relationship_to_algorithm": "Improves generalization and robustness of vision model representations.",
                    "source": "implementation_reasoning"
                }
            ]
        elif "nlp" in norm or "language" in norm or "rag" in norm or "llm" in norm or "generative" in norm:
            return [
                {
                    "name": "Python",
                    "category": "Programming Language",
                    "purpose": "Core application language",
                    "reason": "Rich ecosystem of NLP libraries and asynchronous server support.",
                    "relationship_to_algorithm": f"Executes pipeline orchestration for {algo_summary}.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "PyTorch",
                    "category": "Deep Learning Framework",
                    "purpose": "Transformer model computation and fine-tuning",
                    "reason": "Optimized GPU execution for multi-head attention and transformer blocks.",
                    "relationship_to_algorithm": f"Underlies the computational graph for {algo_summary}.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "Hugging Face Transformers",
                    "category": "NLP Framework",
                    "purpose": "Pretrained language model and tokenizer management",
                    "reason": "Standardized tokenization, model loading, and inference abstractions.",
                    "relationship_to_algorithm": f"Loads weights and handles tokenization for {algo_summary}.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "ChromaDB",
                    "category": "Vector Database",
                    "purpose": "Document chunk embedding index and similarity search",
                    "reason": "Lightweight, persistent embedding storage with native cosine and Euclidean distance queries.",
                    "relationship_to_algorithm": "Performs fast dense retrieval to supply context to the language model.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "FastAPI",
                    "category": "Backend Framework",
                    "purpose": "REST API service layer for model serving",
                    "reason": "High-throughput asynchronous request handling and OpenAPI documentation.",
                    "relationship_to_algorithm": "Exposes model endpoints to client applications with minimal overhead.",
                    "source": "implementation_reasoning"
                }
            ]
        elif "health" in norm or "medical" in norm:
            return [
                {
                    "name": "Python",
                    "category": "Programming Language",
                    "purpose": "Core computational environment",
                    "reason": "Standard for medical informatics, scientific computing, and clinical data science.",
                    "relationship_to_algorithm": f"Executes clinical data pipelines and {algo_summary}.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "PyTorch",
                    "category": "Deep Learning Framework",
                    "purpose": "Biomedical model training and evaluation",
                    "reason": "Flexible gradient computing and extensive biomedical library integration.",
                    "relationship_to_algorithm": f"Implements core architectures for {algo_summary}.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "MONAI",
                    "category": "Medical Imaging Toolkit",
                    "purpose": "Medical imaging deep learning workflows",
                    "reason": "Specialized loaders for DICOM/NIfTI formats and clinical evaluation metrics.",
                    "relationship_to_algorithm": f"Standardizes medical volume handling for {algo_summary}.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "Scikit-learn",
                    "category": "Machine Learning",
                    "purpose": "Statistical baselines and clinical evaluation metrics",
                    "reason": "Reliable calculation of sensitivity, specificity, ROC-AUC, and stratified cross-validation.",
                    "relationship_to_algorithm": "Evaluates diagnostic performance and model calibration against benchmarks.",
                    "source": "implementation_reasoning"
                }
            ]
        elif "cyber" in norm or "security" in norm:
            return [
                {
                    "name": "Python",
                    "category": "Programming Language",
                    "purpose": "Telemetry processing and anomaly detection runtime",
                    "reason": "Fast prototyping and broad support for network analysis libraries.",
                    "relationship_to_algorithm": f"Drives security pipelines utilizing {algo_summary}.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "Scikit-learn",
                    "category": "Machine Learning",
                    "purpose": "Tabular anomaly detection and classification",
                    "reason": "Robust implementation of tree ensembles and unsupervised anomaly detectors.",
                    "relationship_to_algorithm": f"Directly runs {algo_summary} on tabular network flows.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "XGBoost",
                    "category": "Gradient Boosting",
                    "purpose": "High-performance tabular intrusion detection",
                    "reason": "Optimized gradient boosted decision trees for fast classification on large packet logs.",
                    "relationship_to_algorithm": "Complements anomaly baselines with gradient-boosted decision trees.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "NetworkX",
                    "category": "Graph Analysis Library",
                    "purpose": "Network graph modeling and attack path analysis",
                    "reason": "Constructs relational graphs of host nodes and communication edges.",
                    "relationship_to_algorithm": "Translates raw packet flows into topological graph features.",
                    "source": "implementation_reasoning"
                }
            ]
        elif "time series" in norm or "forecast" in norm:
            return [
                {
                    "name": "Python",
                    "category": "Programming Language",
                    "purpose": "Time series analysis runtime",
                    "reason": "Scientific stack with unmatched temporal index indexing capabilities.",
                    "relationship_to_algorithm": f"Executes {algo_summary} over sliding temporal windows.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "PyTorch",
                    "category": "Deep Learning Framework",
                    "purpose": "Recurrent and attention sequence modeling",
                    "reason": "Supports temporal convolutional networks and temporal self-attention.",
                    "relationship_to_algorithm": f"Powers neural sequence architectures in {algo_summary}.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "Pandas",
                    "category": "Data Processing",
                    "purpose": "Temporal alignment, rolling statistics, and resampling",
                    "reason": "High-performance DateTimeIndex slicing and imputation utilities.",
                    "relationship_to_algorithm": "Prepares sequential input matrices for model training.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "Statsmodels",
                    "category": "Statistical Analysis",
                    "purpose": "Stationarity testing and classical statistical baselines",
                    "reason": "Provides ADF tests, autocorrelation analysis (ACF/PACF), and ARIMA baselines.",
                    "relationship_to_algorithm": "Validates trend and seasonality assumptions before deep model fitting.",
                    "source": "implementation_reasoning"
                }
            ]
        else:
            return [
                {
                    "name": "Python",
                    "category": "Programming Language",
                    "purpose": "Primary implementation language",
                    "reason": "Standard ecosystem for artificial intelligence and machine learning research.",
                    "relationship_to_algorithm": f"Drives model training and deployment for {algo_summary}.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "PyTorch",
                    "category": "Machine Learning Framework",
                    "purpose": "Model computation and tensor graph execution",
                    "reason": "Industry standard for academic AI research and deployable architectures.",
                    "relationship_to_algorithm": f"Executes computation graph for {algo_summary}.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "Scikit-learn",
                    "category": "Machine Learning Library",
                    "purpose": "Data preprocessing, feature engineering, and evaluation",
                    "reason": "Standard tool for cross-validation, scaling, and baseline comparison.",
                    "relationship_to_algorithm": "Preprocesses raw datasets into model-ready features.",
                    "source": "implementation_reasoning"
                },
                {
                    "name": "FastAPI",
                    "category": "Backend Framework",
                    "purpose": "Asynchronous REST API deployment",
                    "reason": "Lightweight, async REST endpoint management for inference serving.",
                    "relationship_to_algorithm": "Serves inference predictions to client frontends.",
                    "source": "implementation_reasoning"
                }
            ]

    # ============================================================
    # 1. GROUNDED CONTEXT CONSTRUCTION
    # ============================================================

    def build_knowledge_context(self, knowledge: Dict[str, Any]) -> str:
        """
        Converts retrieved ChromaDB knowledge into a clean, traceable
        evidence block for Gemini prompt construction.
        """
        sections: List[str] = []

        # 1. Research Papers
        papers = knowledge.get("relevant_papers", [])
        sections.append("### 1. RETRIEVED RESEARCH PAPERS")
        if papers:
            for idx, item in enumerate(papers, start=1):
                meta = item.get("metadata", {})
                title = meta.get("title", "Untitled")
                domain = meta.get("domain", "Unknown")
                year = meta.get("year", "N/A")
                url = meta.get("url", "")
                authors = meta.get("authors", "")
                paper_id = meta.get("paper_id") or item.get("id", "")
                content = item.get("content", "").strip()[:800]

                entry = [
                    f"[{idx}] Title: {title}",
                    f"    Paper ID: {paper_id}",
                    f"    Domain: {domain}",
                    f"    Year: {year}",
                ]
                if url:
                    entry.append(f"    URL: {url}")
                if authors:
                    entry.append(f"    Authors: {authors}")
                if content:
                    entry.append(f"    Summary: {content}")
                sections.append("\n".join(entry))
        else:
            sections.append("No research papers retrieved from knowledge base.")

        # 2. Datasets
        datasets = knowledge.get("relevant_datasets", [])
        sections.append("\n### 2. RETRIEVED DATASETS")
        if datasets:
            for idx, item in enumerate(datasets, start=1):
                meta = item.get("metadata", {})
                title = meta.get("title") or meta.get("name", "Untitled")
                domain = meta.get("domain", "Unknown")
                task = meta.get("task", "General")
                dataset_id = meta.get("dataset_id") or item.get("id", "")
                url = meta.get("url") or meta.get("source", "")
                content = item.get("content", "").strip()[:600]

                entry = [
                    f"[{idx}] Title: {title}",
                    f"    Dataset ID: {dataset_id}",
                    f"    Domain: {domain}",
                    f"    Task: {task}",
                ]
                if url:
                    entry.append(f"    URL/Source: {url}")
                if content:
                    entry.append(f"    Description: {content}")
                sections.append("\n".join(entry))
        else:
            sections.append("No datasets retrieved from knowledge base.")

        # 3. Algorithms
        algorithms = knowledge.get("recommended_algorithms", [])
        sections.append("\n### 3. RETRIEVED ALGORITHMS")
        if algorithms:
            for idx, item in enumerate(algorithms, start=1):
                meta = item.get("metadata", {})
                name = meta.get("name") or meta.get("title", "Untitled")
                domain = meta.get("domain", "Unknown")
                category = meta.get("category", "")
                complexity = meta.get("complexity", "")
                problem_types = meta.get("problem_types", "")
                rec_apps = meta.get("recommended_applications", "")
                algorithm_id = meta.get("algorithm_id") or item.get("id", "")
                content = item.get("content", "").strip()[:500]

                entry = [
                    f"[{idx}] Name: {name}",
                    f"    Algorithm ID: {algorithm_id}",
                    f"    Domain: {domain}",
                ]
                if category:
                    entry.append(f"    Category: {category}")
                if complexity:
                    entry.append(f"    Complexity: {complexity}")
                if problem_types:
                    entry.append(f"    Problem Types: {problem_types}")
                if rec_apps:
                    entry.append(f"    Recommended Applications: {rec_apps}")
                if content:
                    entry.append(f"    Details: {content}")
                sections.append("\n".join(entry))
        else:
            sections.append("No algorithms retrieved from knowledge base.")

        # 4. Similar Projects
        projects = knowledge.get("similar_projects", [])
        sections.append("\n### 4. RETRIEVED SIMILAR PROJECTS")
        if projects:
            for idx, item in enumerate(projects, start=1):
                meta = item.get("metadata", {})
                title = meta.get("title", "Untitled")
                domain = meta.get("domain", "Unknown")
                difficulty = meta.get("difficulty", "N/A")
                project_id = meta.get("project_id") or item.get("id", "")
                content = item.get("content", "").strip()[:500]

                entry = [
                    f"[{idx}] Title: {title}",
                    f"    Project ID: {project_id}",
                    f"    Domain: {domain}",
                    f"    Difficulty: {difficulty}",
                ]
                if content:
                    entry.append(f"    Details: {content}")
                sections.append("\n".join(entry))
        else:
            sections.append("No similar projects retrieved from knowledge base.")

        return "\n".join(sections)

    # ============================================================
    # 2. PROMPT CONSTRUCTION
    # ============================================================

    def build_analysis_prompt(
        self,
        title: str,
        description: str,
        domain: str,
        knowledge_context: str
    ) -> str:
        """Construct grounded analysis prompt with strict anti-hallucination instructions."""
        return f"""You are an expert AI Innovation Mentor for university engineering students.
Analyze the student's project idea using the retrieved knowledge base evidence below.

============================================================
STUDENT PROJECT PROPOSAL
============================================================
Title: {title}
Description: {description}
Domain: {domain}

============================================================
RETRIEVED KNOWLEDGE BASE EVIDENCE (CHROMA DB)
============================================================
{knowledge_context}

============================================================
STRICT GROUNDING & EVIDENCE RULES
============================================================
1. PRIMARY EVIDENCE: Use the retrieved knowledge base records above as your supporting foundation.
2. NO FABRICATION OF EVIDENCE:
   - Do NOT invent fictional research papers, authors, citations, datasets, or URLs.
   - For "recommended_algorithms": Select algorithms STRICTLY from the RETRIEVED ALGORITHMS section above. Use exact algorithm names and IDs. Do NOT invent algorithm records or cite algorithms that were not retrieved.
   - For "recommended_technologies": Recommend concrete tools, frameworks, and libraries justified by the project task and selected algorithms. Tag their source as "implementation_reasoning" (or "knowledge_base" if directly from retrieved records).
   - For "recommendation_reasoning": Trace: project requirement -> task type -> selected algorithms -> required technologies.
   - For "research_guidance": Only cite and reference papers that appear in RETRIEVED RESEARCH PAPERS above. If no papers are retrieved, return an empty list.
   - For "recommended_datasets": Only recommend datasets that appear in RETRIEVED DATASETS above, or clearly denote external general suggestions.
3. TRACEABILITY: Preserve exact titles and identifiers from the retrieved records so they remain traceable.
4. HONEST UNCERTAINTY: If the retrieved knowledge does not contain sufficient direct evidence for any specific point, state that explicitly.
5. FORMAT: Return ONLY valid JSON matching the exact schema below. Do not wrap in Markdown fences.

============================================================
REQUIRED JSON OUTPUT FORMAT
============================================================
{{
    "domain": "{domain}",
    "feasibility_score": 85,
    "project_summary": "Comprehensive technical summary of the project proposal and scope",
    "innovation_highlights": [
        "Key technical innovation highlight 1",
        "Key technical innovation highlight 2"
    ],
    "recommended_models": [
        "Algorithm name from retrieved knowledge"
    ],
    "recommended_algorithms": [
        {{
            "name": "Exact Algorithm Name from RETRIEVED ALGORITHMS",
            "algorithm_id": "Exact Algorithm ID from retrieved record",
            "domain": "Domain from retrieved record",
            "reason": "Specific technical justification for using this algorithm for this project",
            "task": "Target problem type / task (e.g. Classification, Segmentation, Generation)",
            "complexity": "Complexity from retrieved record if available",
            "problem_types": ["Problem type 1"],
            "applications": ["Application 1"],
            "source": "knowledge_base"
        }}
    ],
    "recommended_technologies": [
        {{
            "name": "Technology name (e.g. PyTorch, OpenCV, Hugging Face Transformers, FAISS)",
            "category": "Technology category (e.g. Deep Learning Framework, Computer Vision Library)",
            "purpose": "Role in the system architecture",
            "reason": "Technical justification directly derived from the task and selected algorithm",
            "relationship_to_algorithm": "How this technology supports implementing the algorithm",
            "source": "implementation_reasoning"
        }}
    ],
    "recommendation_reasoning": {{
        "task_type": "Primary task identified (e.g. Object Detection, Sentiment Analysis, RAG QA)",
        "algorithm_rationale": "Why the selected algorithms fit the problem requirements",
        "technology_rationale": "Why these specific technologies are required to implement and run the algorithms"
    }},
    "recommended_datasets": [
        {{
            "name": "Dataset Title from retrieved knowledge",
            "reason": "Specific technical justification for using this dataset",
            "source": "Dataset source or identifier from retrieved metadata"
        }}
    ],
    "research_guidance": [
        {{
            "paper": "Exact Paper Title from retrieved research papers",
            "relevance": "How this specific paper guides architecture, methodology, or evaluation",
            "url": "Exact URL from retrieved metadata if available"
        }}
    ],
    "risk_analysis": [
        "Technical risk or limitation 1",
        "Technical risk or limitation 2"
    ],
    "improvements": [
        "Practical engineering improvement 1",
        "Practical engineering improvement 2"
    ],
    "final_recommendation": "Decisive mentor recommendation on how to execute the project successfully",
    "status": "ready"
}}
"""

    # ============================================================
    # 3. TRACEABILITY & METADATA VALIDATION
    # ============================================================

    def _validate_and_enrich_traceability(
        self,
        analysis: Dict[str, Any],
        knowledge: Dict[str, Any],
        canonical_domain: str
    ) -> Dict[str, Any]:
        """
        Ensures response fields conform to schema, enriches recommended items
        with retrieved metadata, and prevents fabricated citations.
        """
        analysis["domain"] = canonical_domain
        analysis["status"] = "ready"

        retrieved_papers = knowledge.get("relevant_papers", [])
        retrieved_datasets = knowledge.get("relevant_datasets", [])
        retrieved_algorithms = knowledge.get("recommended_algorithms", [])

        # ------------------------------------------------------------
        # Build lookup tables from retrieved records
        # ------------------------------------------------------------
        paper_lookup = {}
        for item in retrieved_papers:
            m = item.get("metadata", {})
            t = m.get("title", "").strip().lower()
            if t:
                paper_lookup[t] = {
                    "metadata": m,
                    "id": item.get("id") or m.get("paper_id", "")
                }

        dataset_lookup = {}
        for item in retrieved_datasets:
            m = item.get("metadata", {})
            t = (m.get("title") or m.get("name", "")).strip().lower()
            if t:
                dataset_lookup[t] = {
                    "metadata": m,
                    "id": item.get("id") or m.get("dataset_id", "")
                }

        algorithm_lookup = {}
        for item in retrieved_algorithms:
            m = item.get("metadata", {})
            name = (m.get("name") or m.get("title", "")).strip()
            algo_id = m.get("algorithm_id") or item.get("id", "")
            if name:
                algorithm_lookup[name.lower()] = {
                    "name": name,
                    "algorithm_id": algo_id,
                    "domain": m.get("domain", canonical_domain),
                    "category": m.get("category", ""),
                    "complexity": m.get("complexity", ""),
                    "problem_types": m.get("problem_types", ""),
                    "recommended_applications": m.get("recommended_applications", ""),
                    "metadata": m
                }

        # ------------------------------------------------------------
        # 1. Enrich Research Papers
        # ------------------------------------------------------------
        guidance = analysis.get("research_guidance", [])
        if not retrieved_papers:
            # If no papers were retrieved from ChromaDB, do not allow invented paper citations
            analysis["research_guidance"] = []
        else:
            enriched_guidance = []
            for entry in guidance:
                if isinstance(entry, dict):
                    p_title = entry.get("paper", "")
                    matched = paper_lookup.get(p_title.lower())
                    if matched:
                        matched_meta = matched["metadata"]
                        entry["url"] = matched_meta.get("url", entry.get("url", ""))
                        entry["paper_id"] = matched_meta.get("paper_id") or matched["id"]
                        entry["year"] = matched_meta.get("year", "")
                        entry["domain"] = matched_meta.get("domain", canonical_domain)
                        entry["type"] = matched_meta.get("type", "paper")
                        enriched_guidance.append(entry)
                    # Exclude unretrieved papers to prevent fabrication
            analysis["research_guidance"] = enriched_guidance

        # ------------------------------------------------------------
        # 2. Enrich Datasets
        # ------------------------------------------------------------
        rec_datasets = analysis.get("recommended_datasets", [])
        if not retrieved_datasets:
            tagged_datasets = []
            for entry in rec_datasets:
                if isinstance(entry, dict):
                    entry.setdefault("source", "general_recommendation")
                    tagged_datasets.append(entry)
            analysis["recommended_datasets"] = tagged_datasets
        else:
            enriched_datasets = []
            for entry in rec_datasets:
                if isinstance(entry, dict):
                    d_name = entry.get("name", "")
                    matched = dataset_lookup.get(d_name.lower())
                    if matched:
                        matched_meta = matched["metadata"]
                        entry["dataset_id"] = matched_meta.get("dataset_id") or matched["id"]
                        entry["task"] = matched_meta.get("task", "")
                        entry["domain"] = matched_meta.get("domain", canonical_domain)
                        entry["url"] = matched_meta.get("url", entry.get("url", matched_meta.get("source", "")))
                        entry["type"] = matched_meta.get("type", "dataset")
                        entry["source_type"] = "knowledge_base"
                    else:
                        entry["source_type"] = "general_recommendation"
                        entry.setdefault("source", "general_recommendation")
                    enriched_datasets.append(entry)
            analysis["recommended_datasets"] = enriched_datasets

        # ------------------------------------------------------------
        # 3. Enrich Algorithms & Traceability
        # ------------------------------------------------------------
        raw_algos = analysis.get("recommended_algorithms", [])
        enriched_algos = []

        if not retrieved_algorithms:
            # If no algorithms were retrieved, label any generated as general recommendations without fake IDs
            for entry in raw_algos:
                if isinstance(entry, dict):
                    entry["source"] = "general_recommendation"
                    entry["algorithm_id"] = None
                    enriched_algos.append(entry)
                elif isinstance(entry, str):
                    enriched_algos.append({
                        "name": entry,
                        "algorithm_id": None,
                        "domain": canonical_domain,
                        "reason": f"Baseline algorithm for {canonical_domain}",
                        "source": "general_recommendation"
                    })
        else:
            for entry in raw_algos:
                if isinstance(entry, str):
                    entry = {"name": entry}
                if isinstance(entry, dict):
                    a_name = entry.get("name", "").strip()
                    matched_meta = algorithm_lookup.get(a_name.lower())
                    if matched_meta:
                        entry["name"] = matched_meta["name"]
                        entry["algorithm_id"] = matched_meta["algorithm_id"]
                        entry["domain"] = matched_meta["domain"]
                        entry["complexity"] = matched_meta["complexity"] or entry.get("complexity", "")
                        entry["source"] = "knowledge_base"
                        if not entry.get("reason"):
                            entry["reason"] = f"Domain-matched algorithm retrieved from knowledge base for {canonical_domain} tasks."
                        if matched_meta.get("problem_types") and not entry.get("problem_types"):
                            entry["problem_types"] = [matched_meta["problem_types"]]
                        if matched_meta.get("recommended_applications") and not entry.get("applications"):
                            entry["applications"] = [matched_meta["recommended_applications"]]
                        enriched_algos.append(entry)
                    else:
                        # Non-retrieved algorithm: mark explicitly as general recommendation with no fake ID
                        entry["source"] = "general_recommendation"
                        entry["algorithm_id"] = None
                        enriched_algos.append(entry)

            # If raw_algos was empty, populate from top retrieved algorithms
            if not enriched_algos and retrieved_algorithms:
                for item in retrieved_algorithms[:3]:
                    m = item.get("metadata", {})
                    name = m.get("name") or m.get("title", "Untitled")
                    algo_id = m.get("algorithm_id") or item.get("id", "")
                    enriched_algos.append({
                        "name": name,
                        "algorithm_id": algo_id,
                        "domain": m.get("domain", canonical_domain),
                        "reason": f"Top-ranked algorithm retrieved from knowledge base for {canonical_domain}.",
                        "complexity": m.get("complexity", ""),
                        "problem_types": [m.get("problem_types", "")] if m.get("problem_types") else [],
                        "applications": [m.get("recommended_applications", "")] if m.get("recommended_applications") else [],
                        "source": "knowledge_base"
                    })

        analysis["recommended_algorithms"] = enriched_algos

        # Synchronize recommended_models as list of algorithm names for backward compatibility
        if enriched_algos:
            analysis["recommended_models"] = [a["name"] for a in enriched_algos if isinstance(a, dict) and a.get("name")]
        elif not analysis.get("recommended_models"):
            analysis["recommended_models"] = []

        # ------------------------------------------------------------
        # 4. Enrich Dynamic Technologies & Reasoning
        # ------------------------------------------------------------
        raw_techs = analysis.get("recommended_technologies", [])
        enriched_techs = []
        for tech in raw_techs:
            if isinstance(tech, str):
                tech = {"name": tech}
            if isinstance(tech, dict):
                t_name = tech.get("name", "Unknown")
                t_cat = tech.get("category", "General Tool")
                t_purpose = tech.get("purpose", f"Implementation for {canonical_domain}")
                t_reason = tech.get("reason", f"Selected to implement {canonical_domain} models efficiently.")
                t_rel = tech.get("relationship_to_algorithm", "Enables model training, inference, or data processing")
                t_source = tech.get("source", "implementation_reasoning")
                if t_source != "knowledge_base":
                    t_source = "implementation_reasoning"
                enriched_techs.append({
                    "name": t_name,
                    "category": t_cat,
                    "purpose": t_purpose,
                    "reason": t_reason,
                    "relationship_to_algorithm": t_rel,
                    "source": t_source
                })

        # Fallback to dynamic domain technologies if empty
        if not enriched_techs:
            enriched_techs = self._generate_domain_technologies(canonical_domain, enriched_algos)

        analysis["recommended_technologies"] = enriched_techs

        # ------------------------------------------------------------
        # 5. Recommendation Reasoning
        # ------------------------------------------------------------
        reasoning = analysis.get("recommendation_reasoning", {})
        if not isinstance(reasoning, dict) or not reasoning.get("task_type"):
            algo_names = [a.get("name", "") for a in enriched_algos[:2] if isinstance(a, dict)]
            tech_names = [t.get("name", "") for t in enriched_techs[:3] if isinstance(t, dict)]
            analysis["recommendation_reasoning"] = {
                "task_type": f"Engineering problem in {canonical_domain}",
                "algorithm_rationale": f"Selected algorithms ({', '.join(algo_names)}) address the core modeling requirements.",
                "technology_rationale": f"Technologies ({', '.join(tech_names)}) provide the framework and runtime environment to execute these algorithms."
            }
        else:
            analysis["recommendation_reasoning"] = reasoning

        return analysis

    # ============================================================
    # 4. GENERATE GROUNDED ANALYSIS (CANONICAL METHOD)
    # ============================================================

    async def generate_analysis(
        self,
        title: str,
        description: str,
        domain: Optional[str] = None,
        knowledge: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generates grounded project analysis based on retrieved knowledge.
        Removes silent fallback failure — returns explicit error status if LLM fails.
        """
        knowledge = knowledge or {}
        canonical_domain = domain or "General AI"

        # 1. Build knowledge context
        knowledge_context = self.build_knowledge_context(knowledge)

        # 2. Build prompt
        prompt = self.build_analysis_prompt(
            title=title,
            description=description,
            domain=canonical_domain,
            knowledge_context=knowledge_context
        )

        # 3. Call LLM
        try:
            logger.info("Calling Gemini for grounded RAG analysis: '%s' (%s)", title, canonical_domain)
            response_text = await self.llm_service.generate(prompt)

            if not response_text:
                raise RAGAnalysisError("Gemini returned an empty response.")

            if response_text.startswith("Error:"):
                # Captures the actual error from LLMService without fake fallback
                logger.error("Gemini invocation failed: %s", response_text)
                return {
                    "status": "error",
                    "error": response_text,
                    "domain": canonical_domain,
                    "project_summary": f"AI analysis could not be generated: {response_text}",
                    "recommended_models": [],
                    "recommended_algorithms": [],
                    "recommended_technologies": [],
                    "recommendation_reasoning": {},
                    "recommended_datasets": [],
                    "research_guidance": [],
                    "risk_analysis": [],
                    "improvements": [],
                    "final_recommendation": f"Analysis failed due to LLM service error: {response_text}",
                }

            # 4. Parse JSON safely
            analysis = json.loads(_strip_markdown_fences(response_text))

            # 5. Validate & Enrich Traceability
            analysis = self._validate_and_enrich_traceability(analysis, knowledge, canonical_domain)

            # 6. Complexity Estimation (Step 5)
            from app.services.complexity_service import complexity_service
            analysis["complexity"] = complexity_service.estimate_complexity(
                title=title,
                description=description,
                domain=canonical_domain,
                algorithms=knowledge.get("recommended_algorithms", analysis.get("recommended_algorithms", [])),
                datasets=knowledge.get("relevant_datasets", analysis.get("recommended_datasets", [])),
                papers=knowledge.get("relevant_papers", []),
                similar_projects=knowledge.get("similar_projects", []),
                technologies=analysis.get("recommended_technologies", []),
                recommendation_reasoning=analysis.get("recommendation_reasoning", {}),
                algorithm_retrieval_mode=knowledge.get("algorithm_retrieval_mode", "domain_filtered")
            )

            return analysis

        except json.JSONDecodeError as jde:
            logger.exception("Failed to parse Gemini JSON output: %s", jde)
            return {
                "status": "error",
                "error": f"JSON parsing error: {str(jde)}",
                "domain": canonical_domain,
                "project_summary": "Failed to parse structured model response.",
                "recommended_models": [],
                "recommended_algorithms": [],
                "recommended_technologies": [],
                "recommendation_reasoning": {},
                "recommended_datasets": [],
                "research_guidance": [],
                "risk_analysis": [],
                "improvements": [],
                "final_recommendation": "Structured analysis generation failed.",
            }
        except Exception as e:
            logger.exception("RAG analysis generation failed: %s", e)
            return {
                "status": "error",
                "error": str(e),
                "domain": canonical_domain,
                "project_summary": f"Analysis failed: {str(e)}",
                "recommended_models": [],
                "recommended_algorithms": [],
                "recommended_technologies": [],
                "recommendation_reasoning": {},
                "recommended_datasets": [],
                "research_guidance": [],
                "risk_analysis": [],
                "improvements": [],
                "final_recommendation": f"Analysis could not be completed: {str(e)}",
            }

    # ============================================================
    # 5. ENTRY POINT FOR /rag/analyze ROUTER
    # ============================================================

    async def analyze_project(
        self,
        project_description: str,
        title: str = "Student Project",
        domain: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Unified handler for /rag/analyze.
        Delegates through the canonical domain resolution and knowledge retrieval pipeline.
        """
        from app.utils.domain_taxonomy import resolve_project_domain
        from app.services.project_service import project_service

        canonical_domain, domain_source, was_gemini_called = await resolve_project_domain(
            title=title,
            description=project_description,
            supplied_domain=domain,
            llm_service=self.llm_service
        )

        knowledge_query = f"""Project Title: {title}
Project Description: {project_description}
Project Domain: {canonical_domain}
Find similar projects, suitable algorithms, relevant datasets, and relevant research papers."""

        knowledge = await project_service._retrieve_knowledge(
            query=knowledge_query,
            domain=canonical_domain
        )

        return await self.generate_analysis(
            title=title,
            description=project_description,
            domain=canonical_domain,
            knowledge=knowledge
        )

    # ============================================================
    # 6. ROADMAP GENERATION (SUPPORTING ENDPOINT)
    # ============================================================

    async def generate_roadmap(
        self,
        project_title: str,
        domain: str,
        description: str = "",
        algorithms: Optional[List[Dict[str, Any]]] = None,
        technologies: Optional[List[Dict[str, Any]]] = None,
        datasets: Optional[List[Dict[str, Any]]] = None,
        papers: Optional[List[Dict[str, Any]]] = None,
        similar_projects: Optional[List[Dict[str, Any]]] = None,
        complexity: Optional[Dict[str, Any]] = None,
        recommendation_reasoning: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate dynamic, project-specific development roadmap.
        Operates directly via canonical RoadmapService; removes external localhost dependencies.
        """
        from app.services.roadmap_service import roadmap_service

        return await roadmap_service.generate_roadmap(
            project_title=project_title,
            domain=domain,
            description=description,
            algorithms=algorithms,
            technologies=technologies,
            datasets=datasets,
            papers=papers,
            similar_projects=similar_projects,
            complexity=complexity,
            recommendation_reasoning=recommendation_reasoning
        )

    # ============================================================
    # 7. ARCHITECTURE GENERATION (SUPPORTING ENDPOINT)
    # ============================================================

    async def generate_architecture(
        self,
        project_title: str,
        domain: str
    ) -> Dict[str, Any]:
        """
        Generate dynamic system architecture recommendations tailored
        to the project domain and task requirements.
        """
        model_label = settings.GEMINI_MODEL
        norm_domain = domain.lower()
        if "vision" in norm_domain:
            ai_stack = ["PyTorch", "TorchVision", "OpenCV", "ChromaDB", model_label]
            engine_tech = "PyTorch + OpenCV + Gemini"
            engine_role = "Image preprocessing, deep feature extraction, and grounded analysis"
        elif "nlp" in norm_domain or "language" in norm_domain or "rag" in norm_domain or "llm" in norm_domain or "generative" in norm_domain:
            ai_stack = ["PyTorch", "Hugging Face Transformers", "ChromaDB", model_label]
            engine_tech = "Hugging Face + ChromaDB + Gemini"
            engine_role = "Document chunking, vector embedding, and grounded LLM synthesis"
        elif "health" in norm_domain or "medical" in norm_domain:
            ai_stack = ["PyTorch", "MONAI", "SimpleITK", "ChromaDB", model_label]
            engine_tech = "PyTorch + MONAI + Gemini"
            engine_role = "Medical imaging / clinical data processing and grounded diagnostics guidance"
        elif "cyber" in norm_domain or "security" in norm_domain:
            ai_stack = ["Scikit-learn", "XGBoost", "PyTorch", "ChromaDB", model_label]
            engine_tech = "Scikit-learn + XGBoost + Gemini"
            engine_role = "Network telemetry anomaly detection and threat modeling"
        elif "time series" in norm_domain or "forecast" in norm_domain:
            ai_stack = ["PyTorch", "Prophet", "Statsmodels", "ChromaDB", model_label]
            engine_tech = "PyTorch + Prophet + Gemini"
            engine_role = "Sequential data modeling, trend decomposition, and forecasting"
        else:
            ai_stack = ["Python", "PyTorch", "Scikit-learn", "ChromaDB", model_label]
            engine_tech = "PyTorch + Scikit-learn + Gemini"
            engine_role = "Knowledge-grounded project analysis and model execution"

        return {
            "project_title": project_title,
            "domain": domain,
            "components": [
                {
                    "name": "Client Layer",
                    "tech": "React.js",
                    "role": "User Interface and Dashboard"
                },
                {
                    "name": "API Layer",
                    "tech": "FastAPI",
                    "role": "API routing, authentication, and validation"
                },
                {
                    "name": "AI Engine",
                    "tech": engine_tech,
                    "role": engine_role
                },
                {
                    "name": "Vector Database",
                    "tech": "ChromaDB",
                    "role": "Semantic knowledge retrieval"
                },
                {
                    "name": "Document Database",
                    "tech": "MongoDB",
                    "role": "Projects, datasets and research metadata"
                }
            ],
            "data_flow": [
                f"User submits {domain} project idea.",
                "FastAPI receives the request and resolves domain.",
                f"ProjectService retrieves domain-matched knowledge for {domain}.",
                "ChromaDB returns similar projects, algorithms, datasets and papers.",
                "Retrieved knowledge is passed to Gemini.",
                "Gemini generates grounded recommendations.",
                "Result is stored in MongoDB.",
                "Frontend displays the mentor recommendations."
            ],
            "tech_stack_recommendation": {
                "frontend": ["React", "CSS", "Axios"],
                "backend": ["Python", "FastAPI", "Motor"],
                "ai_rag": ai_stack,
                "database": ["MongoDB"]
            }
        }

    # ============================================================
    # 8. IMPLEMENTATION GUIDANCE (SUPPORTING ENDPOINT)
    # ============================================================

    async def generate_implementation(
        self,
        project_title: str,
        domain: str
    ) -> Dict[str, Any]:
        """Generate implementation guidance steps."""
        return {
            "project_title": project_title,
            "domain": domain,
            "steps": [
                {
                    "step": 1,
                    "action": "Environment Setup",
                    "details": "Configure Python environment and install project dependencies."
                },
                {
                    "step": 2,
                    "action": "Knowledge Ingestion",
                    "details": "Import projects, algorithms, datasets and research papers into MongoDB and ChromaDB."
                },
                {
                    "step": 3,
                    "action": "RAG Retrieval",
                    "details": "Generate embeddings and retrieve semantically relevant knowledge."
                },
                {
                    "step": 4,
                    "action": "Gemini Analysis",
                    "details": "Pass retrieved knowledge to Gemini for grounded project recommendations."
                },
                {
                    "step": 5,
                    "action": "FastAPI Integration",
                    "details": "Expose the AI mentor functionality through REST APIs."
                }
            ],
            "best_practices": [
                "Validate user input before processing.",
                "Use semantic retrieval instead of keyword-only search.",
                "Ground Gemini responses using retrieved knowledge.",
                "Do not invent datasets or research papers.",
                "Store generated project analysis in MongoDB."
            ]
        }


# Global canonical RAG service singleton
rag_service = RAGService()
