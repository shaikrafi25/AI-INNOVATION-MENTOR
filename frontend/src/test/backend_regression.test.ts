// @vitest-environment node
import { describe, it, expect } from 'vitest'
import { getKnowledgeIntegrityReport, retrieveKnowledge } from '../../../server/knowledgeStore.ts'
import {
  GeminiServiceError,
  getGeminiConfigStatus,
  parseGeminiJson,
  validateAndEnrichTraceability,
} from '../../../server/geminiService.ts'
import { resolveProjectDomain } from '../../../server/domainTaxonomy.ts'
import { estimateComplexity } from '../../../server/complexityService.ts'
import { generateDynamicRoadmap } from '../../../server/roadmapService.ts'

describe('Backend regression fixes', () => {
  it('parseGeminiJson handles raw, fenced, and preamble-wrapped JSON and rejects invalid text', () => {
    expect(parseGeminiJson('{"domain":"Computer Vision"}')).toEqual({ domain: 'Computer Vision' })
    expect(parseGeminiJson('```json\n{"feasibility_score":80}\n```')).toEqual({ feasibility_score: 80 })
    expect(parseGeminiJson('Sure! Here is the JSON:\n{"status":"ready"}\nHope this helps.')).toEqual({
      status: 'ready',
    })
    expect(() => parseGeminiJson('not valid json at all')).toThrow(GeminiServiceError)
  })

  it('validateAndEnrichTraceability clamps feasibility score, strips unsafe URLs, and falls back to retrieved datasets', () => {
    const knowledge = {
      similar_projects: [],
      recommended_algorithms: [
        {
          id: 'algorithm_001',
          name: 'Convolutional Neural Network (CNN)',
          content: 'CNN for image classification',
          distance: 0.1,
          metadata: {
            algorithm_id: 'algorithm_001',
            name: 'Convolutional Neural Network (CNN)',
            domain: '',
            complexity: 'High',
          },
        },
      ],
      relevant_datasets: [
        {
          id: 'ds_1',
          name: 'PlantVillage',
          url: 'https://example.org/plantvillage',
          content: 'Leaf images',
          distance: 0.2,
          metadata: {
            dataset_id: 'ds_1',
            title: 'PlantVillage',
            domain: 'Agriculture',
            task: 'Image Classification',
            url: 'https://example.org/plantvillage',
          },
        },
      ],
      relevant_papers: [
        {
          id: 'paper_1',
          title: 'Deep Leaf Classification',
          url: 'javascript:alert(1)',
          content: 'Paper content',
          distance: 0.15,
          metadata: {
            paper_id: 'paper_1',
            title: 'Deep Leaf Classification',
            domain: 'Agriculture',
            url: 'javascript:alert(1)',
          },
        },
      ],
      paper_retrieval_mode: 'domain_filtered',
      algorithm_retrieval_mode: 'domain_filtered',
    }

    const enriched = validateAndEnrichTraceability(
      {
        feasibility_score: 145,
        research_guidance: [{ paper: 'Deep Leaf Classification', relevance: 'Core reference' }],
        recommended_datasets: [],
        recommended_algorithms: [{ name: 'Convolutional Neural Network (CNN)' }],
      },
      knowledge,
      'Agriculture'
    )

    expect(enriched.feasibility_score).toBe(100)
    expect(enriched.research_guidance[0].url).toBe('')
    expect(enriched.recommended_datasets).toHaveLength(1)
    expect(enriched.recommended_datasets[0].dataset_id).toBe('ds_1')
    expect(enriched.recommended_datasets[0].source_type).toBe('knowledge_base')
  })

  it('retrieveKnowledge deduplicates items, demotes survey papers in datasets, and surfaces core algorithms', () => {
    const report = getKnowledgeIntegrityReport()
    expect(report.counts).toMatchObject({ papers: 303, datasets: 145, algorithms: 128, projects: 40 })
    expect(report.duplicate_paper_titles).toBeGreaterThan(0)
    expect(report.misclassified_dataset_surveys).toBeGreaterThan(0)

    const ragBundle = retrieveKnowledge(
      'Build a retrieval augmented generation chatbot over research papers using LLM and embeddings.',
      'LLM / RAG'
    )

    // No duplicate titles in retrieved papers/datasets/algorithms
    const paperTitles = ragBundle.relevant_papers.map((p) => String(p.title || '').toLowerCase())
    expect(new Set(paperTitles).size).toBe(paperTitles.length)

    const dsTitles = ragBundle.relevant_datasets.map((d) => String(d.title || d.name || '').toLowerCase())
    expect(new Set(dsTitles).size).toBe(dsTitles.length)
    expect(dsTitles.every((t) => !t.includes('a survey'))).toBe(true)

    const algoNames = ragBundle.recommended_algorithms.map((a) => String(a.name || '').toLowerCase())
    expect(new Set(algoNames).size).toBe(algoNames.length)

    const agBundle = retrieveKnowledge(
      'Plant leaf disease detection using deep learning image classification.',
      'Agriculture'
    )
    expect(agBundle.recommended_algorithms.some((a) => String(a.name || '').toLowerCase().includes('cnn'))).toBe(true)
    expect(agBundle.relevant_datasets.length).toBeGreaterThan(0)
    expect(agBundle.similar_projects.length).toBeGreaterThan(0)
  })

  it('full deterministic pipeline runs end-to-end with valid complexity and roadmap', async () => {
    const gemini = getGeminiConfigStatus()
    expect(typeof gemini.configured).toBe('boolean')
    expect(gemini.resolved_model.length).toBeGreaterThan(0)

    const { domain, source } = await resolveProjectDomain({
      title: 'Hospital Heart Disease Risk Prediction',
      description: 'Predict patient heart disease risk from clinical patient records using tabular ML.',
    })
    expect(domain).toBe('Healthcare / Medical AI')
    expect(source).toBe('deterministic_rule')

    const knowledge = retrieveKnowledge('heart disease risk prediction clinical patient records', domain)
    const complexity = estimateComplexity({
      title: 'Hospital Heart Disease Risk Prediction',
      description: 'Predict patient heart disease risk from clinical patient records using tabular ML.',
      domain,
      algorithms: knowledge.recommended_algorithms,
      datasets: knowledge.relevant_datasets,
      papers: knowledge.relevant_papers,
      similarProjects: knowledge.similar_projects,
      technologies: [{ name: 'Python', category: 'Language', source: 'implementation_reasoning' }],
    })
    expect(complexity.score).toBeGreaterThan(0)
    expect(complexity.score).toBeLessThanOrEqual(100)
    expect(complexity.factors).toHaveLength(6)

    const roadmap = generateDynamicRoadmap({
      projectTitle: 'Hospital Heart Disease Risk Prediction',
      domain,
      description: 'Predict patient heart disease risk from clinical patient records using tabular ML.',
      algorithms: knowledge.recommended_algorithms,
      technologies: [{ name: 'Python', category: 'Language', source: 'implementation_reasoning' }],
      datasets: knowledge.relevant_datasets,
      papers: knowledge.relevant_papers,
      similarProjects: knowledge.similar_projects,
      complexity,
    })
    expect(roadmap.phases.length).toBeGreaterThanOrEqual(5)
    expect(roadmap.milestones.length).toBe(roadmap.phases.length)
  })
})
