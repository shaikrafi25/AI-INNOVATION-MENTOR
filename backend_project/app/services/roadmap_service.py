# app/services/roadmap_service.py

"""
Dynamic Project Roadmap Service for AI Innovation Mentor.

Responsibilities:
1. Generate dynamic, project-specific roadmaps based on:
   - Resolved canonical domain (Step 2)
   - Retrieved research papers (Step 2)
   - Retrieved datasets (Step 2/3)
   - Recommended algorithms and problem types (Step 4)
   - Recommended technologies and categories (Step 4)
   - Multi-factor complexity estimation and effort ranges (Step 5)
   - Implementation challenges and assumptions (Step 5)
2. Ensure project-specific phases rather than static generic templates:
   - Computer Vision: image preprocessing, spatial resizing, augmentations.
   - NLP / RAG: document chunking, embeddings, vector indexing, retrieval evaluation.
   - Healthcare AI: clinical safety validation, class imbalance, false negative analysis.
   - Time Series: temporal splits, lag engineering, leakage prevention.
   - Frontend/API: included only if recommended in the technology stack.
3. Establish a logically valid DAG dependency graph across phases.
4. Derive phase effort and timeline proportionally from Step 5 complexity hours.
5. Provide actionable milestones, deliverables, validation tasks, and risk mitigations.
6. Support grounded Gemini generation with robust, deterministic fallback (source='gemini_grounded' vs 'deterministic_fallback').
7. Maintain strict evidence traceability with zero fabricated IDs.
"""

import json
import logging
import math
from typing import Any, Dict, List, Optional, Tuple

from app.services.llm_service import llm_service, LLMService

logger = logging.getLogger("app.services.roadmap")


