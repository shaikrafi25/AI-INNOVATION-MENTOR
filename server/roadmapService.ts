import type { ComplexityResult } from './complexityService.ts'

export function generateDynamicRoadmap(params: {
  projectTitle: string
  domain: string
  description: string
  algorithms: any[]
  technologies: any[]
  datasets: any[]
  papers: any[]
  similarProjects: any[]
  complexity: ComplexityResult
}) {
  const {
    projectTitle,
    domain,
    description,
    algorithms,
    technologies,
    datasets,
    papers,
    similarProjects,
    complexity,
  } = params

  const effort = complexity.estimated_effort
  const minTotalHours = effort.min_hours ?? 60
  const maxTotalHours = effort.max_hours ?? 120
  const estimatedWeeks = effort.estimated_weeks ?? '4-6 weeks (part-time, ~15-20 hrs/week)'

  const normDomain = domain.toLowerCase()
  const descLower = description.toLowerCase()

  const isCv =
    normDomain.includes('vision') ||
    ['image', 'leaf', 'plant', 'camera', 'photo', 'visual'].some((k) => descLower.includes(k))
  const isNlp =
    normDomain.includes('nlp') ||
    normDomain.includes('language') ||
    normDomain.includes('rag') ||
    normDomain.includes('generative')
  const isHealth = normDomain.includes('health') || normDomain.includes('medical')
  const isTimeseries = normDomain.includes('time series') || normDomain.includes('forecast')

  const algoNames = algorithms
    .map((a) => a?.name || a?.metadata?.name)
    .filter(Boolean)
  const algoStr = algoNames.length ? algoNames.slice(0, 3).join(', ') : 'recommended machine learning models'

  const techNames = technologies.map((t) => String(t?.name || '').toLowerCase())
  const hasFrontend = techNames.some((t) => t.includes('react') || t.includes('web') || t.includes('frontend'))
  const hasApi = techNames.some((t) => t.includes('fastapi') || t.includes('flask') || t.includes('api')) || techNames.length >= 4
  const hasVectorDb = techNames.some((t) => t.includes('chroma') || t.includes('vector') || t.includes('pinecone'))

  const datasetNames = datasets
    .map((d) => d?.name || d?.title || d?.metadata?.title || d?.id)
    .filter(Boolean)
  const datasetStr = datasetNames.slice(0, 2).join(', ')

  const paperTitles = papers
    .map((p) => p?.title || p?.metadata?.title || p?.id)
    .filter(Boolean)
  const paperStr = paperTitles.length
    ? `literature baselines (${String(paperTitles[0]).slice(0, 40)}...)`
    : 'academic benchmarks'

  interface RawPhase {
    phase_id: string
    name: string
    objective: string
    weight: number
    tasks: string[]
    goals: string[]
    deliverables: string[]
    dependencies: string[]
    validation: string[]
    milestone: string
  }

  const rawPhases: RawPhase[] = [
    {
      phase_id: 'phase_1',
      name: 'Problem Formulation & Literature Review',
      objective: `Establish grounded research foundations and metric targets for ${projectTitle}.`,
      weight: 0.15,
      tasks: [
        `Analyze operational requirements for ${projectTitle} in ${domain}.`,
        `Review benchmark methodologies from retrieved ${paperStr} to establish baseline metrics.`,
        'Define quantitative evaluation criteria (accuracy, latency, convergence goals).',
        'Initialize repository, version control, and environment dependencies.',
      ],
      goals: [
        `Formulate unambiguous problem scope for ${domain}`,
        'Synthesize state-of-the-art baselines from literature',
      ],
      deliverables: [
        'Formal project requirements and scope specification',
        'Literature benchmark summary matrix',
      ],
      dependencies: [],
      validation: [
        'Verification of problem constraints against stakeholders',
        'Confirmation of measurable baseline target metrics',
      ],
      milestone: 'M1: Project Charter & Research Baselines Established',
    },
  ]

  let p2Name = 'Data Collection, Feature Engineering & Preprocessing'
  let p2Obj = 'Curate and prepare structured dataset features for baseline model development.'
  let p2Tasks = [
    'Ingest raw data sources and inspect tabular feature distributions.',
    'Perform outlier detection, missing value imputation, and categorical encoding.',
    'Engineer domain-specific interaction features and normalize numeric ranges.',
    'Construct reproducible data ingestion scripts.',
  ]
  let p2Deliverables = ['Cleaned dataset feature repository', 'Feature transformation and serialization pipeline']
  let p2Validation = [
    'Data schema validation via strict typed schemas',
    'Train/validation distribution similarity validation',
  ]

  if (isCv) {
    p2Name = 'Image Data Ingestion, Cleaning & Augmentation'
    p2Obj = 'Curate and augment image samples to build a robust vision training corpus.'
    p2Tasks = datasets.length
      ? [
          `Acquire candidate datasets (${datasetStr}) from verified knowledge base.`,
          'Inspect image distributions, aspect ratios, and color channel consistency.',
          'Implement spatial preprocessing: resolution normalization, center cropping, and tensor scaling.',
          'Apply geometric and photometric augmentations (rotation, flips, color jitter via Albumentations).',
          'Partition into strictly stratified train, validation, and test splits.',
        ]
      : [
          'Define camera capture and field data collection protocol for target visual samples.',
          'Clean raw images to remove corrupted, out-of-focus, or uninformative frames.',
          'Establish standardized bounding box / category annotation rubric.',
          'Implement spatial normalization and Albumentations augmentation pipeline.',
          'Partition stratified subsets ensuring zero environmental leakage across splits.',
        ]
    p2Deliverables = ['Preprocessed and normalized image dataset repository', 'Automated data loader pipeline with augmentation hooks']
    p2Validation = [
      'Class balance inspection across all categories',
      'Visual verification of augmentation fidelity (no artifact introduction)',
    ]
  } else if (isNlp || hasVectorDb) {
    p2Name = 'Corpus Ingestion, Chunking & Vector Indexing'
    p2Obj = 'Build an embedding-based semantic retrieval and text preprocessing pipeline.'
    p2Tasks = [
      'Collect and extract textual content from domain knowledge sources.',
      'Implement semantic chunking with sliding token windows and overlap.',
      'Generate dense vector embeddings using domain-appropriate embedding models.',
      'Construct and persist vector collections for low-latency similarity retrieval.',
      'Validate retrieval accuracy on representative domain queries.',
    ]
    p2Deliverables = ['Cleaned text corpus and chunk metadata repository', 'Persisted vector collection index']
    p2Validation = [
      'Retrieval recall@k evaluation on synthetic query suite',
      'Chunk coherence and boundary integrity verification',
    ]
  } else if (isHealth) {
    p2Name = 'Clinical Data Verification, Imbalance Handling & Preprocessing'
    p2Obj = 'Prepare high-stakes clinical features with strict data hygiene and privacy preservation.'
    p2Tasks = [
      'Audit dataset features for missing clinical observations and recording anomalies.',
      'Apply anonymization protocols to ensure patient confidentiality.',
      'Implement imputation and robust scaling for physiological indicators.',
      'Apply SMOTE or cost-sensitive class balancing to mitigate diagnostic false negatives.',
      'Partition patient-level cross-validation folds ensuring zero patient overlap.',
    ]
    p2Deliverables = ['Audited clinical feature matrix with privacy compliance checks', 'Patient-isolated cross-validation fold splits']
    p2Validation = [
      'Statistical distribution checks pre- and post-imputation',
      'Verification that no patient data spans train and test folds',
    ]
  } else if (isTimeseries) {
    p2Name = 'Time Series Alignment, Lag Engineering & Temporal Splitting'
    p2Obj = 'Construct stationary sequence features avoiding temporal forward look-ahead leakage.'
    p2Tasks = [
      'Resample observation timestamps to uniform intervals and interpolate missing values.',
      'Decompose seasonal trends, cycle components, and perform stationarity transformations.',
      'Generate autoregressive lag features, rolling statistics, and calendar indicators.',
      'Enforce chronological train/validation/test cutoff splits without shuffling.',
    ]
    p2Deliverables = ['Chronologically indexed feature dataset', 'Temporal cross-validation split configuration']
    p2Validation = [
      'Verification that future observation timestamps never leak into past features',
      'Augmented Dickey-Fuller stationarity tests on transformed series',
    ]
  }

  rawPhases.push({
    phase_id: 'phase_2',
    name: p2Name,
    objective: p2Obj,
    weight: 0.25,
    tasks: p2Tasks,
    goals: [`Complete data curation matching ${domain} best practices`, 'Prevent data leakage across evaluation partitions'],
    deliverables: p2Deliverables,
    dependencies: ['phase_1'],
    validation: p2Validation,
    milestone: 'M2: Data Curation & Preprocessing Pipeline Validated',
  })

  rawPhases.push({
    phase_id: 'phase_3',
    name: 'Model Architecture & Algorithm Training',
    objective: `Train, optimize, and fine-tune ${algoStr} on prepared training representations.`,
    weight: 0.25,
    tasks: [
      `Implement baseline modeling pipeline utilizing ${algoStr}.`,
      'Configure loss functions, regularization, and gradient descent optimizers.',
      'Execute iterative training runs across validation splits with early stopping.',
      'Tune critical hyperparameters (learning rates, batch sizes, tree depth/regularization).',
      'Log training metrics, loss convergence curves, and hardware resource consumption.',
    ],
    goals: [`Achieve stable model convergence for ${algoStr}`, 'Maximize validation performance while minimizing overfitting'],
    deliverables: [
      'Serialized model checkpoint files and architecture definitions',
      'Comprehensive hyperparameter configuration and training experiment logs',
    ],
    dependencies: ['phase_2'],
    validation: [
      'Validation loss plateau monitoring to avoid catastrophic overfitting',
      'Comparative training performance logging against baseline models',
    ],
    milestone: 'M3: Core Model Trained & Checkpoint Validated',
  })

  const evalMetrics = isCv
    ? 'top-1 classification accuracy, macro F1-score, confusion matrix, and Grad-CAM visual interpretability'
    : isHealth
      ? 'sensitivity (recall), specificity, ROC-AUC, and clinical false-negative threshold analysis'
      : isNlp
        ? 'retrieval recall@k, BLEU/ROUGE overlap, answer relevancy, and hallucination reduction rates'
        : isTimeseries
          ? 'Mean Absolute Error (MAE), RMSE, and directional symmetry'
          : 'precision, recall, F1-score, and ROC-AUC curves'

  rawPhases.push({
    phase_id: 'phase_4',
    name: 'Model Evaluation, Error Analysis & Benchmarking',
    objective: 'Thoroughly benchmark model performance, robustness, and error profiles.',
    weight: 0.15,
    tasks: [
      `Evaluate final model checkpoint on isolated test split using ${evalMetrics}.`,
      'Conduct structured error analysis to isolate systematic failure modes and difficult classes.',
      `Perform ablation studies comparing ${algoStr} against literature benchmarks from retrieved papers.`,
      'Measure single-sample and batch inference latency under simulated production loads.',
    ],
    goals: [`Establish statistically rigorous evaluation across ${evalMetrics}`, 'Verify performance superiority over baseline benchmarks'],
    deliverables: ['Formal model evaluation report with ablation study charts', 'Confusion matrix and failure analysis documentation'],
    dependencies: ['phase_3'],
    validation: [
      'Statistical significance testing of performance gains',
      'Independent test split holdout integrity verification',
    ],
    milestone: 'M4: Comprehensive Model Evaluation & Ablations Verified',
  })

  if (hasApi || technologies.length >= 3) {
    rawPhases.push({
      phase_id: 'phase_5',
      name: 'Backend API & Inference Integration',
      objective: 'Expose the validated machine learning pipeline as an asynchronous REST service.',
      weight: 0.10,
      tasks: [
        'Design RESTful API schemas for inference requests and structured responses.',
        'Integrate trained model pipeline with asynchronous endpoint handler.',
        'Implement input validation, parsing, and structured error response handling.',
        'Develop unit and integration tests covering API edge cases and malformed payloads.',
      ],
      goals: ['Build robust, production-ready inference API', 'Ensure sub-second endpoint response times'],
      deliverables: ['Inference service code with OpenAPI documentation', 'Integration test suite with automated test coverage'],
      dependencies: ['phase_4'],
      validation: ['Automated API contract testing', 'End-to-end payload validation tests'],
      milestone: 'M5: Backend Inference Service Functional & Tested',
    })
  }

  const prevPhase = hasApi || technologies.length >= 3 ? 'phase_5' : 'phase_4'
  rawPhases.push({
    phase_id: `phase_${rawPhases.length + 1}`,
    name: hasFrontend
      ? 'Client UI Integration & End-to-End Validation'
      : 'System Packaging, Deployment Preparation & Final Verification',
    objective: hasFrontend
      ? 'Build interactive web interface and conduct end-to-end user acceptance testing.'
      : 'Containerize application services, benchmark throughput, and finalize technical documentation.',
    weight: 0.10,
    tasks: hasFrontend
      ? [
          'Implement React interface components for query/file submission and result presentation.',
          'Connect client components to the backend API endpoints.',
          'Render prediction confidence metrics, visual highlights, and diagnostic summaries.',
          'Conduct end-to-end user acceptance tests across typical interaction scenarios.',
        ]
      : [
          'Write container configuration for reproducible deployment.',
          'Benchmark concurrent request latency and GPU/CPU memory consumption.',
          'Compile comprehensive deployment guide, API documentation, and architecture diagrams.',
          'Execute final end-to-end verification smoke tests on packaged service.',
        ],
    goals: ['Package complete solution for reproducible deployment', 'Verify end-to-end system reliability and documentation'],
    deliverables: hasFrontend
      ? ['Functional React frontend application', 'End-to-end test validation report']
      : ['Production container configuration', 'Technical architecture documentation and deployment runbook'],
    dependencies: [prevPhase],
    validation: [
      'End-to-end smoke test execution from client request to model output',
      'Build and startup verification',
    ],
    milestone: hasFrontend
      ? 'M6: Frontend Client Integrated & End-to-End Validated'
      : 'M6: Packaged System Verified & Documented',
  })

  const totalWeight = rawPhases.reduce((s, p) => s + p.weight, 0)
  let minWeeks = 4
  let maxWeeks = 8
  const weeksMatch = estimatedWeeks.match(/(\d+)\s*-\s*(\d+)\s*weeks/i)
  if (weeksMatch) {
    minWeeks = Math.max(2, Number(weeksMatch[1]))
    maxWeeks = Math.max(minWeeks, Number(weeksMatch[2]))
  }

  let runningMinHours = 0
  let runningMaxHours = 0
  let startWeek = 1

  const phases = rawPhases.map((rp, idx) => {
    const phaseIdx = idx + 1
    const normW = rp.weight / totalWeight
    const pMinH = Math.max(8, Math.round(minTotalHours * normW))
    const pMaxH = Math.max(pMinH + 4, Math.round(maxTotalHours * normW))
    runningMinHours += pMinH
    runningMaxHours += pMaxH

    const span = Math.max(1, Math.ceil((maxWeeks - minWeeks + 1) * normW * 1.5))
    let endWeek = startWeek + span - 1
    if (phaseIdx === rawPhases.length) endWeek = Math.max(endWeek, maxWeeks)
    const weekLabel = startWeek === endWeek ? `Week ${startWeek}` : `Weeks ${startWeek}-${endWeek}`
    startWeek = endWeek + 1

    return {
      phase_id: rp.phase_id,
      phase: phaseIdx,
      name: rp.name,
      title: rp.name,
      objective: rp.objective,
      duration: `${weekLabel} (${pMinH}-${pMaxH} hours)`,
      duration_hours: { min: pMinH, max: pMaxH },
      tasks: rp.tasks,
      goals: rp.goals,
      deliverables: rp.deliverables,
      dependencies: rp.dependencies,
      validation: rp.validation,
      milestone: rp.milestone,
    }
  })

  const milestones = phases.map((p, idx) => ({
    milestone_id: `m${idx + 1}`,
    name: p.milestone,
    target_phase: p.phase_id,
    criteria: p.validation[0] || 'Phase deliverables completed.',
  }))

  const deliverables = phases.flatMap((p) => p.deliverables)
  const dependencies = phases.flatMap((p) =>
    p.dependencies.map((dep) => ({
      from_phase: dep,
      to_phase: p.phase_id,
      reason: `${p.name} requires verified outputs and datasets from prerequisite ${dep}.`,
    }))
  )

  const validationStrategy = [
    'Data hygiene & leakage prevention: independent holdout test partitions strictly isolated.',
    'Quantitative model benchmarking: cross-validated evaluation against published literature metrics.',
    'API and system contract testing: automated integration assertions covering boundary payloads.',
    'End-to-end verification: end-to-end user scenario validation from raw input to prediction output.',
  ]

  const risks = complexity.key_challenges.length
    ? complexity.key_challenges.slice(0, 3).map((ch) => {
        const lower = ch.toLowerCase()
        const phase =
          lower.includes('data') || lower.includes('visual')
            ? 'phase_2'
            : lower.includes('model') || lower.includes('overfitting')
              ? 'phase_3'
              : 'phase_5'
        return {
          risk: ch,
          phase,
          mitigation: `Implement rigorous validation criteria and automated assertions during ${phase}.`,
        }
      })
    : [
        {
          risk: 'Data distribution shift or limited sample volume',
          phase: 'phase_2',
          mitigation: 'Apply synthetic augmentation and regularized cross-validation splits.',
        },
        {
          risk: 'Model overfitting on initial training iterations',
          phase: 'phase_3',
          mitigation: 'Employ dropout, weight decay, early stopping, and hyperparameter pruning.',
        },
      ]

  return {
    project_title: projectTitle,
    project_goal: `Deliver a validated ${domain} solution for '${projectTitle}' leveraging ${algoStr}.`,
    domain,
    total_estimated_duration: estimatedWeeks,
    total_estimated_hours: { min: runningMinHours, max: runningMaxHours },
    phases,
    milestones,
    deliverables,
    dependencies,
    validation_strategy: validationStrategy,
    risks,
    evidence: {
      domain,
      algorithms: algorithms.map((a) => String(a?.id || a?.metadata?.algorithm_id || a?.name)).filter(Boolean),
      datasets: datasets.map((d) => String(d?.id || d?.metadata?.dataset_id || d?.name)).filter(Boolean),
      papers: papers.map((p) => String(p?.id || p?.metadata?.paper_id || p?.title)).filter(Boolean),
      similar_projects: similarProjects.map((sp) => String(sp?.id || sp?.metadata?.project_id || sp?.title)).filter(Boolean),
      complexity_score: complexity.score,
      complexity_level: complexity.level,
    },
    source: 'deterministic_engine',
  }
}
