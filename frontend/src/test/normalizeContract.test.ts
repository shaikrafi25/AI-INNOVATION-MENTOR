import { describe, it, expect } from 'vitest'
import { normalizeProjectAnalysisData } from '../services/api'

describe('normalizeProjectAnalysisData (live nested ChromaDB contract)', () => {
  it('unwraps nested metadata on papers, datasets, algorithms, and derives traceability IDs', () => {
    const liveBackendPayload = {
      project_id: 'proj_live_1',
      title: 'Plant Disease Classifier',
      domain: 'Agriculture',
      description: 'Classify plant leaf diseases from smartphone photos.',
      paper_retrieval_mode: 'domain_filtered',
      algorithm_retrieval_mode: 'domain_filtered',
      analysis: {
        project_summary: 'CNN-based leaf classifier.',
        recommended_algorithms: [
          {
            name: 'ResNet',
            algorithm_id: 'algo_resnet',
            source: 'knowledge_base',
            reason: 'Strong residual feature extractor for leaf lesions.',
          },
        ],
      },
      papers: [
        {
          id: 'openalex_W999',
          metadata: {
            paper_id: 'openalex_W999',
            title: 'Residual Networks for Crop Pathology',
            authors: 'Jane Doe, John Smith',
            year: '2025',
            domain: 'Agriculture',
            url: 'https://openalex.org/W999',
          },
          content: 'Abstract of crop pathology paper.',
          distance: 0.25,
        },
      ],
      datasets: [
        {
          id: 'dataset_plantvillage',
          metadata: {
            dataset_id: 'dataset_plantvillage',
            title: 'PlantVillage',
            domain: 'Agriculture',
            task: 'Image Classification',
            url: 'https://example.org/plantvillage',
          },
          content: '54k labeled leaf images.',
          distance: 0.18,
        },
      ],
      algorithms: [
        {
          id: 'algo_resnet',
          metadata: {
            algorithm_id: 'algo_resnet',
            name: 'ResNet',
            category: 'Deep Learning',
            complexity: 'High',
            problem_types: 'Image Classification',
            recommended_applications: 'Computer Vision, Agriculture',
          },
          content: 'Residual neural network.',
          distance: 0.22,
        },
      ],
      similar_projects: [{ id: 'project_001', metadata: { project_id: 'project_001' } }],
      technologies: [],
      complexity: { score: 62.5, level: 'High' },
    }

    const normalized = normalizeProjectAnalysisData(liveBackendPayload)

    expect(normalized.papers[0].title).toBe('Residual Networks for Crop Pathology')
    expect(normalized.papers[0].paper_id).toBe('openalex_W999')
    expect(normalized.papers[0].authors).toBe('Jane Doe, John Smith')
    expect(normalized.papers[0].url).toBe('https://openalex.org/W999')

    expect(normalized.datasets[0].name).toBe('PlantVillage')
    expect(normalized.datasets[0].dataset_id).toBe('dataset_plantvillage')
    expect(normalized.datasets[0].task).toBe('Image Classification')
    expect(normalized.datasets[0].source_url).toBe('https://example.org/plantvillage')

    expect(normalized.algorithms[0].name).toBe('ResNet')
    expect(normalized.algorithms[0].algorithm_id).toBe('algo_resnet')
    expect(normalized.algorithms[0].source).toBe('knowledge_base')
    expect(normalized.algorithms[0].rationale).toContain('residual feature extractor')

    expect(normalized.traceability?.paper_ids).toEqual(['openalex_W999'])
    expect(normalized.traceability?.dataset_ids).toEqual(['dataset_plantvillage'])
    expect(normalized.traceability?.algorithm_ids).toEqual(['algo_resnet'])
    expect(normalized.traceability?.similar_project_ids).toEqual(['project_001'])
  })
})