class RoadmapService:
    """
    Dynamic, explainable, and grounded project roadmap generator.
    """

    def __init__(self, llm: Optional[LLMService] = None):
        self.llm_service = llm or llm_service

    # ============================================================
    # 1. DETERMINISTIC ROADMAP GENERATOR (PRIMARY / FALLBACK)
    # ============================================================

    def _generate_deterministic_roadmap(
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
        Constructs a project-specific roadmap deterministically from structured inputs.
        Guarantees coherence with domain, algorithms, technologies, and complexity effort.
        """
        algorithms = algorithms or []
        technologies = technologies or []
        datasets = datasets or []
        papers = papers or []
        similar_projects = similar_projects or []
        complexity = complexity or {}

        # ------------------------------------------------------------
        # 1. Analyze Complexity & Effort Allocation
        # ------------------------------------------------------------
        effort = complexity.get("estimated_effort", {})
        min_total_hours = effort.get("min_hours", 60)
        max_total_hours = effort.get("max_hours", 120)
        estimated_weeks = effort.get("estimated_weeks", "4-6 weeks (part-time, ~15-20 hrs/week)")
        complexity_score = complexity.get("score", 50.0)
        complexity_level = complexity.get("level", "Moderate")

        # ------------------------------------------------------------
        # 2. Extract Key Domain, Algorithm, and Tech Characteristics
        # ------------------------------------------------------------
        norm_domain = domain.lower()
        desc_lower = description.lower()

        is_cv = "vision" in norm_domain or any(k in desc_lower for k in ["image", "leaf", "plant", "camera", "photo", "visual"])
        is_nlp = "nlp" in norm_domain or "language" in norm_domain or "rag" in norm_domain or "generative" in norm_domain
        is_health = "health" in norm_domain or "medical" in norm_domain
        is_timeseries = "time series" in norm_domain or "forecast" in norm_domain

        # Extract algorithm names
        algo_names = []
        for a in algorithms:
            if isinstance(a, dict):
                name = a.get("name") or a.get("metadata", {}).get("name")
                if name:
                    algo_names.append(name)
        algo_str = ", ".join(algo_names[:3]) if algo_names else "recommended machine learning models"

        # Check tech stack capabilities
        tech_names = [str(t.get("name", "")).lower() for t in technologies if isinstance(t, dict)]
        tech_display_names = [t.get("name", "") for t in technologies if isinstance(t, dict) and t.get("name")]
        has_frontend = any("react" in t or "web" in t or "frontend" in t for t in tech_names)
        has_api = any("fastapi" in t or "flask" in t or "api" in t for t in tech_names) or len(tech_names) >= 4
        has_vector_db = any("chroma" in t or "vector" in t or "pinecone" in t for t in tech_names)

        # Check dataset availability
        has_retrieved_datasets = len(datasets) > 0
        dataset_names = [d.get("name") or d.get("id") for d in datasets if isinstance(d, dict) and (d.get("name") or d.get("id"))]
        dataset_str = ", ".join(str(d) for d in dataset_names[:2]) if dataset_names else ""

        # Check paper availability
        paper_titles = [p.get("title") or p.get("id") for p in papers if isinstance(p, dict) and (p.get("title") or p.get("id"))]
        paper_str = f"literature baselines ({paper_titles[0][:40]}...)" if paper_titles else "academic benchmarks"

        # ------------------------------------------------------------
        # 3. Dynamic Phase Definition
        # ------------------------------------------------------------
        raw_phases: List[Dict[str, Any]] = []

        # --- Phase 1: Problem Formulation & Literature Review ---
        p1_tasks = [
            f"Analyze operational requirements for {project_title} in {domain}.",
            f"Review benchmark methodologies from retrieved {paper_str} to establish baseline metrics.",
            f"Define quantitative evaluation criteria (accuracy, latency, convergence goals).",
            "Initialize repository, version control, and virtual environment dependencies."
        ]
        raw_phases.append({
            "phase_id": "phase_1",
            "name": "Problem Formulation & Literature Review",
            "objective": f"Establish grounded research foundations and metric targets for {project_title}.",
            "weight": 0.15,
            "tasks": p1_tasks,
            "goals": [
                f"Formulate unambiguous problem scope for {domain}",
                "Synthesize state-of-the-art baselines from literature"
            ],
            "deliverables": [
                "Formal project requirements and scope specification",
                "Literature benchmark summary matrix"
            ],
            "dependencies": [],
            "validation": [
                "Verification of problem constraints against stakeholders",
                "Confirmation of measurable baseline target metrics"
            ],
            "milestone": "M1: Project Charter & Research Baselines Established"
        })

        # --- Phase 2: Domain Data Preparation ---
        if is_cv:
            p2_name = "Image Data Ingestion, Cleaning & Augmentation"
            p2_obj = "Curate and augment image samples to build a robust vision training corpus."
            if has_retrieved_datasets:
                p2_tasks = [
                    f"Acquire candidate datasets ({dataset_str}) from verified knowledge base.",
                    "Inspect image distributions, aspect ratios, and color channel consistency.",
                    "Implement spatial preprocessing: resolution normalization, center cropping, and standard tensor scaling.",
                    "Apply geometric and photometric augmentations (rotation, flips, color jitter via Albumentations) to prevent overfitting.",
                    "Partition into strictly stratified train, validation, and test splits."
                ]
            else:
                p2_tasks = [
                    "Define camera capture and field data collection protocol for target plant leaves.",
                    "Clean raw photos to remove corrupted, out-of-focus, or uninformative frames.",
                    "Establish standardized bounding box / category annotation rubric.",
                    "Implement spatial normalization and Albumentations augmentation pipeline.",
                    "Partition stratified subsets ensuring zero environmental leakage across splits."
                ]
            p2_deliverables = [
                "Preprocessed and normalized image dataset repository",
                "Automated data loader pipeline with augmentation hooks"
            ]
            p2_validation = [
                "Class balance inspection across all categories",
                "Visual verification of augmentation fidelity (no artifact introduction)"
            ]
        elif is_nlp or has_vector_db:
            p2_name = "Corpus Ingestion, Chunking & Vector Indexing"
            p2_obj = "Build an embedding-based semantic retrieval and text preprocessing pipeline."
            p2_tasks = [
                "Collect and extract textual content from domain knowledge sources.",
                "Implement semantic chunking with sliding token windows and overlap.",
                "Generate dense vector embeddings using domain-appropriate embedding models.",
                "Construct and persist ChromaDB vector collections for low-latency retrieval.",
                "Validate retrieval accuracy on representative domain queries."
            ]
            p2_deliverables = [
                "Cleaned text corpus and chunk metadata repository",
                "Persisted ChromaDB collection index"
            ]
            p2_validation = [
                "Retrieval recall@k evaluation on synthetic query suite",
                "Chunk coherence and boundary integrity verification"
            ]
        elif is_health:
            p2_name = "Clinical Data Verification, Imbalance Handling & Preprocessing"
            p2_obj = "Prepare high-stakes clinical features with strict data hygiene and privacy preservation."
            p2_tasks = [
                "Audit dataset features for missing clinical observations and recording anomalies.",
                "Apply anonymization protocols to ensure patient confidentiality.",
                "Implement imputation and robust scaling for physiological indicators.",
                "Apply SMOTE or cost-sensitive class balancing to mitigate diagnostic false negatives.",
                "Partition patient-level cross-validation folds ensuring zero patient overlap."
            ]
            p2_deliverables = [
                "Audited clinical feature matrix with privacy compliance checks",
                "Patient-isolated cross-validation fold splits"
            ]
            p2_validation = [
                "Statistical distribution checks pre- and post-imputation",
                "Verification that no patient data spans train and test folds"
            ]
        elif is_timeseries:
            p2_name = "Time Series Alignment, Lag Engineering & Temporal Splitting"
            p2_obj = "Construct stationary sequence features avoiding temporal forward look-ahead leakage."
            p2_tasks = [
                "Resample observation timestamps to uniform intervals and interpolate missing values.",
                "Decompose seasonal trends, cycle components, and perform stationarity transformations.",
                "Generate autoregressive lag features, rolling statistics, and calendar indicators.",
                "Enforce chronological train/validation/test cutoff splits without shuffling."
            ]
            p2_deliverables = [
                "Chronologically indexed feature dataset",
                "Temporal cross-validation split configuration"
            ]
            p2_validation = [
                "Verification that future observation timestamps never leak into past features",
                "Augmented Dickey-Fuller stationarity tests on transformed series"
            ]
        else:
            p2_name = "Data Collection, Feature Engineering & Preprocessing"
            p2_obj = "Curate and prepare structured dataset features for baseline model development."
            p2_tasks = [
                "Ingest raw data sources and inspect tabular feature distributions.",
                "Perform outlier detection, missing value imputation, and categorical encoding.",
                "Engineer domain-specific interaction features and normalize numeric ranges.",
                "Construct reproducible data ingestion scripts."
            ]
            p2_deliverables = [
                "Cleaned dataset feature repository",
                "Feature transformation and serialization pipeline"
            ]
            p2_validation = [
                "Data schema validation via Pydantic/Pandas schemas",
                "Train/validation distribution similarity validation"
            ]

        raw_phases.append({
            "phase_id": "phase_2",
            "name": p2_name,
            "objective": p2_obj,
            "weight": 0.25,
            "tasks": p2_tasks,
            "goals": [
                f"Complete data curation matching {domain} best practices",
                "Prevent data leakage across evaluation partitions"
            ],
            "deliverables": p2_deliverables,
            "dependencies": ["phase_1"],
            "validation": p2_validation,
            "milestone": "M2: Data Curation & Preprocessing Pipeline Validated"
        })

        # --- Phase 3: Algorithm Development & Model Training ---
        p3_tasks = [
            f"Implement baseline modeling pipeline utilizing {algo_str}.",
            "Configure loss functions, regularization, and gradient descent optimizers.",
            "Execute iterative training runs across validation splits with early stopping.",
            "Tune critical hyperparameters (learning rates, batch sizes, tree depth/regularization).",
            "Log training metrics, loss convergence curves, and hardware resource consumption."
        ]
        raw_phases.append({
            "phase_id": "phase_3",
            "name": "Model Architecture & Algorithm Training",
            "objective": f"Train, optimize, and fine-tune {algo_str} on prepared training representations.",
            "weight": 0.25,
            "tasks": p3_tasks,
            "goals": [
                f"Achieve stable model convergence for {algo_str}",
                "Maximize validation performance while minimizing overfitting"
            ],
            "deliverables": [
                "Serialized model checkpoint files and architecture definitions",
                "Comprehensive hyperparameter configuration and training experiment logs"
            ],
            "dependencies": ["phase_2"],
            "validation": [
                "Validation loss plateau monitoring to avoid catastrophic overfitting",
                "Comparative training performance logging against baseline models"
            ],
            "milestone": "M3: Core Model Trained & Checkpoint Validated"
        })

        # --- Phase 4: Model Evaluation, Error Analysis & Validation ---
        if is_cv:
            eval_metrics = "top-1 classification accuracy, macro F1-score, confusion matrix, and Grad-CAM visual interpretability"
        elif is_health:
            eval_metrics = "sensitivity (recall), specificity, ROC-AUC, and clinical false-negative threshold analysis"
        elif is_nlp:
            eval_metrics = "retrieval recall@k, BLEU/ROUGE overlap, answer relevancy, and hallucination reduction rates"
        elif is_timeseries:
            eval_metrics = "Mean Absolute Error (MAE), RMSE, and directional symmetry"
        else:
            eval_metrics = "precision, recall, F1-score, and ROC-AUC curves"

        p4_tasks = [
            f"Evaluate final model checkpoint on isolated test split using {eval_metrics}.",
            "Conduct structured error analysis to isolate systematic failure modes and difficult classes.",
            f"Perform ablation studies comparing {algo_str} against literature benchmarks from retrieved papers.",
            "Measure single-sample and batch inference latency under simulated production loads."
        ]
        raw_phases.append({
            "phase_id": "phase_4",
            "name": "Model Evaluation, Error Analysis & Benchmarking",
            "objective": "Thoroughly benchmark model performance, robustness, and error profiles.",
            "weight": 0.15,
            "tasks": p4_tasks,
            "goals": [
                f"Establish statistically rigorous evaluation across {eval_metrics}",
                "Verify performance superiority over baseline benchmarks"
            ],
            "deliverables": [
                "Formal model evaluation report with ablation study charts",
                "Confusion matrix and failure analysis documentation"
            ],
            "dependencies": ["phase_3"],
            "validation": [
                "Statistical significance testing of performance gains",
                "Independent test split holdout integrity verification"
            ],
            "milestone": "M4: Comprehensive Model Evaluation & Ablations Verified"
        })

        # --- Phase 5: Backend API / System Integration ---
        # Include API phase if backend API or multiple technologies exist
        if has_api or len(technologies) >= 3:
            p5_tasks = [
                "Design RESTful API schemas using FastAPI and Pydantic for inference requests/responses.",
                "Integrate trained model pipeline with asynchronous endpoint handler.",
                "Implement input validation, image/text parsing, and error response handling.",
                "Develop unit and integration tests covering API edge cases and malformed payloads."
            ]
            raw_phases.append({
                "phase_id": "phase_5",
                "name": "Backend API & Inference Integration",
                "objective": "Expose the validated machine learning pipeline as an asynchronous REST service.",
                "weight": 0.10,
                "tasks": p5_tasks,
                "goals": [
                    "Build robust, production-ready inference API",
                    "Ensure sub-second endpoint response times"
                ],
                "deliverables": [
                    "FastAPI service code with OpenAPI/Swagger documentation",
                    "Integration test suite with automated test coverage"
                ],
                "dependencies": ["phase_4"],
                "validation": [
                    "Automated API contract testing via Pytest",
                    "End-to-end payload validation tests"
                ],
                "milestone": "M5: Backend Inference Service Functional & Tested"
            })

        # --- Phase 6: Frontend Client OR System Packaging & Final Validation ---
        if has_frontend:
            p6_name = "Client UI Integration & End-to-End Validation"
            p6_obj = "Build interactive web interface and conduct end-to-end user acceptance testing."
            p6_tasks = [
                "Implement React interface components for user query/file submission and result presentation.",
                "Connect client components to FastAPI backend via Axios.",
                "Render prediction confidence metrics, visual highlights, and diagnostic summaries.",
                "Conduct end-to-end user acceptance tests across typical interaction scenarios."
            ]
            p6_deliverables = [
                "Functional React frontend application",
                "End-to-end test validation report"
            ]
            p6_milestone = "M6: Frontend Client Integrated & End-to-End Validated"
            prev_phase = "phase_5"
        else:
            p6_name = "System Packaging, Deployment Preparation & Final Verification"
            p6_obj = "Containerize application services, benchmark throughput, and finalize technical documentation."
            p6_tasks = [
                "Write Dockerfile and container configuration for reproducible execution.",
                "Benchmark concurrent request latency and GPU/CPU memory consumption.",
                "Compile comprehensive deployment guide, API documentation, and architecture diagrams.",
                "Execute final end-to-end verification smoke tests on packaged container."
            ]
            p6_deliverables = [
                "Production Docker container configuration",
                "Technical architecture documentation and deployment runbook"
            ]
            p6_milestone = "M6: Packaged System Verified & Documented"
            prev_phase = "phase_5" if has_api or len(technologies) >= 3 else "phase_4"

        raw_phases.append({
            "phase_id": f"phase_{len(raw_phases) + 1}",
            "name": p6_name,
            "objective": p6_obj,
            "weight": 0.10,
            "tasks": p6_tasks,
            "goals": [
                "Package complete solution for reproducible deployment",
                "Verify end-to-end system reliability and documentation"
            ],
            "deliverables": p6_deliverables,
            "dependencies": [prev_phase],
            "validation": [
                "End-to-end smoke test execution from client request to model output",
                "Container build and startup verification"
            ],
            "milestone": p6_milestone
        })

        # ------------------------------------------------------------
        # 4. Normalize Phase Weights & Distribute Effort
        # ------------------------------------------------------------
        total_weight = sum(p["weight"] for p in raw_phases)
        normalized_phases: List[Dict[str, Any]] = []

        total_phases = len(raw_phases)
        running_min_hours = 0
        running_max_hours = 0

        # Calculate week duration based on complexity estimated weeks
        # Parse weeks count from string e.g. "7-11 weeks" -> 7 to 11
        min_weeks = 4
        max_weeks = 8
        if "weeks" in estimated_weeks.lower():
            try:
                parts = estimated_weeks.split("weeks")[0].strip().split("-")
                if len(parts) == 2:
                    min_weeks = max(2, int(parts[0].strip()))
                    max_weeks = max(min_weeks, int(parts[1].strip()))
            except Exception:
                pass

        start_week = 1
        for idx, rp in enumerate(raw_phases):
            phase_idx = idx + 1
            norm_w = rp["weight"] / total_weight

            p_min_h = max(8, int(round(min_total_hours * norm_w)))
            p_max_h = max(p_min_h + 4, int(round(max_total_hours * norm_w)))

            running_min_hours += p_min_h
            running_max_hours += p_max_h

            phase_weeks_span = max(1, int(math.ceil((max_weeks - min_weeks + 1) * norm_w * 1.5)))
            end_week = start_week + phase_weeks_span - 1
            if phase_idx == total_phases:
                end_week = max(end_week, max_weeks)

            week_label = f"Week {start_week}" if start_week == end_week else f"Weeks {start_week}-{end_week}"
            start_week = end_week + 1

            duration_str = f"{week_label} ({p_min_h}-{p_max_h} hours)"

            normalized_phases.append({
                "phase_id": rp["phase_id"],
                "phase": phase_idx,
                "name": rp["name"],
                "title": rp["name"],
                "objective": rp["objective"],
                "duration": duration_str,
                "duration_hours": {
                    "min": p_min_h,
                    "max": p_max_h
                },
                "tasks": rp["tasks"],
                "goals": rp["goals"],
                "deliverables": rp["deliverables"],
                "dependencies": rp["dependencies"],
                "validation": rp["validation"],
                "milestone": rp["milestone"]
            })

        # ------------------------------------------------------------
        # 5. Compile Milestones, Deliverables & Explicit Dependencies
        # ------------------------------------------------------------
        milestones = [
            {
                "milestone_id": f"m{idx + 1}",
                "name": p["milestone"],
                "target_phase": p["phase_id"],
                "criteria": p["validation"][0] if p["validation"] else "Phase deliverables completed."
            }
            for idx, p in enumerate(normalized_phases)
        ]

        all_deliverables = []
        for p in normalized_phases:
            all_deliverables.extend(p["deliverables"])

        explicit_dependencies = []
        for p in normalized_phases:
            for dep in p["dependencies"]:
                explicit_dependencies.append({
                    "from_phase": dep,
                    "to_phase": p["phase_id"],
                    "reason": f"{p['name']} requires verified outputs and datasets from prerequisite {dep}."
                })

        validation_strategy = [
            "Data hygiene & leakage prevention: independent holdout test partitions strictly isolated.",
            "Quantitative model benchmarking: cross-validated evaluation against published literature metrics.",
            "API and system contract testing: automated integration assertions covering boundary payloads.",
            "End-to-end verification: end-to-end user scenario validation from raw input to prediction output."
        ]

        # ------------------------------------------------------------
        # 6. Risk Management & Mitigations (Derived from Step 5)
        # ------------------------------------------------------------
        key_challenges = complexity.get("key_challenges", [])
        risks: List[Dict[str, Any]] = []

        if key_challenges:
            for idx, ch in enumerate(key_challenges[:3]):
                target_p = "phase_2" if ("data" in ch.lower() or "visual" in ch.lower()) else ("phase_3" if "model" in ch.lower() or "overfitting" in ch.lower() else "phase_5")
                risks.append({
                    "risk": ch,
                    "phase": target_p,
                    "mitigation": f"Implement rigorous validation criteria and automated assertions during {target_p}."
                })
        else:
            risks.append({
                "risk": "Data distribution shift or limited sample volume",
                "phase": "phase_2",
                "mitigation": "Apply synthetic augmentation and regularized cross-validation splits."
            })
            risks.append({
                "risk": "Model overfitting on initial training iterations",
                "phase": "phase_3",
                "mitigation": "Employ dropout, weight decay, early stopping, and hyperparameter pruning."
            })

        # ------------------------------------------------------------
        # 7. Traceability Evidence Compilation
        # ------------------------------------------------------------
        evidence = {
            "domain": domain,
            "algorithms": [
                str(a.get("id") or a.get("metadata", {}).get("id") or a.get("name"))
                for a in algorithms if isinstance(a, dict) and (a.get("id") or a.get("metadata", {}).get("id") or a.get("name"))
            ],
            "datasets": [
                str(d.get("id") or d.get("metadata", {}).get("id") or d.get("name"))
                for d in datasets if isinstance(d, dict) and (d.get("id") or d.get("metadata", {}).get("id") or d.get("name"))
            ],
            "papers": [
                str(p.get("id") or p.get("metadata", {}).get("id") or p.get("title"))
                for p in papers if isinstance(p, dict) and (p.get("id") or p.get("metadata", {}).get("id") or p.get("title"))
            ],
            "similar_projects": [
                str(sp.get("id") or sp.get("metadata", {}).get("id") or sp.get("title"))
                for sp in similar_projects if isinstance(sp, dict) and (sp.get("id") or sp.get("metadata", {}).get("id") or sp.get("title"))
            ],
            "complexity_score": complexity_score,
            "complexity_level": complexity_level
        }

        # ------------------------------------------------------------
        # 8. Return Full Roadmap Object
        # ------------------------------------------------------------
        return {
            "project_title": project_title,
            "project_goal": f"Deliver a validated {domain} solution for '{project_title}' leveraging {algo_str}.",
            "domain": domain,
            "total_estimated_duration": estimated_weeks,
            "total_estimated_hours": {
                "min": running_min_hours,
                "max": running_max_hours
            },
            "phases": normalized_phases,
            "milestones": milestones,
            "deliverables": all_deliverables,
            "dependencies": explicit_dependencies,
            "validation_strategy": validation_strategy,
            "risks": risks,
            "evidence": evidence,
            "source": "deterministic_fallback"
        }

    # ============================================================
    # 2. GEMINI PROMPT BUILDER
    # ============================================================

    def _build_roadmap_prompt(
        self,
        project_title: str,
        domain: str,
        description: str,
        algorithms: List[Dict[str, Any]],
        technologies: List[Dict[str, Any]],
        datasets: List[Dict[str, Any]],
        papers: List[Dict[str, Any]],
        complexity: Dict[str, Any]
    ) -> str:
        """
        Builds a grounded, strictly formatted prompt instructing Gemini to produce
        a project-specific roadmap without fabricating non-existent IDs.
        """
        algo_names = [a.get("name", "") for a in algorithms if isinstance(a, dict) and a.get("name")]
        tech_names = [t.get("name", "") for t in technologies if isinstance(t, dict) and t.get("name")]
        dataset_names = [d.get("name") or d.get("id") for d in datasets if isinstance(d, dict)]
        paper_titles = [p.get("title") or p.get("id") for p in papers if isinstance(p, dict)]
        comp_level = complexity.get("level", "Moderate")
        comp_score = complexity.get("score", 50.0)
        effort = complexity.get("estimated_effort", {})
        min_h = effort.get("min_hours", 60)
        max_h = effort.get("max_hours", 120)
        weeks = effort.get("estimated_weeks", "4-6 weeks")

        return f"""You are the Lead AI Systems Architect on the AI Innovation Mentor platform.
Generate a tailored, professional development roadmap for the following project.

PROJECT DETAILS:
- Title: {project_title}
- Domain: {domain}
- Problem Statement: {description or project_title}
- Complexity Level: {comp_level} (Score: {comp_score}/100)
- Estimated Effort Budget: {min_h}-{max_h} hours ({weeks})

GROUNDED CONTEXT (Only reference these actual items):
- Recommended Algorithms: {json.dumps(algo_names[:4])}
- Recommended Technologies: {json.dumps(tech_names[:5])}
- Retrieved Datasets: {json.dumps(dataset_names[:3])}
- Retrieved Literature Baselines: {json.dumps(paper_titles[:3])}
- Key Challenges: {json.dumps(complexity.get("key_challenges", [])[:3])}

STRICT ARCHITECTURAL RULES:
1. DO NOT return a generic template (e.g. standard "step 1 define, step 2 data, step 3 train").
2. Tailor phases directly to the domain ({domain}), algorithms, and technology stack.
3. For Computer Vision, include image preprocessing, spatial resizing, and augmentations.
4. For NLP/RAG, include chunking, embedding generation, vector indexing, and retrieval evaluation.
5. If no frontend is in the technology stack, DO NOT invent a frontend development phase.
6. The sum of phase hours MUST align with the total budget ({min_h}-{max_h} hours).
7. Ensure all phase dependencies form a valid DAG (phase N can only depend on phase < N).
8. Return ONLY valid, parseable JSON matching the schema below. No markdown explanations outside JSON.

JSON SCHEMA EXPECTED:
{{
  "project_title": "{project_title}",
  "project_goal": "Concise summary of project goal",
  "domain": "{domain}",
  "total_estimated_duration": "{weeks}",
  "total_estimated_hours": {{"min": {min_h}, "max": {max_h}}},
  "phases": [
    {{
      "phase_id": "phase_1",
      "phase": 1,
      "name": "Phase Name",
      "title": "Phase Name",
      "objective": "Clear phase objective",
      "duration": "Weeks 1-2 (20-30 hours)",
      "duration_hours": {{"min": 20, "max": 30}},
      "tasks": ["Task 1", "Task 2", "Task 3"],
      "goals": ["Goal 1", "Goal 2"],
      "deliverables": ["Deliverable 1", "Deliverable 2"],
      "dependencies": [],
      "validation": ["Validation criteria 1"],
      "milestone": "M1: Key Milestone Description"
    }}
  ],
  "milestones": [
    {{
      "milestone_id": "m1",
      "name": "Milestone Name",
      "target_phase": "phase_1",
      "criteria": "Verification criteria"
    }}
  ],
  "deliverables": ["Deliverable summary list"],
  "dependencies": [
    {{
      "from_phase": "phase_1",
      "to_phase": "phase_2",
      "reason": "Why phase 2 needs phase 1"
    }}
  ],
  "validation_strategy": ["Validation point 1", "Validation point 2"],
  "risks": [
    {{
      "risk": "Technical risk description",
      "phase": "phase_2",
      "mitigation": "Mitigation strategy"
    }}
  ]
}}
"""

    # ============================================================
    # 3. MAIN ENTRY POINT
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
        recommendation_reasoning: Optional[Dict[str, Any]] = None,
        use_llm: bool = False
    ) -> Dict[str, Any]:
        """
        Main entry point for dynamic project roadmap generation.
        When use_llm=True, attempts Gemini-grounded synthesis with deterministic fallback.
        When use_llm=False, immediately produces the deterministic project-specific roadmap.
        """
        algorithms = algorithms or []
        technologies = technologies or []
        datasets = datasets or []
        papers = papers or []
        similar_projects = similar_projects or []
        complexity = complexity or {}

        # 1. Generate deterministic roadmap as gold standard & immediate fallback
        deterministic_roadmap = self._generate_deterministic_roadmap(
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

        if not use_llm:
            return deterministic_roadmap

        # 2. Attempt LLM generation if use_llm is True
        prompt = self._build_roadmap_prompt(
            project_title=project_title,
            domain=domain,
            description=description,
            algorithms=algorithms,
            technologies=technologies,
            datasets=datasets,
            papers=papers,
            complexity=complexity
        )

        try:
            logger.info("Requesting Gemini-grounded roadmap for '%s' (%s)", project_title, domain)
            response_text = await self.llm_service.generate(prompt)

            if not response_text or response_text.startswith("Error:"):
                logger.warning("Gemini roadmap generation unavailable: %s. Using deterministic fallback.", response_text)
                return deterministic_roadmap

            # Parse JSON safely
            cleaned = response_text.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned.rsplit("```", 1)[0]
            parsed = json.loads(cleaned.strip())

            # Validate basic required structure
            if not isinstance(parsed, dict) or "phases" not in parsed or not isinstance(parsed["phases"], list):
                logger.warning("Gemini output missing valid 'phases' list. Using deterministic fallback.")
                return deterministic_roadmap

            # Enrich with evidence and mark source
            parsed["source"] = "gemini_grounded"
            parsed["evidence"] = deterministic_roadmap.get("evidence", {})
            if "total_estimated_duration" not in parsed:
                parsed["total_estimated_duration"] = deterministic_roadmap["total_estimated_duration"]
            if "total_estimated_hours" not in parsed:
                parsed["total_estimated_hours"] = deterministic_roadmap["total_estimated_hours"]

            # Ensure backward compatibility attributes in each phase
            for p in parsed["phases"]:
                if isinstance(p, dict):
                    if "title" not in p and "name" in p:
                        p["title"] = p["name"]
                    elif "name" not in p and "title" in p:
                        p["name"] = p["title"]
                    if "goals" not in p and "tasks" in p:
                        p["goals"] = p["tasks"][:2]
                    if "deliverables" not in p:
                        p["deliverables"] = ["Phase milestone deliverables"]

            logger.info("Successfully generated Gemini-grounded roadmap for '%s'", project_title)
            return parsed

        except Exception as e:
            logger.warning("Exception during Gemini roadmap generation (%s); using deterministic fallback.", e)
            return deterministic_roadmap


# Global singleton instance
roadmap_service = RoadmapService()
