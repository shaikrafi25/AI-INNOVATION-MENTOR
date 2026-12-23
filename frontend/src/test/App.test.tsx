// frontend/src/test/App.test.tsx
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { App } from '../App'
import { ComplexityCard } from '../components/ComplexityCard'
import { api, ApiError } from '../services/api'
import type { ProjectAnalysisData } from '../types'

// Mock API service methods
vi.mock('../services/api', async () => {
  const actual = await vi.importActual('../services/api')
  return {
    ...actual,
    api: {
      checkHealth: vi.fn(),
      analyzeProject: vi.fn(),
      downloadReport: vi.fn(),
    }
  }
})

// Sample realistic payload matching FastAPI backend contract
const mockSuccessData: ProjectAnalysisData = {
  project_id: 'proj_mock_12345',
  title: 'AI Crop Disease Detection',
  description: 'Build a computer vision system to detect plant diseases from leaf images.',
  domain: 'Computer Vision',
  detected_domain: 'Computer Vision',
  domain_source: 'Taxonomy Match',
  analysis: {
    project_summary: 'An advanced computer vision system leveraging convolutional neural networks.',
    domain: 'Computer Vision',
    detected_domain: 'Computer Vision',
    domain_confidence: 0.96,
    objective: 'Automated leaf disease diagnosis in field environments.',
    problem_statement: 'Crop pathogens cause substantial agricultural yield losses.',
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
    }
  ],
  datasets: [
    {
      dataset_id: 'ds_plantvillage_01',
      title: 'PlantVillage Dataset',
      domain: 'Computer Vision',
      task: 'Classification',
      description: 'Over 54,000 images of healthy and diseased crop leaves across 38 class labels.',
      url: 'https://github.com/spMohanty/PlantVillage-Dataset'
    }
  ],
  algorithms: [
    {
      algorithm_id: 'algo_cv_yolo',
      name: 'YOLOv8 Object Detection',
      domain: 'Computer Vision',
      category: 'Object Detection',
      complexity: 'O(N)',
      problem_types: ['Pathology Detection', 'Bounding Box Localization'],
      target_applications: ['Real-time field monitoring'],
      rationale: 'High throughput inference suitable for mobile agricultural robotics.'
    }
  ],
  technologies: [
    {
      name: 'PyTorch',
      category: 'Deep Learning Framework',
      purpose: 'Model training and fine-tuning',
      reason: 'Extensive ecosystem and pre-trained weights for transfer learning.',
      source: 'Implementation Reasoning'
    }
  ],
  complexity: {
    score: 68,
    level: 'High',
    overall_score: 68,
    complexity_level: 'High',
    estimated_duration_weeks: 14,
    estimated_effort: '14 weeks (Medium-High effort)',
    dimensions: {
      algorithm: 70,
      data: 65,
      technology: 60,
      scope: 75,
      research: 68,
      deployment: 70
    },
    factors: [
      { factor: 'Algorithm Complexity', score: 70, weight: 0.25, reason: 'Deep convolutional architectures.' },
      { factor: 'Data Complexity', score: 65, weight: 0.20, reason: 'High-resolution image processing and balancing.' },
      { factor: 'Technology & Integration', score: 60, weight: 0.15, reason: 'Edge runtime deployment.' },
      { factor: 'Scope & Architecture', score: 75, weight: 0.15, reason: 'Multi-class diagnostic pipeline.' },
      { factor: 'Research & Experimentation', score: 68, weight: 0.15, reason: 'Field generalization studies.' },
      { factor: 'Deployment Complexity', score: 70, weight: 0.10, reason: 'Mobile or embedded inference.' }
    ],
    dimension_factors: [
      { dimension: 'Algorithm Complexity', score: 70, weight: 0.25, reason: 'Deep convolutional architectures.' },
      { dimension: 'Data Complexity', score: 65, weight: 0.20, reason: 'High-resolution image processing and balancing.' },
      { dimension: 'Technology & Integration', score: 60, weight: 0.15, reason: 'Edge runtime deployment.' },
      { dimension: 'Scope & Architecture', score: 75, weight: 0.15, reason: 'Multi-class diagnostic pipeline.' },
      { dimension: 'Research & Experimentation', score: 68, weight: 0.15, reason: 'Field generalization studies.' },
      { dimension: 'Deployment Complexity', score: 70, weight: 0.10, reason: 'Mobile or embedded inference.' }
    ],
    key_challenges: [
      'In-field illumination and background variation',
      'Class imbalance across rare plant disease phenotypes'
    ],
    assumptions: [
      'Training images contain centered foliar symptomatic regions',
      'Target deployment device provides hardware accelerator support'
    ]
  },
  roadmap: {
    duration_weeks: 14,
    total_phases: 3,
    phases: [
      {
        phase_number: 1,
        name: 'Data Curation & Annotation Protocol',
        duration_weeks: 4,
        objective: 'Aggregate, clean, and annotate multi-species leaf imagery.',
        tasks: ['Ingest PlantVillage images', 'Apply image augmentation', 'Establish 80/10/10 split'],
        deliverables: ['Curated image manifest', 'Augmented dataset pipeline'],
        validation_gate: 'Zero test contamination and class balance audit',
        milestone: 'Data Pipeline Complete',
        dependencies: []
      },
      {
        phase_number: 2,
        name: 'Model Architecture Design & Transfer Learning',
        duration_weeks: 6,
        objective: 'Train baseline and fine-tuned CNN/YOLO models.',
        tasks: ['Backbone feature extraction', 'Hyperparameter tuning'],
        deliverables: ['Trained model checkpoint weights', 'Validation ROC/PR curves'],
        validation_gate: 'mAP@50 > 0.88 on held-out test split',
        milestone: 'Model Convergence Achieved',
        dependencies: ['Phase 1']
      },
      {
        phase_number: 3,
        name: 'System Optimization & Field Deployment',
        duration_weeks: 4,
        objective: 'Quantize weights and build mobile API wrapper.',
        tasks: ['ONNX runtime conversion', 'FastAPI inference service packaging'],
        deliverables: ['Docker container', 'API benchmark report'],
        validation_gate: '< 100ms inference latency',
        milestone: 'Production-Ready Service',
        dependencies: ['Phase 2']
      }
    ]
  },
  validation_strategy: [
    'Held-out validation set evaluation with strict 5-fold cross validation',
    'Confusion matrix scrutiny across fine-grained foliar disease classes',
    'Stress testing under varying lighting and ambient noise conditions'
  ],
  risks: [
    {
      risk: 'Under-representation of early-stage foliar lesion patterns',
      phase: 'Phase 1',
      mitigation: 'Incorporate synthetic lesion generation and focal loss weighting'
    }
  ],
  traceability: {
    paper_ids: ['W3128947192'],
    dataset_ids: ['ds_plantvillage_01'],
    algorithm_ids: ['algo_cv_yolo'],
    similar_project_ids: [],
    domain: 'Computer Vision',
    retrieval_mode: 'Domain Filtered (Computer Vision)'
  }
}

