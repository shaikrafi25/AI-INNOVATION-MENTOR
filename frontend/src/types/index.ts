// frontend/src/types/index.ts

export interface Paper {
  title: string
  paper_id?: string
  authors?: string | string[]
  year?: string | number
  domain?: string
  url?: string
  summary?: string
  abstract?: string
  relevance_score?: number
}

export interface Dataset {
  name?: string
  title?: string
  dataset_id?: string
  id?: string
  domain?: string
  task?: string
  source_url?: string
  url?: string
  description?: string
  reason?: string
}

export interface Algorithm {
  name: string
  algorithm_id?: string
  id?: string
  category?: string
  complexity?: string
  problem_types?: string | string[]
  applications?: string | string[]
  recommended_applications?: string | string[]
  source: 'knowledge_base' | 'implementation_reasoning' | string
  rationale?: string
  reason?: string
}

export interface Technology {
  name: string
  category?: string
  purpose?: string
  reason?: string
  relationship_to_algorithm?: string
  source: 'knowledge_base' | 'implementation_reasoning' | string
}

export interface ComplexityFactor {
  factor: string
  score: number
  weight: number
  reason: string
}

export interface Complexity {
  score: number
  level: string
  effort_min_hours?: number
  effort_max_hours?: number
  effort_weeks?: string
  estimated_effort?: {
    weeks?: string
    estimated_weeks?: string
    min_hours?: number
    max_hours?: number
    unit?: string
    basis?: string
  }
  factors?: ComplexityFactor[]
  key_challenges?: string[]
  assumptions?: string[]
  limitations?: string[]
}

export interface Phase {
  phase_id?: string
  phase?: number
  phase_number?: number
  name?: string
  title?: string
  objective?: string
  duration: string
  duration_hours?: {
    min?: number
    max?: number
  }
  tasks?: string[]
  goals?: string[]
  deliverables?: string[]
  dependencies?: string[]
  validation?: string[]
  milestone?: string
}

export interface Milestone {
  milestone_id: string
  name: string
  target_phase: string
  criteria: string
}

export interface Risk {
  risk: string
  phase: string
  mitigation: string
  severity?: string
}

export interface DynamicRoadmap {
  project_goal?: string
  total_estimated_duration?: string
  total_estimated_hours?: {
    min?: number
    max?: number
  }
  phases?: Phase[]
  milestones?: Milestone[]
  deliverables?: string[]
  validation_strategy?: string[]
  risks?: Risk[]
  source?: string
}

export interface Traceability {
  domain?: string
  paper_ids?: string[]
  dataset_ids?: string[]
  algorithm_ids?: string[]
  similar_project_ids?: string[]
  complexity_score?: number
  complexity_level?: string
  algorithm_retrieval_mode?: string
  paper_retrieval_mode?: string
}

export interface AnalysisSummary {
  domain?: string
  detected_domain?: string
  feasibility_score?: number
  project_summary?: string
  innovation_highlights?: string[]
  recommended_models?: string[]
  recommended_datasets?: any[]
  research_guidance?: Array<
    | string
    | {
        paper: string
        paper_id?: string
        year?: string | number
        domain?: string
        url?: string
        relevance?: string
        type?: string
      }
  >
  risk_analysis?: string[]
  improvements?: string[]
  final_recommendation?: string
  status?: string
  llm_enabled?: boolean
  llm_notice?: string
}

export interface ProjectAnalysisData {
  project_id?: string
  title: string
  domain: string
  description: string
  detected_domain?: string
  normalized_domain?: string
  domain_source?: string
  is_domain_detected?: boolean
  paper_retrieval_mode?: string
  papers_retrieved_count?: number
  algorithm_retrieval_mode?: string
  algorithms_retrieved_count?: number
  analysis?: AnalysisSummary
  papers: Paper[]
  datasets: Dataset[]
  algorithms: Algorithm[]
  technologies: Technology[]
  complexity?: Complexity
  roadmap?: DynamicRoadmap | Phase[]
  validation_strategy?: string[]
  risks?: Risk[]
  traceability?: Traceability
  created_at?: string
}

export interface ApiResponse<T> {
  status: 'success' | 'error'
  data: T
  message: string
  errors?: any
}

export interface BackendHealth {
  service: string
  status: string
  version: string
  database_connected: boolean
  storage_mode?: string
  gemini_configured?: boolean
  gemini_model?: string
  knowledge_base_records?: {
    papers: number
    datasets: number
    algorithms: number
    projects: number
  }
}

export type ResourceType =
  | 'paper'
  | 'dataset'
  | 'algorithm'
  | 'technology'
  | 'repository'
  | 'documentation'

export interface ResourceQuantityRow {
  category: string
  recommended_quantity: string
  min: number
  max: number
  priority: string
}

export interface ResourceAdditionalItem {
  name: string
  category: string
  purpose: string
  priority: string
  source: string
}

export interface ResourceRequirementReport {
  project_title: string
  domain: string
  complexity_level: string
  complexity_score: number
  summary_table: ResourceQuantityRow[]
  recommended_counts: {
    papers: number
    datasets: number
    algorithms: number
    technologies: number
    additional_tools: number
    total: number
  }
  missing_gaps: string[]
  papers: Array<Record<string, any>>
  datasets: Array<Record<string, any>>
  algorithms: Array<Record<string, any>>
  technologies: Array<Record<string, any>>
  additional_resources: ResourceAdditionalItem[]
  approved_resources_count: number
  prompt_question: string
  supported_inputs: string[]
}

export interface ResourceSubmission {
  resource_type: ResourceType
  title: string
  domain: string
  url?: string
  doi?: string
  authors?: string
  year?: string
  license?: string
  description?: string
  filename?: string
  file_size_bytes?: number
  row_count?: number
  columns?: string[]
  project_title?: string
  project_description?: string
}

export interface ResourceValidationResult {
  validation_status: 'verified_ready' | 'duplicate' | 'needs_review' | 'rejected'
  can_approve: boolean
  requires_explicit_approval: boolean
  normalized: {
    resource_type: ResourceType
    collection: string
    title: string
    domain: string
    url: string
    doi: string
    authors: string
    year: string
    license: string
    description: string
    filename: string
    file_size_bytes?: number
    format: string
    row_count?: number
    columns: string[]
    project_title: string
  }
  checks: Array<{ check: string; status: 'pass' | 'warn' | 'fail'; detail: string }>
  duplicate_check: { isDuplicate: boolean; matchReason?: string; existingId?: string; existingTitle?: string }
  missing_fields: string[]
  relevance_score: number
  licensing_note: string
}

export interface ApprovedResourceRecord {
  id: string
  resource_type: ResourceType
  collection: string
  title: string
  domain: string
  url?: string
  doi?: string
  authors?: string
  year?: string | number
  license?: string
  description?: string
  filename?: string
  format?: string
  approved_at: string
  source: string
}
