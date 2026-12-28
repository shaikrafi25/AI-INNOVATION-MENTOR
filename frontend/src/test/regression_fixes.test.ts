import { describe, it, expect } from 'vitest'
import { ApiError, normalizeErrorMessage, normalizeProjectAnalysisData, safeHttpUrl } from '../services/api'

describe('Frontend regression fixes', () => {
  it('safeHttpUrl allows only http and https protocols', () => {
    expect(safeHttpUrl('https://arxiv.org/abs/2005.11401')).toBe('https://arxiv.org/abs/2005.11401')
    expect(safeHttpUrl('http://example.com/dataset')).toBe('http://example.com/dataset')
    expect(safeHttpUrl('javascript:alert(1)')).toBeNull()
    expect(safeHttpUrl('data:text/html,<script>alert(1)</script>')).toBeNull()
    expect(safeHttpUrl('vbscript:msgbox(1)')).toBeNull()
    expect(safeHttpUrl('not-a-url')).toBeNull()
    expect(safeHttpUrl('')).toBeNull()
    expect(safeHttpUrl(null)).toBeNull()
  })

  it('normalizeErrorMessage preserves 503 and 403 config messages', () => {
    expect(normalizeErrorMessage(new ApiError('GEMINI_API_KEY is not configured.', 503))).toBe(
      'GEMINI_API_KEY is not configured.'
    )
    expect(normalizeErrorMessage(new ApiError('Gemini API key is invalid.', 403))).toBe(
      'Gemini API key is invalid.'
    )
    expect(normalizeErrorMessage(new ApiError('Too many requests', 429))).toContain('quota')
    expect(normalizeErrorMessage(new ApiError('Missing', 404))).toContain('could not be found')
    expect(normalizeErrorMessage(new ApiError('Boom', 500))).toContain('Backend analysis failure')
  })

  it('normalizeProjectAnalysisData preserves Knowledge-Base Mode without fabricating LLM fields', () => {
    const payload = {
      project_id: 'proj_kb_1',
      title: 'Crop Leaf Classifier',
      domain: 'Agriculture',
      description: 'Classify crop diseases from leaf photos.',
      analysis: {
        domain: 'Agriculture',
        status: 'ready',
        llm_enabled: false,
        llm_notice: 'GEMINI_API_KEY is not configured.',
        research_guidance: [
          {
            paper: 'Sample Paper',
            paper_id: 'p1',
            year: 2024,
            domain: 'Agriculture',
            url: 'https://example.org/paper',
            relevance: 'Retrieved directly from curated knowledge base.',
          },
        ],
      },
      papers: [],
      datasets: [],
      algorithms: [],
      technologies: [],
    }

    const normalized = normalizeProjectAnalysisData(payload)
    expect(normalized.analysis?.llm_enabled).toBe(false)
    expect(normalized.analysis?.llm_notice).toBe('GEMINI_API_KEY is not configured.')
    expect(normalized.analysis?.project_summary).toBeUndefined()
    expect(normalized.analysis?.feasibility_score).toBeUndefined()
    expect(normalized.analysis?.final_recommendation).toBeUndefined()
  })
})