describe('AI Innovation Mentor Frontend - Step 9 Component & Workflow Tests', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(api.checkHealth).mockResolvedValue({
      status: 'healthy',
      app: 'AI Innovation Mentor API',
      version: '1.0.0'
    })
  })

  // Test 1: Project input renders
  it('1. renders project input textarea, title input, and example seeds', () => {
    render(<App />)
    expect(screen.getByPlaceholderText(/e\.g\. Plant Leaf Disease Diagnostic AI/i)).toBeInTheDocument()
    expect(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Analyze Project/i })).toBeInTheDocument()
    expect(screen.getByText(/Quick Examples:/i)).toBeInTheDocument()
  })

  // Test 2: Analyze button works
  it('2. allows typing project idea and clicking analyze', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)

    render(<App />)
    const textarea = screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i)
    fireEvent.change(textarea, { target: { value: 'Build a computer vision system to detect plant diseases.' } })

    const analyzeBtn = screen.getByRole('button', { name: /Analyze Project/i })
    expect(analyzeBtn).not.toBeDisabled()
    fireEvent.click(analyzeBtn)

    await waitFor(() => {
      expect(api.analyzeProject).toHaveBeenCalledWith({
        title: undefined,
        description: 'Build a computer vision system to detect plant diseases.'
      })
    })
  })

  // Test 3: Loading state appears
  it('3. displays analysis progress and disables analyze button during request', async () => {
    // Return a promise that does not resolve immediately
    let resolvePromise: (val: any) => void
    const pendingPromise = new Promise((resolve) => {
      resolvePromise = resolve
    })
    vi.mocked(api.analyzeProject).mockReturnValueOnce(pendingPromise as any)

    render(<App />)
    const textarea = screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i)
    fireEvent.change(textarea, { target: { value: 'Autonomous driving path planner' } })

    const analyzeBtn = screen.getByRole('button', { name: /Analyze Project/i })
    fireEvent.click(analyzeBtn)

    // Check loading indicator and stage display
    expect(screen.getByText(/Pipeline Execution in Progress/i)).toBeInTheDocument()
    expect(screen.getByText(/Understanding Project Idea/i)).toBeInTheDocument()
    expect(analyzeBtn).toBeDisabled()

    // Resolve promise to clean up
    resolvePromise!(mockSuccessData)
    await waitFor(() => {
      expect(screen.queryByText(/Pipeline Execution in Progress/i)).not.toBeInTheDocument()
    })
  })

  // Test 4: Successful API response renders project overview
  it('4. renders project overview with title, domain, and description', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)

    render(<App />)
    const textarea = screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i)
    fireEvent.change(textarea, { target: { value: 'Plant disease detection' } })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText('AI Crop Disease Detection')).toBeInTheDocument()
      expect(screen.getAllByText('Computer Vision').length).toBeGreaterThan(0)
      expect(screen.getByText(/Executive AI Advisory Summary/i)).toBeInTheDocument()
    })
  })

  // Test 5: Papers render from API data
  it('5. renders retrieved research papers with title, author, year, and external link', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)

    render(<App />)
    const textarea = screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i)
    fireEvent.change(textarea, { target: { value: 'Plant disease detection' } })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText('Deep learning based detection of plant leaf diseases using CNN')).toBeInTheDocument()
      expect(screen.getByText(/S\. Mohanty, D\. Hughes, M\. Salathe/i)).toBeInTheDocument()
      expect(screen.getByText(/Year: 2021/i)).toBeInTheDocument()
      const link = screen.getByRole('link', { name: /View Paper/i })
      expect(link).toHaveAttribute('href', 'https://doi.org/10.3389/fpls.2016.01419')
    })
  })

  // Test 6: Datasets render
  it('6. renders benchmark datasets with title, task, and link', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Plant disease detection' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText('PlantVillage Dataset')).toBeInTheDocument()
      expect(screen.getByText(/Over 54,000 images of healthy and diseased crop leaves/i)).toBeInTheDocument()
      const link = screen.getByRole('link', { name: /Access Dataset/i })
      expect(link).toHaveAttribute('href', 'https://github.com/spMohanty/PlantVillage-Dataset')
    })
  })

  // Test 7: Algorithms render
  it('7. renders algorithm recommendations with category, complexity, and rationale', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Plant disease detection' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText('YOLOv8 Object Detection')).toBeInTheDocument()
      expect(screen.getByText(/Category: Object Detection/i)).toBeInTheDocument()
      expect(screen.getByText(/Complexity: O\(N\)/i)).toBeInTheDocument()
    })
  })

  // Test 8: Technologies render
  it('8. renders technology stack recommendations with category and purpose', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Plant disease detection' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText('PyTorch')).toBeInTheDocument()
      expect(screen.getByText('Deep Learning Framework')).toBeInTheDocument()
      expect(screen.getByText('Model training and fine-tuning')).toBeInTheDocument()
    })
  })

  // Test 9: Complexity renders
  it('9. renders complexity card with score, level, effort, and all 6 dimensions', () => {
    render(<ComplexityCard complexity={mockSuccessData.complexity} />)

    expect(screen.getByTestId('complexity-score')).toHaveTextContent('68.0')
    expect(screen.getByText(/LEVEL: HIGH/i)).toBeInTheDocument()
    expect(screen.getByText(/14 weeks/i)).toBeInTheDocument()
    expect(screen.getAllByText(/Algorithm Complexity/i).length).toBeGreaterThan(0)
    expect(screen.getAllByText(/Data Complexity/i).length).toBeGreaterThan(0)
    expect(screen.getAllByText(/Technology & Integration/i).length).toBeGreaterThan(0)
    expect(screen.getAllByText(/Scope & Architecture/i).length).toBeGreaterThan(0)
    expect(screen.getAllByText(/Research & Experimentation/i).length).toBeGreaterThan(0)
    expect(screen.getAllByText(/Deployment Complexity/i).length).toBeGreaterThan(0)
  })

  // Test 10: Roadmap renders
  it('10. renders project roadmap phases, tasks, deliverables, and milestones', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Plant disease detection' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText('Data Curation & Annotation Protocol')).toBeInTheDocument()
      expect(screen.getByText('Model Architecture Design & Transfer Learning')).toBeInTheDocument()
      expect(screen.getByText('System Optimization & Field Deployment')).toBeInTheDocument()
      expect(screen.getByText(/Ingest PlantVillage images/i)).toBeInTheDocument()
      expect(screen.getByText(/Milestone: Production-Ready Service/i)).toBeInTheDocument()
    })
  })

  // Test 11: Validation renders
  it('11. renders validation strategy checklist items', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Plant disease detection' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText(/Held-out validation set evaluation with strict 5-fold cross validation/i)).toBeInTheDocument()
    })
  })

  // Test 12: Risks render
  it('12. renders risks and architectural mitigations', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Plant disease detection' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText(/Under-representation of early-stage foliar lesion patterns/i)).toBeInTheDocument()
      expect(screen.getByText(/Incorporate synthetic lesion generation and focal loss weighting/i)).toBeInTheDocument()
    })
  })

  // Test 13: Traceability renders
  it('13. renders provenance section with paper IDs, dataset IDs, and algorithm IDs', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Plant disease detection' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText('W3128947192')).toBeInTheDocument()
      expect(screen.getByText('ds_plantvillage_01')).toBeInTheDocument()
      expect(screen.getByText('algo_cv_yolo')).toBeInTheDocument()
    })
  })

  // Test 14: Empty states render
  it('14. handles empty arrays gracefully without crashing', async () => {
    const emptyData: ProjectAnalysisData = {
      project_id: 'p_empty',
      title: 'Empty Analysis',
      description: 'Abstract query with no direct matches',
      domain: 'General AI',
      papers: [],
      datasets: [],
      algorithms: [],
      technologies: []
    }
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(emptyData)

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Abstract test' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText(/No research papers were retrieved for this analysis\./i)).toBeInTheDocument()
      expect(screen.getByText(/No datasets were retrieved for this project domain\./i)).toBeInTheDocument()
      expect(screen.getByText(/No algorithm recommendations were returned\./i)).toBeInTheDocument()
      expect(screen.getByText(/No technology recommendations were returned\./i)).toBeInTheDocument()
    })
  })

  // Test 15: 429 error handled
  it('15. handles 429 quota exceeded error with specific user message', async () => {
    vi.mocked(api.analyzeProject).mockRejectedValueOnce(
      new ApiError('Resource has been exhausted (e.g. check quota).', 429)
    )

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Quota test' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText(/AI service quota is currently unavailable\. Please try again later\./i)).toBeInTheDocument()
    })
  })

  // Test 16: 500/502 error handled
  it('16. handles 500/502 backend failure with retry button', async () => {
    vi.mocked(api.analyzeProject).mockRejectedValueOnce(
      new ApiError('Internal Server Error in pipeline', 500)
    )

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: '500 error test' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText(/Backend analysis failure/i)).toBeInTheDocument()
      expect(screen.getByRole('button', { name: /Retry Analysis/i })).toBeInTheDocument()
    })
  })

  // Test 17: Network error handled
  it('17. handles network connection failure with specific offline message', async () => {
    vi.mocked(api.analyzeProject).mockRejectedValueOnce(
      new ApiError('Failed to fetch', 0)
    )

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Network error test' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByText(/Unable to connect to the AI Innovation Mentor backend/i)).toBeInTheDocument()
    })
  })

  // Test 18: PDF download triggers correctly
  it('18. triggers PDF download on button click', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)
    vi.mocked(api.downloadReport).mockResolvedValueOnce('AI_Crop_Disease_Detection_Report.pdf')

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Plant disease detection' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Download PDF/i })).toBeInTheDocument()
    })

    const pdfBtn = screen.getByRole('button', { name: /Download PDF/i })
    fireEvent.click(pdfBtn)

    await waitFor(() => {
      expect(api.downloadReport).toHaveBeenCalledWith('pdf', expect.objectContaining({ title: 'AI Crop Disease Detection' }))
      expect(screen.getByText(/Successfully generated and downloaded: AI_Crop_Disease_Detection_Report\.pdf/i)).toBeInTheDocument()
    })
  })

  // Test 19: DOCX download triggers correctly
  it('19. triggers DOCX download on button click', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)
    vi.mocked(api.downloadReport).mockResolvedValueOnce('AI_Crop_Disease_Detection_Report.docx')

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Plant disease detection' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Download Word DOCX/i })).toBeInTheDocument()
    })

    const docxBtn = screen.getByRole('button', { name: /Download Word DOCX/i })
    fireEvent.click(docxBtn)

    await waitFor(() => {
      expect(api.downloadReport).toHaveBeenCalledWith('docx', expect.objectContaining({ title: 'AI Crop Disease Detection' }))
      expect(screen.getByText(/Successfully generated and downloaded: AI_Crop_Disease_Detection_Report\.docx/i)).toBeInTheDocument()
    })
  })

  // Test 20: PPTX download triggers correctly
  it('20. triggers PPTX download on button click', async () => {
    vi.mocked(api.analyzeProject).mockResolvedValueOnce(mockSuccessData)
    vi.mocked(api.downloadReport).mockResolvedValueOnce('AI_Crop_Disease_Detection_Slides.pptx')

    render(<App />)
    fireEvent.change(screen.getByPlaceholderText(/Build a computer vision system to detect plant diseases/i), {
      target: { value: 'Plant disease detection' }
    })
    fireEvent.click(screen.getByRole('button', { name: /Analyze Project/i }))

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Download PowerPoint/i })).toBeInTheDocument()
    })

    const pptxBtn = screen.getByRole('button', { name: /Download PowerPoint/i })
    fireEvent.click(pptxBtn)

    await waitFor(() => {
      expect(api.downloadReport).toHaveBeenCalledWith('pptx', expect.objectContaining({ title: 'AI Crop Disease Detection' }))
      expect(screen.getByText(/Successfully generated and downloaded: AI_Crop_Disease_Detection_Slides\.pptx/i)).toBeInTheDocument()
    })
  })
})
