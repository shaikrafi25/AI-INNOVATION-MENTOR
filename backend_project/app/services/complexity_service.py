# app/services/complexity_service.py

"""
Complexity Service for AI Innovation Mentor.

Responsibilities:
1. Provide a transparent, deterministic multi-factor complexity estimation model.
2. Evaluate 6 weighted complexity dimensions:
   - Algorithm Complexity (weight: 0.25)
   - Data Complexity (weight: 0.20)
   - Technology & Integration Complexity (weight: 0.20)
   - Scope & Architecture Complexity (weight: 0.15)
   - Research & Experimentation Complexity (weight: 0.10)
   - Deployment Complexity (weight: 0.10)
3. Calculate normalized score clamped to [0, 100] with continuous half-open intervals:
   - [0.0, 30.0]  (0-30):   Low
   - (30.0, 60.0] (31-60):  Moderate
   - (60.0, 80.0] (61-80):  High
   - (80.0, 100.0] (81-100): Very High
4. Provide practical estimated effort ranges (min_hours, max_hours, unit).
5. Extract key implementation challenges tailored to project characteristics.
6. Explicitly state assumptions and limitations (KNOWN, ESTIMATED, UNKNOWN).
7. Preserve full evidence traceability (algorithm IDs, dataset IDs, project IDs, tech sources).
8. Ensure 100% deterministic calculation given structured inputs (no arbitrary LLM numbers).
"""

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger("app.services.complexity")


