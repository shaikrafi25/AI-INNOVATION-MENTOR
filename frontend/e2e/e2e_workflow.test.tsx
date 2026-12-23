// frontend/e2e/e2e_workflow.test.tsx

import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { App } from '../src/App'
import { api } from '../src/services/api'
import type { ProjectAnalysisData } from '../src/types'

// Mock the API methods
vi.mock('../src/services/api', async () => {
  const actual = await vi.importActual('../src/services/api')
  return {
    ...actual,
    api: {
      checkHealth: vi.fn(),
      analyzeProject: vi.fn(),
      downloadReport: vi.fn(),
    }
  }
})

// Canonical mock data matching the verified Plant Leaf Disease Detection analysis
const canonicalPlantDiseaseData: ProjectAnalysisData = {
  project_id: 'proj_e2e_plant_leaf_cv_001',
  title: 'Plant Leaf Disease Detection',
  description: 'Build a computer vision system to detect plant diseases from leaf images.',
  domain: 'Computer Vision',
  detected_domain: 'Computer Vision',
  domain_source: 'Taxonomy Match',
  analysis: {
    project_summary: 'An advanced computer vision system leveraging convolutional neural networks to detect crop pathology from leaf photographs.',
    domain: 'Computer Vision',
    detected_domain: 'Computer Vision',
    domain_confidence: 0.98,
    objective: 'Automated leaf disease diagnosis in field environments.',
    problem_statement: 'Crop pathogens cause substantial agricultural yield losses worldwide.',
  },
  papers: [
    {
      paper_id: 'W3128947192',
      title: 'Deep learning based detection of plant leaf diseases using CNN',
      authors: ['S. Mohanty', 'D. Hughes', 'M. Salathe'],
      year: 2021,
      domain: 'Computer Vision',
      summary: 'Demonstrates deep convolutional networks for automated plant pathology assessment.',
      url: 'https://doi.org/10.3389/fpls.2016.01419'
    },
    {
      paper_id: 'cv_2026_001',
      title: 'VOCAL: Visual Odometry via ContrAstive Learning',
      authors: ['A. Smith', 'B. Jones'],
      year: 2026,
      domain: 'Computer Vision',
      summary: 'State of the art contrastive representation learning for vision benchmarks.',
      url: 'https://arxiv.org/abs/2601.00123'
    }
  ],
  datasets: [
    {
      dataset_id: 'dataset_001',
      title: 'PlantVillage',
      domain: 'Agriculture',
      task: 'Image Classification',
      description: 'Over 54,000 images of healthy and diseased crop leaves across 38 class labels.',
      url: 'https://github.com/spMohanty/PlantVillage-Dataset'
    }
  ],
  algorithms: [
    {
      algorithm_id: 'algorithm_001',
      name: 'Convolutional Neural Network (CNN)',
      domain: 'Computer Vision',
      category: 'Deep Learning',
      complexity: 'High',
      problem_types: ['Image Classification', 'Pathology Detection'],
      target_applications: ['Plant Disease Detection', 'Crop Health Monitoring'],
      rationale: 'Extracts hierarchical 2D spatial features from leaf color and texture patterns.'
    },
    {
      algorithm_id: 'algorithm_002',
      name: 'Transfer Learning (ResNet)',
      domain: 'Computer Vision',
      category: 'Deep Learning',
      complexity: 'Medium',
      problem_types: ['Feature Extraction'],
      target_applications: ['Fine-grained classification'],
      rationale: 'Pre-trained weights mitigate overfitting on limited agricultural field samples.'
    }
  ],
  technologies: [
    {
      name: 'PyTorch',
      category: 'Deep Learning Framework',
      purpose: 'Model training and fine-tuning',
      reason: 'Extensive ecosystem and pre-trained backbones for convolutional architectures.',
      source: 'Implementation Reasoning'
    },
    {
      name: 'OpenCV',
      category: 'Computer Vision Library',
      purpose: 'Image preprocessing & augmentation',
      reason: 'Standard operations for color space conversions and bounding box cropping.',
      source: 'Implementation Reasoning'
    }
  ],
  complexity: {
    score: 61.8,
    level: 'High',
    factors: [
      {
        factor: 'Algorithm Complexity',
        score: 68.0,
        weight: 0.25,
        reason: 'Deep neural network training with convolutional feature extraction.'
      },
      {
        factor: 'Data Complexity',
        score: 65.0,
        weight: 0.20,
        reason: 'Image data requires spatial resizing, augmentation, and color normalization.'
      },
      {
        factor: 'Technology / Integration Complexity',
        score: 60.0,
        weight: 0.20,
        reason: 'Multi-component architecture with deep learning, API, and client layers.'
      },
      {
        factor: 'Scope & Architecture Complexity',
        score: 60.0,
        weight: 0.15,
        reason: 'Standard domain scope for Computer Vision projects.'
      },
      {
        factor: 'Research & Experimentation Complexity',
        score: 55.0,
        weight: 0.10,
        reason: 'Multiple research papers provide verified academic baselines.'
      },
      {
        factor: 'Deployment Complexity',
        score: 55.0,
        weight: 0.10,
        reason: 'Standard REST API and client integration with model containerization.'
      }
    ],
    estimated_effort: {
      min_hours: 120,
      max_hours: 220,
      unit: 'hours',
      estimated_weeks: '7-11 weeks (part-time, ~15-20 hrs/week)',
      basis: 'Derived from normalized multi-factor complexity score of 61.8/100.'
    },
    key_challenges: [
      'Addressing visual variability (lighting conditions, background clutter, and camera angles).',
      'Dataset augmentation and class balance to prevent deep model overfitting.',
      'Tuning convolutional hyperparameters, transfer learning backbones, and GPU memory usage.'
    ],
    assumptions: [
      "Target domain resolved as 'Computer Vision'.",
      '2 algorithm(s) identified from retrieval and reasoning.',
      '1 candidate dataset(s) matched in knowledge base.',
      'Data preprocessing and normalization workload estimated based on domain standards.'
    ],
    limitations: [
      'Exact compute infrastructure (GPU vs. CPU runtime availability) is unspecified.',
      'Production concurrency, throughput requirements, and SLA thresholds are unspecified.'
    ],
    evidence: {
      domain: 'Computer Vision',
      algorithms: ['algorithm_001', 'algorithm_002'],
      datasets: ['dataset_001'],
      papers: ['W3128947192', 'cv_2026_001'],
      similar_projects: ['project_001'],
      technology_sources: ['Implementation Reasoning'],
      algorithm_retrieval_mode: 'domain_filtered'
    }
  },
  validation_strategy: [
    'Data hygiene & leakage prevention: independent holdout test partitions strictly isolated.',
    'Quantitative model benchmarking: cross-validated evaluation against published literature metrics.'
  ],
  risks: [
    {
      risk: 'Outdoor lighting variability and leaf shadows degrade inference accuracy.',
      phase: 'phase_3',
      mitigation: 'Apply heavy photometric augmentation and color normalization during training.'
    }
  ],
  traceability: {
    domain: 'Computer Vision',
    paper_ids: ['W3128947192', 'cv_2026_001'],
    dataset_ids: ['dataset_001'],
    algorithm_ids: ['algorithm_001', 'algorithm_002'],
    similar_project_ids: ['project_001'],
    complexity_score: 61.8,
    complexity_level: 'High',
    algorithm_retrieval_mode: 'domain_filtered',
    paper_retrieval_mode: 'domain_filtered'
  },
  roadmap: {
    project_goal: 'Deliver a robust Computer Vision system for automated plant leaf disease detection.',
    total_estimated_duration: '7-11 weeks (120-220 hours)',
    phases: [
      {
        phase_id: 'phase_1',
        phase: 1,
        title: 'Project Inception, Problem Framing & Literature Review',
        objective: 'Define scope and study existing disease detection baselines.',
        duration: 'Weeks 1-2 (24-44 hours)',
        tasks: ['Review benchmark papers', 'Specify pathology classification taxonomy'],
        deliverables: ['Project charter', 'Literature review synthesis matrix'],
        dependencies: [],
        validation: ['Peer review against benchmark datasets'],
        milestone: 'M1: Problem Charter & Research Baselines Established'
      },
      {
        phase_id: 'phase_2',
        phase: 2,
        title: 'Dataset Acquisition, Curation & Preprocessing',
        objective: 'Acquire PlantVillage images and establish normalization pipeline.',
        duration: 'Weeks 3-5 (36-66 hours)',
        tasks: ['Download PlantVillage dataset', 'Implement albumentations augmentations'],
        deliverables: ['Cleaned dataset repository', 'Preprocessing pipeline'],
        dependencies: ['phase_1'],
        validation: ['Stratified class split verification'],
        milestone: 'M2: Data Pipeline Validated'
      },
      {
        phase_id: 'phase_3',
        phase: 3,
        title: 'Model Training, Fine-Tuning & Architecture Search',
        objective: 'Train CNN and fine-tune ResNet architectures.',
        duration: 'Weeks 6-8 (36-66 hours)',
        tasks: ['Train baseline CNN', 'Fine-tune transfer learning backbone'],
        deliverables: ['Model checkpoints', 'Training run metric logs'],
        dependencies: ['phase_2'],
        validation: ['Loss convergence without overfitting'],
        milestone: 'M3: Core CNN Trained'
      }
    ],
    deliverables: [
      'Project charter',
      'Literature review synthesis matrix',
      'Cleaned dataset repository',
      'Model checkpoints'
    ],
    dependencies: [
      {
        from_phase: 'phase_1',
        to_phase: 'phase_2',
        reason: 'Data acquisition requires finalized scope.'
      },
      {
        from_phase: 'phase_2',
        to_phase: 'phase_3',
        reason: 'Model training requires preprocessed representations.'
      }
    ],
    validation_strategy: [
      'Data hygiene & leakage prevention: independent holdout test partitions strictly isolated.',
      'Quantitative model benchmarking: cross-validated evaluation against published literature metrics.'
    ],
    risks: [
      {
        risk: 'Outdoor lighting variability and leaf shadows degrade inference accuracy.',
        phase: 'phase_3',
        mitigation: 'Apply heavy photometric augmentation and color normalization during training.'
      }
    ],
    evidence: {
      domain: 'Computer Vision',
      algorithms: ['algorithm_001', 'algorithm_002'],
      datasets: ['dataset_001'],
      papers: ['W3128947192', 'cv_2026_001'],
      complexity_score: 61.8,
      complexity_level: 'High'
    }
  }
}

