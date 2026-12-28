// @vitest-environment node
import { describe, it, expect } from 'vitest'
import {
  approveAndIndexResource,
  buildResourceRequirementReport,
  validateCandidateResource,
  validateExternalResourceUrl,
} from '../../../server/resourceAnalyzerService.ts'

describe('Project Resource Requirement Analyzer', () => {
  it('scales recommended quantities by complexity and tailors additional resources by domain', () => {
    const ragReport = buildResourceRequirementReport({
      title: 'RAG Research Copilot',
      domain: 'LLM / RAG',
      complexity: { score: 85, level: 'Very High' },
      papers: [{ title: 'Paper A', url: 'https://arxiv.org/abs/2005.11401' }],
      datasets: [{ name: 'Dataset A', url: 'https://example.org/ds' }],
      algorithms: [{ name: 'RAG' }],
      technologies: [{ name: 'Python' }],
    })
    expect(ragReport.summary_table[0].recommended_quantity).toBe('8–12')
    expect(ragReport.additional_resources.some((r) => r.category === 'Vector Database')).toBe(true)
    expect(ragReport.prompt_question).toBe('Which of these resources would you like to provide or add to your project?')

    const cvReport = buildResourceRequirementReport({
      title: 'Crop Leaf Detector',
      domain: 'Computer Vision',
      complexity: { score: 52, level: 'Moderate' },
      papers: [],
      datasets: [],
      algorithms: [],
      technologies: [],
    })
    expect(cvReport.summary_table[0].recommended_quantity).toBe('5–7')
    expect(cvReport.additional_resources.some((r) => r.category === 'Pretrained Models')).toBe(true)
    expect(cvReport.missing_gaps.length).toBeGreaterThan(0)
  })

  it('blocks unsafe URLs, private/loopback hosts, and unsupported file extensions', () => {
    expect(validateExternalResourceUrl('https://archive.ics.uci.edu/dataset/45/heart+disease').valid).toBe(true)
    expect(validateExternalResourceUrl('javascript:alert(1)').valid).toBe(false)
    expect(validateExternalResourceUrl('http://127.0.0.1:8000/secret').valid).toBe(false)
    expect(validateExternalResourceUrl('http://169.254.169.254/latest/meta-data').valid).toBe(false)
    expect(validateExternalResourceUrl('http://192.168.1.1/admin').valid).toBe(false)

    const badFile = validateCandidateResource({
      resource_type: 'dataset',
      title: 'Suspicious Executable',
      filename: 'malware.exe',
      file_size_bytes: 1024,
    })
    expect(badFile.validation_status).toBe('rejected')
    expect(badFile.can_approve).toBe(false)
  })

  it('detects duplicates against existing knowledge base and enforces explicit approval', () => {
    const dup = validateCandidateResource({
      resource_type: 'dataset',
      title: 'PlantVillage',
      domain: 'Agriculture',
      url: 'https://huggingface.co/datasets/mohanty/PlantVillage',
    })
    expect(dup.duplicate_check.isDuplicate).toBe(true)
    expect(dup.validation_status).toBe('duplicate')
    expect(dup.can_approve).toBe(false)

    const validCandidate = validateCandidateResource({
      resource_type: 'dataset',
      title: 'UCI Heart Disease Dataset',
      domain: 'Healthcare / Medical AI',
      url: 'https://archive.ics.uci.edu/dataset/45/heart+disease',
      license: 'CC BY 4.0',
      description: 'Tabular clinical heart disease dataset for risk prediction.',
      project_title: 'Heart Disease Risk Predictor',
      project_description: 'Predict patient heart disease risk from clinical records.',
    })
    expect(validCandidate.can_approve).toBe(true)
    expect(validCandidate.requires_explicit_approval).toBe(true)

    expect(() =>
      approveAndIndexResource({
        resource_type: 'dataset',
        title: 'UCI Heart Disease Dataset',
        domain: 'Healthcare / Medical AI',
        url: 'https://archive.ics.uci.edu/dataset/45/heart+disease',
        explicit_approval: false,
      })
    ).toThrow(/Explicit user approval/i)
  })
})