class ComplexityService:
    """
    Explainable, deterministic project complexity estimator.
    """

    # ============================================================
    # 1. MODEL WEIGHTS (Must sum to 1.00)
    # ============================================================
    WEIGHT_ALGORITHM: float = 0.25
    WEIGHT_DATA: float = 0.20
    WEIGHT_TECHNOLOGY: float = 0.20
    WEIGHT_SCOPE: float = 0.15
    WEIGHT_RESEARCH: float = 0.10
    WEIGHT_DEPLOYMENT: float = 0.10

    # Threshold boundaries
    THRESHOLD_LOW_MAX: float = 30.0
    THRESHOLD_MODERATE_MAX: float = 60.0
    THRESHOLD_HIGH_MAX: float = 80.0

    # Domain baseline difficulty
    DOMAIN_BASELINES: Dict[str, float] = {
        "Healthcare / Medical AI": 65.0,
        "Healthcare AI": 65.0,
        "Computer Vision": 60.0,
        "Natural Language Processing": 55.0,
        "NLP": 55.0,
        "LLM / RAG": 65.0,
        "Generative AI": 65.0,
        "Speech / Audio": 60.0,
        "Audio & Speech Processing": 60.0,
        "Time Series": 50.0,
        "Time Series & Forecasting": 50.0,
        "Cybersecurity": 60.0,
        "Robotics": 70.0,
        "Reinforcement Learning": 75.0,
        "General AI": 50.0,
    }

    # ============================================================
    # 2. FACTOR EVALUATORS
    # ============================================================

    def _evaluate_algorithm_factor(
        self,
        algorithms: List[Dict[str, Any]],
        domain: str,
        recommendation_reasoning: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Evaluate Algorithm Complexity based on algorithm metadata and model types.
        Uses metadata 'complexity' when available, falling back to algorithmic family heuristics.
        """
        if not algorithms:
            return {
                "factor": "Algorithm Complexity",
                "score": 45.0,
                "weight": self.WEIGHT_ALGORITHM,
                "reason": "No explicit algorithms retrieved; baseline heuristic for general machine learning applied."
            }

        scores: List[float] = []
        reasons: List[str] = []

        for algo in algorithms:
            metadata = algo.get("metadata", {}) if isinstance(algo, dict) else {}
            name = str(metadata.get("name") or algo.get("name") or "").lower()
            category = str(metadata.get("category") or algo.get("category") or "").lower()
            raw_complexity = str(metadata.get("complexity") or "").strip().lower()

            # 1. Use explicit metadata complexity if available
            algo_score: Optional[float] = None
            if "high" in raw_complexity:
                algo_score = 80.0
                reasons.append(f"{name.title() or 'Algorithm'} has documented High complexity in knowledge base.")
            elif "medium" in raw_complexity or "moderate" in raw_complexity:
                algo_score = 55.0
                reasons.append(f"{name.title() or 'Algorithm'} has documented Medium complexity in knowledge base.")
            elif "low" in raw_complexity:
                algo_score = 30.0
                reasons.append(f"{name.title() or 'Algorithm'} has documented Low complexity in knowledge base.")

            # 2. Algorithmic family heuristics if no explicit metadata complexity
            if algo_score is None:
                if any(k in name or k in category for k in [
                    "transformer", "bert", "gpt", "roberta", "diffusion", "gan", "llm", "rag", "gnn"
                ]):
                    algo_score = 80.0
                    reasons.append(f"{name.title() or 'Algorithm'} involves deep transformer/generative architecture.")
                elif any(k in name or k in category for k in [
                    "cnn", "resnet", "vgg", "yolo", "mobilenet", "lstm", "gru", "deep learning", "neural"
                ]):
                    algo_score = 68.0
                    reasons.append(f"{name.title() or 'Algorithm'} involves deep neural network training.")
                elif any(k in name or k in category for k in [
                    "xgboost", "lightgbm", "catboost", "random forest", "gradient boost", "ensemble"
                ]):
                    algo_score = 50.0
                    reasons.append(f"{name.title() or 'Algorithm'} uses tree-based ensemble methods.")
                elif any(k in name or k in category for k in [
                    "logistic regression", "linear regression", "naive bayes", "svm", "knn", "k-means"
                ]):
                    algo_score = 32.0
                    reasons.append(f"{name.title() or 'Algorithm'} uses classical statistical/ML modeling.")
                else:
                    algo_score = 50.0
                    reasons.append(f"{name.title() or 'Algorithm'} standard machine learning model.")

            scores.append(algo_score)

        # Combined complexity: primary algorithm sets baseline; additional components add modest pipeline overhead
        scores.sort(reverse=True)
        primary_score = scores[0]
        overhead = min(15.0, 4.0 * (len(scores) - 1))
        final_algo_score = min(95.0, primary_score + overhead)

        summary_reason = "; ".join(reasons[:2])
        if len(scores) > 1:
            summary_reason += f" Multi-algorithm pipeline adds +{overhead:.0f} integration overhead."

        return {
            "factor": "Algorithm Complexity",
            "score": round(final_algo_score, 1),
            "weight": self.WEIGHT_ALGORITHM,
            "reason": summary_reason
        }

    def _evaluate_data_factor(
        self,
        datasets: List[Dict[str, Any]],
        domain: str,
        description: str
    ) -> Dict[str, Any]:
        """
        Evaluate Data Complexity based on dataset availability, modality, and preprocessing requirements.
        """
        desc_lower = description.lower()
        domain_lower = domain.lower()

        # If zero datasets available from retrieval, data acquisition/curation is high risk
        if not datasets:
            return {
                "factor": "Data Complexity",
                "score": 75.0,
                "weight": self.WEIGHT_DATA,
                "reason": "No pre-matched datasets retrieved from knowledge base; project will require custom data collection, cleaning, and preparation."
            }

        # Check modalities based on domain, description, and dataset metadata
        is_vision = "vision" in domain_lower or any(k in desc_lower for k in ["image", "leaf", "plant", "camera", "photo", "video", "visual"])
        is_medical_imaging = ("health" in domain_lower or "medical" in domain_lower) and any(k in desc_lower for k in ["mri", "ct", "x-ray", "dicom", "scan", "ultrasound"])
        is_audio = "audio" in domain_lower or "speech" in domain_lower or any(k in desc_lower for k in ["voice", "audio", "sound"])
        is_nlp = "nlp" in domain_lower or "language" in domain_lower or any(k in desc_lower for k in ["text", "document", "chat", "sentiment"])
        is_tabular = any(k in desc_lower for k in ["tabular", "csv", "clinical record", "patient records", "database", "transactions"])

        data_score = 50.0
        reason_parts: List[str] = [f"{len(datasets)} verified dataset(s) retrieved"]

        if is_medical_imaging:
            data_score = 85.0
            reason_parts.append("clinical imaging data requires strict validation, normalization, and regulatory considerations")
        elif is_vision:
            data_score = 65.0
            reason_parts.append("image data requires spatial resizing, augmentation, and color normalization")
        elif is_audio:
            data_score = 70.0
            reason_parts.append("audio data requires spectrogram conversion, noise filtering, and temporal segmentation")
        elif is_nlp:
            data_score = 55.0
            reason_parts.append("unstructured text requires tokenization, vocabulary mapping, and sequence padding")
        elif is_tabular:
            data_score = 40.0
            reason_parts.append("structured tabular data requires standard scaling, missing value imputation, and encoding")
        else:
            data_score = 50.0
            reason_parts.append("standard preprocessing and feature extraction required")

        # Adjust for multiple datasets
        if len(datasets) > 3:
            data_score = min(90.0, data_score + 5.0)
            reason_parts.append("multi-dataset fusion required")

        return {
            "factor": "Data Complexity",
            "score": round(data_score, 1),
            "weight": self.WEIGHT_DATA,
            "reason": "; ".join(reason_parts) + "."
        }

    def _evaluate_technology_factor(
        self,
        technologies: List[Dict[str, Any]],
        domain: str
    ) -> Dict[str, Any]:
        """
        Evaluate Technology / Integration Complexity based on number of distinct technologies and system layers.
        """
        if not technologies:
            return {
                "factor": "Technology / Integration Complexity",
                "score": 45.0,
                "weight": self.WEIGHT_TECHNOLOGY,
                "reason": "Minimal baseline technology stack assumed (Python + core scientific packages)."
            }

        tech_count = len(technologies)
        categories = {
            t.get("category", "")
            for t in technologies
            if isinstance(t, dict) and t.get("category")
        }

        # Base scoring on stack depth and breadth
        # Simple stack (1-2 tools): 30-40
        # Medium stack (3-5 tools, 2-3 layers): 45-60
        # Full stack / Multi-tier (6+ tools, deep learning + API + DB + frontend): 65-80
        base_score = 35.0 + min(35.0, tech_count * 5.0)
        layer_overhead = min(15.0, len(categories) * 3.0)
        total_tech_score = min(95.0, base_score + layer_overhead)

        tech_names = [t.get("name", "") for t in technologies if isinstance(t, dict) and t.get("name")]
        sample_names = ", ".join(tech_names[:3])

        return {
            "factor": "Technology / Integration Complexity",
            "score": round(total_tech_score, 1),
            "weight": self.WEIGHT_TECHNOLOGY,
            "reason": (
                f"Multi-component architecture with {tech_count} technologies across {len(categories)} functional layers "
                f"({sample_names}, etc.), requiring robust interface contracts and dependency management."
            )
        }

    def _evaluate_scope_factor(
        self,
        title: str,
        description: str,
        domain: str
    ) -> Dict[str, Any]:
        """
        Evaluate Scope & Architecture Complexity based on project domain baseline and description breadth.
        """
        base_scope = self.DOMAIN_BASELINES.get(domain, 50.0)
        desc_words = len(description.split())

        # Longer, multi-objective descriptions indicate broader project scope
        if desc_words > 60:
            scope_score = min(90.0, base_scope + 10.0)
            reason = f"Comprehensive project scope in {domain} with multiple operational objectives and sub-tasks."
        elif desc_words < 20:
            scope_score = max(25.0, base_scope - 10.0)
            reason = f"Focused, single-objective project scope in {domain}."
        else:
            scope_score = base_scope
            reason = f"Standard domain scope for {domain} projects."

        return {
            "factor": "Scope & Architecture Complexity",
            "score": round(scope_score, 1),
            "weight": self.WEIGHT_SCOPE,
            "reason": reason
        }

    def _evaluate_research_factor(
        self,
        papers: List[Dict[str, Any]],
        similar_projects: List[Dict[str, Any]],
        domain: str
    ) -> Dict[str, Any]:
        """
        Evaluate Research & Experimentation Complexity.
        Considers similar project difficulty signals and research guidance requirements.
        """
        research_score = 50.0
        reasons: List[str] = []

        # Check similar project empirical difficulty signals
        advanced_count = 0
        intermediate_count = 0
        beginner_count = 0

        for p in similar_projects:
            meta = p.get("metadata", {}) if isinstance(p, dict) else {}
            diff = str(meta.get("difficulty") or "").lower()
            if "advanced" in diff:
                advanced_count += 1
            elif "intermediate" in diff:
                intermediate_count += 1
            elif "beginner" in diff:
                beginner_count += 1

        if advanced_count > 0:
            research_score += 15.0
            reasons.append("Similar benchmark projects in knowledge base are categorized as Advanced difficulty")
        elif beginner_count > 0 and advanced_count == 0:
            research_score -= 15.0
            reasons.append("Similar benchmark projects are categorized as Beginner/Introductory")

        # Papers guidance availability: having papers provides references, but novel domain may require research comparison
        if len(papers) >= 3:
            reasons.append(f"{len(papers)} research papers provide verified academic baselines for comparative evaluation")
        elif len(papers) == 0:
            research_score += 10.0
            reasons.append("Sparse academic literature retrieved; requires independent experimental validation")
        else:
            reasons.append("Moderate academic reference material available for algorithm benchmarking")

        research_score = max(20.0, min(90.0, research_score))

        return {
            "factor": "Research & Experimentation Complexity",
            "score": round(research_score, 1),
            "weight": self.WEIGHT_RESEARCH,
            "reason": "; ".join(reasons) + "."
        }

    def _evaluate_deployment_factor(
        self,
        description: str,
        technologies: List[Dict[str, Any]],
        domain: str
    ) -> Dict[str, Any]:
        """
        Evaluate Deployment Complexity based on latency, model size, and deployment requirements.
        """
        desc_lower = description.lower()
        tech_names = [str(t.get("name", "")).lower() for t in technologies if isinstance(t, dict)]

        # Check for real-time / low-latency / mobile / edge requirements
        is_edge = any(k in desc_lower for k in ["mobile", "edge", "raspberry", "embedded", "iot", "android", "ios"])
        is_realtime = any(k in desc_lower for k in ["real-time", "realtime", "low latency", "stream", "live"])
        is_web_api = any(k in tech_names for k in ["fastapi", "flask", "django", "docker", "react"])

        if is_edge:
            dep_score = 80.0
            reason = "Edge/mobile deployment requires model quantization, memory pruning, and hardware acceleration."
        elif is_realtime:
            dep_score = 70.0
            reason = "Real-time inference demands strict latency optimization and concurrent request handling."
        elif is_web_api:
            dep_score = 55.0
            reason = "Standard REST API and client integration with model containerization."
        else:
            dep_score = 40.0
            reason = "Offline batch processing or local standalone execution environment."

        return {
            "factor": "Deployment Complexity",
            "score": round(dep_score, 1),
            "weight": self.WEIGHT_DEPLOYMENT,
            "reason": reason
        }

    # ============================================================
    # 3. SCORE CALCULATION & CLASSIFICATION
    # ============================================================

    def calculate_score(self, factors: List[Dict[str, Any]]) -> float:
        """
        Calculate total weighted complexity score clamped to [0.0, 100.0].
        Deterministic Python calculation.
        """
        total = 0.0
        for f in factors:
            score = float(f.get("score", 0.0))
            weight = float(f.get("weight", 0.0))
            total += score * weight

        clamped = max(0.0, min(100.0, total))
        return round(clamped, 1)

    def classify_complexity(self, score: float) -> str:
        """
        Map numerical score to documented categorical level using half-open intervals:
        - [0.0, 30.0]  (0-30):   Low
        - (30.0, 60.0] (31-60):  Moderate
        - (60.0, 80.0] (61-80):  High  (e.g., 60.1, 60.2 -> High)
        - (80.0, 100.0] (81-100): Very High
        """
        if score <= self.THRESHOLD_LOW_MAX:
            return "Low"
        elif score <= self.THRESHOLD_MODERATE_MAX:
            return "Moderate"
        elif score <= self.THRESHOLD_HIGH_MAX:
            return "High"
        else:
            return "Very High"

    # ============================================================
    # 4. PRACTICAL EFFORT ESTIMATION
    # ============================================================

    def estimate_effort(self, score: float, factors: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Derive realistic, practical implementation effort range from complexity score.
        Ranges provide honest uncertainty rather than fabricated exactness.
        """
        if score <= 30.0:
            min_hours = 30
            max_hours = 60
            estimated_weeks = "2-3 weeks (part-time, ~15-20 hrs/week)"
        elif score <= 60.0:
            min_hours = 60
            max_hours = 120
            estimated_weeks = "4-6 weeks (part-time, ~15-20 hrs/week)"
        elif score <= 80.0:
            min_hours = 120
            max_hours = 220
            estimated_weeks = "7-11 weeks (part-time, ~15-20 hrs/week)"
        else:
            min_hours = 220
            max_hours = 360
            estimated_weeks = "12-18 weeks (part-time, ~15-20 hrs/week)"

        return {
            "min_hours": min_hours,
            "max_hours": max_hours,
            "unit": "hours",
            "estimated_weeks": estimated_weeks,
            "basis": f"Derived from normalized multi-factor complexity score of {score}/100."
        }

    # ============================================================
    # 5. KEY CHALLENGES GENERATOR
    # ============================================================

    def identify_challenges(
        self,
        domain: str,
        description: str,
        algorithms: List[Dict[str, Any]],
        factors: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Identify specific technical hurdles based on project domain, algorithms, and factors.
        """
        challenges: List[str] = []
        domain_lower = domain.lower()
        desc_lower = description.lower()

        # Domain and task-specific challenges
        if "vision" in domain_lower or ("agri" in domain_lower and any(k in desc_lower for k in ["image", "leaf", "plant", "photo"])):
            challenges.append("Addressing visual variability (lighting conditions, background clutter, and camera angles).")
            challenges.append("Dataset augmentation and class balance to prevent deep model overfitting.")
        elif "health" in domain_lower or "medical" in domain_lower:
            challenges.append("High stakes of clinical false negatives and regulatory compliance for patient safety.")
            challenges.append("Managing class imbalance in diagnostic anomaly detection.")
        elif any(k in domain_lower for k in ["nlp", "language", "llm", "rag", "generative"]):
            challenges.append("Mitigating factual hallucinations and maintaining prompt context coherence.")
            challenges.append("Balancing LLM inference latency with token retrieval precision.")
        elif "time series" in domain_lower:
            challenges.append("Handling non-stationary trends, seasonality, and missing observation intervals.")

        # Algorithm-specific challenges
        algo_names = [str(a.get("name", "")).lower() for a in algorithms if isinstance(a, dict)]
        if any("cnn" in a or "resnet" in a or "yolo" in a for a in algo_names):
            challenges.append("Tuning convolutional hyperparameters, transfer learning backbones, and GPU memory usage.")
        if any("xgboost" in a or "random forest" in a for a in algo_names):
            challenges.append("Rigorous feature engineering and hyperparameter optimization to prevent tabular overfitting.")

        # Technology/Deployment challenge
        challenges.append("Integrating asynchronous API endpoints with intensive machine learning inference pipelines.")

        return challenges[:4]

    # ============================================================
    # 6. ASSUMPTIONS & LIMITATIONS (KNOWN, ESTIMATED, UNKNOWN)
    # ============================================================

    def identify_assumptions_and_limitations(
        self,
        domain: str,
        datasets: List[Dict[str, Any]],
        algorithms: List[Dict[str, Any]],
        technologies: List[Dict[str, Any]]
    ) -> Dict[str, List[str]]:
        """
        Explicitly distinguish verified facts, inferred parameters, and unverified assumptions.
        """
        known: List[str] = [
            f"Target domain resolved as '{domain}'.",
            f"{len(algorithms)} algorithm(s) identified from retrieval and reasoning.",
            f"{len(datasets)} candidate dataset(s) matched in knowledge base."
        ]

        estimated: List[str] = [
            "Data preprocessing and normalization workload estimated based on domain standards.",
            "Development effort range estimated based on standard student/engineer part-time velocity (~15-20 hrs/week).",
            "Integration complexity estimated from the multi-tier component dependencies."
        ]

        unknown: List[str] = [
            "Exact compute infrastructure (GPU vs. CPU runtime availability) is unspecified.",
            "Production concurrency, throughput requirements, and SLA thresholds are unspecified.",
            "Availability of pre-labeled custom domain datasets vs. raw unlabeled data is unverified."
        ]

        return {
            "known": known,
            "estimated": estimated,
            "unknown": unknown
        }

    # ============================================================
    # 7. TRACEABILITY / EVIDENCE COMPILATION
    # ============================================================

    def compile_evidence(
        self,
        domain: str,
        algorithms: List[Dict[str, Any]],
        datasets: List[Dict[str, Any]],
        papers: List[Dict[str, Any]],
        similar_projects: List[Dict[str, Any]],
        technologies: List[Dict[str, Any]],
        algorithm_retrieval_mode: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Extract genuine IDs and sources that grounded the complexity estimate.
        Never fabricates IDs.
        """
        algo_ids = [
            str(a.get("id") or a.get("metadata", {}).get("id") or a.get("name"))
            for a in algorithms
            if isinstance(a, dict) and (a.get("id") or a.get("metadata", {}).get("id") or a.get("name"))
        ]

        dataset_ids = [
            str(d.get("id") or d.get("metadata", {}).get("id") or d.get("name"))
            for d in datasets
            if isinstance(d, dict) and (d.get("id") or d.get("metadata", {}).get("id") or d.get("name"))
        ]

        paper_ids = [
            str(p.get("id") or p.get("metadata", {}).get("id") or p.get("title"))
            for p in papers
            if isinstance(p, dict) and (p.get("id") or p.get("metadata", {}).get("id") or p.get("title"))
        ]

        project_ids = [
            str(sp.get("id") or sp.get("metadata", {}).get("id") or sp.get("title"))
            for sp in similar_projects
            if isinstance(sp, dict) and (sp.get("id") or sp.get("metadata", {}).get("id") or sp.get("title"))
        ]

        tech_sources = list({
            str(t.get("source", "implementation_reasoning"))
            for t in technologies
            if isinstance(t, dict) and t.get("source")
        })

        return {
            "domain": domain,
            "algorithms": algo_ids,
            "datasets": dataset_ids,
            "papers": paper_ids,
            "similar_projects": project_ids,
            "technology_sources": tech_sources or ["implementation_reasoning"],
            "algorithm_retrieval_mode": algorithm_retrieval_mode or "domain_filtered"
        }

    # ============================================================
    # 8. MAIN ENTRY POINT
    # ============================================================

    def estimate_complexity(
        self,
        title: str,
        description: str,
        domain: str,
        algorithms: Optional[List[Dict[str, Any]]] = None,
        datasets: Optional[List[Dict[str, Any]]] = None,
        papers: Optional[List[Dict[str, Any]]] = None,
        similar_projects: Optional[List[Dict[str, Any]]] = None,
        technologies: Optional[List[Dict[str, Any]]] = None,
        recommendation_reasoning: Optional[Dict[str, Any]] = None,
        algorithm_retrieval_mode: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate complete, explainable project complexity estimation.
        Entirely deterministic and reproducible.
        """
        algorithms = algorithms or []
        datasets = datasets or []
        papers = papers or []
        similar_projects = similar_projects or []
        technologies = technologies or []

        # 1. Evaluate individual factors
        factor_algo = self._evaluate_algorithm_factor(algorithms, domain, recommendation_reasoning)
        factor_data = self._evaluate_data_factor(datasets, domain, description)
        factor_tech = self._evaluate_technology_factor(technologies, domain)
        factor_scope = self._evaluate_scope_factor(title, description, domain)
        factor_research = self._evaluate_research_factor(papers, similar_projects, domain)
        factor_deploy = self._evaluate_deployment_factor(description, technologies, domain)

        factors = [
            factor_algo,
            factor_data,
            factor_tech,
            factor_scope,
            factor_research,
            factor_deploy
        ]

        # 2. Compute final deterministic score and category
        score = self.calculate_score(factors)
        level = self.classify_complexity(score)

        # 3. Derive effort and challenges
        effort = self.estimate_effort(score, factors)
        challenges = self.identify_challenges(domain, description, algorithms, factors)
        assumptions = self.identify_assumptions_and_limitations(domain, datasets, algorithms, technologies)
        evidence = self.compile_evidence(
            domain=domain,
            algorithms=algorithms,
            datasets=datasets,
            papers=papers,
            similar_projects=similar_projects,
            technologies=technologies,
            algorithm_retrieval_mode=algorithm_retrieval_mode
        )

        # 4. Construct explainable reasoning summary
        reasoning = (
            f"Project '{title}' in domain '{domain}' is evaluated as {level} complexity "
            f"with an overall score of {score}/100. "
            f"The primary cost drivers are {factor_algo['factor']} ({factor_algo['score']}/100), "
            f"{factor_data['factor']} ({factor_data['score']}/100), and "
            f"{factor_tech['factor']} ({factor_tech['score']}/100). "
            f"Estimated implementation effort is {effort['min_hours']}-{effort['max_hours']} {effort['unit']}."
        )

        return {
            "score": score,
            "level": level,
            "factors": factors,
            "estimated_effort": effort,
            "key_challenges": challenges,
            "assumptions": assumptions["known"] + assumptions["estimated"],
            "limitations": assumptions["unknown"],
            "assumptions_and_limitations": assumptions,
            "reasoning": reasoning,
            "evidence": evidence
        }


# Global singleton instance
complexity_service = ComplexityService()