describe('AI INNOVATION MENTOR — STEP 10 END-TO-END WORKFLOW SUITE', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(api.checkHealth).mockResolvedValue({
      service: 'AI Innovation Mentor Backend',
      status: 'healthy',
      version: '1.0.0',
      database_connected: true
    })
    vi.mocked(api.analyzeProject).mockResolvedValue(canonicalPlantDiseaseData)
    vi.mocked(api.downloadReport).mockResolvedValue('ai_mentor_report_test.pdf')
  })

  // Helper to run through input & click analyze
  async function submitAnalysisWorkflow() {
    render(<App />)
    const textarea = screen.getByPlaceholderText(/Build a computer vision system/i)
    fireEvent.change(textarea, {
      target: { value: 'Build a computer vision system to detect plant diseases from leaf images.' }
    })
    const analyzeBtn = screen.getByRole('button', { name: /Analyze Project/i })
    fireEvent.click(analyzeBtn)
    await waitFor(() => {
      expect(screen.getByText(/Executive AI Advisory Summary/i)).toBeInTheDocument()
    })
  }

  it('Test 1: Application loads successfully with header and input controls', async () => {
    render(<App />)
    expect(screen.getAllByText(/AI Innovation Mentor/i).length).toBeGreaterThanOrEqual(1)
    expect(screen.getByPlaceholderText(/Build a computer vision system/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Analyze Project/i })).toBeInTheDocument()
  })

  it('Test 2: Project idea can be entered into the description input', async () => {
    render(<App />)
    const textarea = screen.getByPlaceholderText(/Build a computer vision system/i) as HTMLTextAreaElement
    fireEvent.change(textarea, {
      target: { value: 'Build a computer vision system to detect plant diseases from leaf images.' }
    })
    expect(textarea.value).toBe('Build a computer vision system to detect plant diseases from leaf images.')
  })

  it('Test 3: Analyze button triggers analysis and calls API service', async () => {
    render(<App />)
    const textarea = screen.getByPlaceholderText(/Build a computer vision system/i)
    fireEvent.change(textarea, {
      target: { value: 'Build a computer vision system to detect plant diseases from leaf images.' }
    })
    const analyzeBtn = screen.getByRole('button', { name: /Analyze Project/i })
    fireEvent.click(analyzeBtn)

    await waitFor(() => {
      expect(api.analyzeProject).toHaveBeenCalledWith(expect.objectContaining({
        description: 'Build a computer vision system to detect plant diseases from leaf images.'
      }))
    })
  })

  it('Test 4: Results appear upon completion of analysis', async () => {
    await submitAnalysisWorkflow()
    expect(screen.getAllByText(/Plant Leaf Disease Detection/i).length).toBeGreaterThanOrEqual(1)
    expect(screen.getByText(/Executive AI Advisory Summary/i)).toBeInTheDocument()
    expect(screen.getByText(/An advanced computer vision system leveraging convolutional neural networks/i)).toBeInTheDocument()
  })

  it('Test 5: Domain appears and displays the resolved domain badge', async () => {
    await submitAnalysisWorkflow()
    const domainBadges = screen.getAllByText('Computer Vision')
    expect(domainBadges.length).toBeGreaterThanOrEqual(1)
  })

  it('Test 6: Research papers section appears with genuine paper records', async () => {
    await submitAnalysisWorkflow()
    expect(screen.getByText(/Deep learning based detection of plant leaf diseases using CNN/i)).toBeInTheDocument()
    expect(screen.getAllByText(/W3128947192/i).length).toBeGreaterThanOrEqual(1)
    expect(screen.getByText(/S. Mohanty, D. Hughes, M. Salathe/i)).toBeInTheDocument()
  })

  it('Test 7: Datasets section appears with verified candidate dataset records', async () => {
    await submitAnalysisWorkflow()
    expect(screen.getByText('PlantVillage')).toBeInTheDocument()
    expect(screen.getAllByText(/dataset_001/i).length).toBeGreaterThanOrEqual(1)
    expect(screen.getAllByText(/Image Classification/i).length).toBeGreaterThanOrEqual(1)
  })

  it('Test 8: Algorithms section appears with genuine recommended models and provenance', async () => {
    await submitAnalysisWorkflow()
    expect(screen.getByText(/Convolutional Neural Network \(CNN\)/i)).toBeInTheDocument()
    expect(screen.getByText(/Transfer Learning \(ResNet\)/i)).toBeInTheDocument()
    expect(screen.getAllByText(/algorithm_001/i).length).toBeGreaterThanOrEqual(1)
    expect(screen.getByText(/Extracts hierarchical 2D spatial features/i)).toBeInTheDocument()
  })

  it('Test 9: Complexity appears with score, level, effort, and factor breakdown', async () => {
    await submitAnalysisWorkflow()
    expect(screen.getByText(/61.8/i)).toBeInTheDocument()
    expect(screen.getByText(/Level: HIGH/i)).toBeInTheDocument()
    expect(screen.getByText(/120 - 220 Estimated Engineering Hours/i)).toBeInTheDocument()
    expect(screen.getAllByText(/7-11 weeks/i).length).toBeGreaterThanOrEqual(1)
    expect(screen.getByText('Algorithm Complexity')).toBeInTheDocument()
    expect(screen.getByText('Data Complexity')).toBeInTheDocument()
    expect(screen.getByText('Technology / Integration Complexity')).toBeInTheDocument()
  })

  it('Test 10: Roadmap appears with phases, tasks, deliverables, and duration', async () => {
    await submitAnalysisWorkflow()
    expect(screen.getByText(/Project Inception, Problem Framing & Literature Review/i)).toBeInTheDocument()
    expect(screen.getByText(/Dataset Acquisition, Curation & Preprocessing/i)).toBeInTheDocument()
    expect(screen.getByText(/Model Training, Fine-Tuning & Architecture Search/i)).toBeInTheDocument()
    expect(screen.getByText(/M1: Problem Charter & Research Baselines Established/i)).toBeInTheDocument()
  })

  it('Test 11: Validation, risk, and traceability sections appear with grounded data', async () => {
    await submitAnalysisWorkflow()
    // Validation strategy
    expect(screen.getByText(/Data hygiene & leakage prevention/i)).toBeInTheDocument()
    // Risks
    expect(screen.getByText(/Outdoor lighting variability and leaf shadows degrade inference accuracy/i)).toBeInTheDocument()
    // Traceability
    expect(screen.getAllByText(/algorithm_001/i).length).toBeGreaterThanOrEqual(1)
    expect(screen.getAllByText(/dataset_001/i).length).toBeGreaterThanOrEqual(1)
  })

  it('Test 12: PDF download works when clicked', async () => {
    await submitAnalysisWorkflow()
    const pdfBtn = screen.getByRole('button', { name: /Download PDF/i })
    fireEvent.click(pdfBtn)

    await waitFor(() => {
      expect(api.downloadReport).toHaveBeenCalledWith('pdf', canonicalPlantDiseaseData)
    })
  })

  it('Test 13: DOCX download works when clicked', async () => {
    await submitAnalysisWorkflow()
    const docxBtn = screen.getByRole('button', { name: /Download Word DOCX/i })
    fireEvent.click(docxBtn)

    await waitFor(() => {
      expect(api.downloadReport).toHaveBeenCalledWith('docx', canonicalPlantDiseaseData)
    })
  })

  it('Test 14: PPTX download works when clicked', async () => {
    await submitAnalysisWorkflow()
    const pptxBtn = screen.getByRole('button', { name: /Download PowerPoint/i })
    fireEvent.click(pptxBtn)

    await waitFor(() => {
      expect(api.downloadReport).toHaveBeenCalledWith('pptx', canonicalPlantDiseaseData)
    })
  })
})
