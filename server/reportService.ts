import PDFDocument from 'pdfkit'
import { Document, HeadingLevel, Packer, Paragraph, TextRun } from 'docx'
import PptxGenJS from 'pptxgenjs'

function safeFilename(title: string, ext: string): string {
  const slug = (title || 'ai_innovation_mentor_report')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '_')
    .replace(/^_+|_+$/g, '')
    .slice(0, 48)
  return `${slug || 'ai_innovation_mentor_report'}.${ext}`
}

function safeHttpUrl(url: unknown): string {
  const raw = String(url ?? '').trim()
  if (!raw) return ''
  try {
    const parsed = new URL(raw)
    return parsed.protocol === 'http:' || parsed.protocol === 'https:' ? parsed.toString() : ''
  } catch {
    return ''
  }
}

function getPhases(data: any): any[] {
  if (Array.isArray(data?.roadmap)) return data.roadmap
  if (Array.isArray(data?.roadmap?.phases)) return data.roadmap.phases
  return []
}

function getRisks(data: any): any[] {
  if (Array.isArray(data?.risks)) return data.risks
  if (Array.isArray(data?.roadmap?.risks)) return data.roadmap.risks
  if (Array.isArray(data?.analysis?.risk_analysis)) {
    return data.analysis.risk_analysis.map((r: string) => ({ risk: r, phase: 'General', mitigation: 'Apply iterative validation and monitoring.' }))
  }
  return []
}

function getValidation(data: any): string[] {
  if (Array.isArray(data?.validation_strategy)) return data.validation_strategy
  if (Array.isArray(data?.roadmap?.validation_strategy)) return data.roadmap.validation_strategy
  return []
}

export async function generatePdfReport(data: any): Promise<{ buffer: Buffer; filename: string; mediaType: string }> {
  const title = data?.title || 'AI Innovation Project Report'
  const domain = data?.domain || 'General AI'
  const filename = safeFilename(title, 'pdf')

  const buffer = await new Promise<Buffer>((resolve, reject) => {
    const doc = new PDFDocument({ margin: 50, size: 'A4' })
    const chunks: Buffer[] = []
    doc.on('data', (c) => chunks.push(c))
    doc.on('end', () => resolve(Buffer.concat(chunks)))
    doc.on('error', reject)

    // Cover header
    doc.rect(0, 0, doc.page.width, 130).fill('#0f172a')
    doc.fillColor('#ffffff').fontSize(22).font('Helvetica-Bold').text(title, 50, 38, { width: 495 })
    doc.fillColor('#93c5fd').fontSize(11).font('Helvetica').text(`Domain: ${domain}  |  AI Innovation Mentor Grounded Report`, 50, 95)
    doc.moveDown(3)
    doc.y = 155

    const section = (heading: string) => {
      doc.moveDown(0.8)
      doc.fillColor('#1e40af').fontSize(14).font('Helvetica-Bold').text(heading)
      doc.moveTo(50, doc.y + 2).lineTo(545, doc.y + 2).strokeColor('#cbd5e1').lineWidth(0.8).stroke()
      doc.moveDown(0.5)
      doc.fillColor('#1e293b').fontSize(10).font('Helvetica')
    }

    // Overview
    section('1. Project Overview & Executive Summary')
    doc.text(`Proposal Description: ${data?.description || 'N/A'}`, { lineGap: 3 })
    doc.moveDown(0.4)
    if (data?.analysis?.project_summary) {
      doc.text(`AI Analysis Summary: ${data.analysis.project_summary}`, { lineGap: 3 })
    }
    if (data?.analysis?.feasibility_score !== undefined) {
      doc.moveDown(0.3).font('Helvetica-Bold').text(`Feasibility Score: ${data.analysis.feasibility_score}/100`).font('Helvetica')
    }
    if (data?.analysis?.final_recommendation) {
      doc.moveDown(0.3).text(`Mentor Recommendation: ${data.analysis.final_recommendation}`, { lineGap: 3 })
    }

    // Complexity
    if (data?.complexity) {
      section('2. Multi-Factor Complexity Assessment')
      doc.font('Helvetica-Bold').text(`Overall Score: ${data.complexity.score}/100 (${data.complexity.level})`).font('Helvetica')
      const effort = data.complexity.estimated_effort
      if (effort) {
        doc.text(`Estimated Effort: ${effort.min_hours}-${effort.max_hours} hours (${effort.estimated_weeks || ''})`)
      }
      if (Array.isArray(data.complexity.factors)) {
        doc.moveDown(0.3)
        for (const f of data.complexity.factors) {
          doc.text(`• ${f.factor}: ${f.score}/100 (weight ${(f.weight * 100).toFixed(0)}%) — ${f.reason}`, { lineGap: 2 })
        }
      }
    }

    // Research Papers
    const papers = Array.isArray(data?.papers) ? data.papers : []
    section(`3. Grounded Research Literature (${papers.length})`)
    if (!papers.length) {
      doc.text('No matching papers retrieved from the knowledge base.')
    } else {
      papers.forEach((p: any, idx: number) => {
        doc.font('Helvetica-Bold').text(`[${idx + 1}] ${p.title || 'Untitled Paper'} (${p.year || 'N/A'})`).font('Helvetica')
        if (p.paper_id) doc.text(`    ID: ${p.paper_id}  |  Domain: ${p.domain || domain}`)
        if (p.authors) doc.text(`    Authors: ${Array.isArray(p.authors) ? p.authors.join(', ') : p.authors}`)
        const safePaperUrl = safeHttpUrl(p.url)
        if (safePaperUrl) doc.fillColor('#2563eb').text(`    URL: ${safePaperUrl}`).fillColor('#1e293b')
        doc.moveDown(0.3)
      })
    }

    // Datasets
    const datasets = Array.isArray(data?.datasets) ? data.datasets : []
    section(`4. Recommended Benchmark Datasets (${datasets.length})`)
    datasets.forEach((d: any, idx: number) => {
      doc.font('Helvetica-Bold').text(`${idx + 1}. ${d.name || d.title || 'Dataset'} [${d.dataset_id || d.id || 'KB'}]`).font('Helvetica')
      doc.text(`   Task: ${d.task || 'General'}  |  Domain: ${d.domain || domain}`)
      if (d.description) doc.text(`   ${String(d.description).slice(0, 260)}`, { lineGap: 2 })
      doc.moveDown(0.25)
    })

    // Algorithms & Technologies
    const algorithms = Array.isArray(data?.algorithms) ? data.algorithms : []
    section(`5. Recommended Algorithms (${algorithms.length})`)
    algorithms.forEach((a: any, idx: number) => {
      doc.font('Helvetica-Bold').text(`${idx + 1}. ${a.name || 'Algorithm'} (${a.complexity || 'N/A'} complexity)`).font('Helvetica')
      if (a.rationale || a.reason) doc.text(`   Rationale: ${a.rationale || a.reason}`, { lineGap: 2 })
      doc.moveDown(0.2)
    })

    const techs = Array.isArray(data?.technologies) ? data.technologies : []
    section(`6. Technology Stack (${techs.length})`)
    techs.forEach((t: any) => {
      doc.text(`• ${t.name} (${t.category || 'Tool'}): ${t.purpose || t.reason || ''}`, { lineGap: 2 })
    })

    // Roadmap
    const phases = getPhases(data)
    section(`7. Dynamic Development Roadmap (${phases.length} Phases)`)
    phases.forEach((ph: any) => {
      doc.font('Helvetica-Bold').text(`Phase ${ph.phase || ''}: ${ph.name || ph.title} — ${ph.duration || ''}`).font('Helvetica')
      if (ph.objective) doc.text(`  Objective: ${ph.objective}`)
      if (Array.isArray(ph.tasks)) {
        ph.tasks.forEach((task: string) => doc.text(`   - ${task}`, { lineGap: 1.5 }))
      }
      if (ph.milestone) doc.fillColor('#0f766e').text(`  Milestone: ${ph.milestone}`).fillColor('#1e293b')
      doc.moveDown(0.35)
    })

    // Validation & Risks
    const validation = getValidation(data)
    if (validation.length) {
      section('8. Validation Strategy')
      validation.forEach((v) => doc.text(`• ${v}`, { lineGap: 2 }))
    }

    const risks = getRisks(data)
    if (risks.length) {
      section('9. Risk Register & Mitigations')
      risks.forEach((r: any) => {
        doc.font('Helvetica-Bold').text(`• ${r.risk} (${r.phase || 'General'})`).font('Helvetica')
        doc.text(`  Mitigation: ${r.mitigation || ''}`)
        doc.moveDown(0.2)
      })
    }

    doc.end()
  })

  return { buffer, filename, mediaType: 'application/pdf' }
}

export async function generateDocxReport(data: any): Promise<{ buffer: Buffer; filename: string; mediaType: string }> {
  const title = data?.title || 'AI Innovation Project Report'
  const domain = data?.domain || 'General AI'
  const filename = safeFilename(title, 'docx')

  const children: Paragraph[] = [
    new Paragraph({ text: title, heading: HeadingLevel.TITLE }),
    new Paragraph({
      children: [new TextRun({ text: `Domain: ${domain}  |  Generated by AI Innovation Mentor`, italics: true, color: '475569' })],
      spacing: { after: 300 },
    }),
    new Paragraph({ text: '1. Project Overview', heading: HeadingLevel.HEADING_1 }),
    new Paragraph({ text: data?.description || 'N/A', spacing: { after: 120 } }),
  ]

  if (data?.analysis?.project_summary) {
    children.push(new Paragraph({ text: `Executive Summary: ${data.analysis.project_summary}`, spacing: { after: 120 } }))
  }
  if (data?.analysis?.feasibility_score !== undefined) {
    children.push(new Paragraph({ children: [new TextRun({ text: `Feasibility Score: ${data.analysis.feasibility_score}/100`, bold: true })] }))
  }
  if (data?.analysis?.final_recommendation) {
    children.push(new Paragraph({ text: `Recommendation: ${data.analysis.final_recommendation}`, spacing: { after: 200 } }))
  }

  if (data?.complexity) {
    children.push(new Paragraph({ text: '2. Complexity Assessment', heading: HeadingLevel.HEADING_1 }))
    children.push(new Paragraph({
      children: [new TextRun({ text: `Score: ${data.complexity.score}/100 (${data.complexity.level})`, bold: true })],
    }))
    if (data.complexity.estimated_effort) {
      children.push(new Paragraph({
        text: `Estimated Effort: ${data.complexity.estimated_effort.min_hours}-${data.complexity.estimated_effort.max_hours} hours (${data.complexity.estimated_effort.estimated_weeks || ''})`,
      }))
    }
    for (const f of data.complexity.factors || []) {
      children.push(new Paragraph({ text: `• ${f.factor}: ${f.score}/100 — ${f.reason}`, bullet: { level: 0 } }))
    }
  }

  children.push(new Paragraph({ text: '3. Research Papers', heading: HeadingLevel.HEADING_1 }))
  for (const p of data?.papers || []) {
    children.push(new Paragraph({
      children: [new TextRun({ text: `${p.title || 'Untitled'} (${p.year || 'N/A'})`, bold: true })],
    }))
    const safePaperUrl = safeHttpUrl(p.url)
    children.push(new Paragraph({ text: `ID: ${p.paper_id || p.id || 'N/A'} | Domain: ${p.domain || domain}${safePaperUrl ? ` | ${safePaperUrl}` : ''}` }))
  }

  children.push(new Paragraph({ text: '4. Benchmark Datasets', heading: HeadingLevel.HEADING_1 }))
  for (const d of data?.datasets || []) {
    children.push(new Paragraph({
      text: `${d.name || d.title || 'Dataset'} (${d.task || 'General'}) — ${d.domain || domain}`,
      bullet: { level: 0 },
    }))
  }

  children.push(new Paragraph({ text: '5. Recommended Algorithms', heading: HeadingLevel.HEADING_1 }))
  for (const a of data?.algorithms || []) {
    children.push(new Paragraph({
      text: `${a.name || 'Algorithm'} [${a.complexity || 'N/A'}]: ${a.rationale || a.reason || ''}`,
      bullet: { level: 0 },
    }))
  }

  children.push(new Paragraph({ text: '6. Technology Stack', heading: HeadingLevel.HEADING_1 }))
  for (const t of data?.technologies || []) {
    children.push(new Paragraph({
      text: `${t.name} (${t.category || 'Tool'}): ${t.purpose || t.reason || ''}`,
      bullet: { level: 0 },
    }))
  }

  children.push(new Paragraph({ text: '7. Development Roadmap', heading: HeadingLevel.HEADING_1 }))
  for (const ph of getPhases(data)) {
    children.push(new Paragraph({ text: `Phase ${ph.phase || ''}: ${ph.name || ph.title} (${ph.duration || ''})`, heading: HeadingLevel.HEADING_2 }))
    if (ph.objective) children.push(new Paragraph({ text: ph.objective }))
    for (const task of ph.tasks || []) {
      children.push(new Paragraph({ text: task, bullet: { level: 0 } }))
    }
    if (ph.milestone) {
      children.push(new Paragraph({ children: [new TextRun({ text: `Milestone: ${ph.milestone}`, italics: true, bold: true })] }))
    }
  }

  const validation = getValidation(data)
  if (validation.length) {
    children.push(new Paragraph({ text: '8. Validation Strategy', heading: HeadingLevel.HEADING_1 }))
    for (const v of validation) children.push(new Paragraph({ text: v, bullet: { level: 0 } }))
  }

  const risks = getRisks(data)
  if (risks.length) {
    children.push(new Paragraph({ text: '9. Risk Register', heading: HeadingLevel.HEADING_1 }))
    for (const r of risks) {
      children.push(new Paragraph({ text: `${r.risk} (${r.phase || 'General'}) — Mitigation: ${r.mitigation || ''}`, bullet: { level: 0 } }))
    }
  }

  const document = new Document({ sections: [{ children }] })
  const buffer = await Packer.toBuffer(document)
  return {
    buffer: Buffer.from(buffer),
    filename,
    mediaType: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  }
}

export async function generatePptxReport(data: any): Promise<{ buffer: Buffer; filename: string; mediaType: string }> {
  const title = data?.title || 'AI Innovation Project'
  const domain = data?.domain || 'General AI'
  const filename = safeFilename(title, 'pptx')

  const pptx = new PptxGenJS()
  pptx.layout = 'LAYOUT_16x9'
  pptx.title = title

  const addContentSlide = (heading: string, bullets: string[], subtitle?: string) => {
    const slide = pptx.addSlide()
    slide.background = { color: 'F8FAFC' }
    slide.addShape('rect', { x: 0, y: 0, w: 10, h: 0.9, fill: { color: '0F172A' } })
    slide.addText(heading, { x: 0.5, y: 0.18, w: 9, h: 0.55, fontSize: 22, bold: true, color: 'FFFFFF' })
    if (subtitle) {
      slide.addText(subtitle, { x: 0.5, y: 1.05, w: 9, h: 0.4, fontSize: 12, italic: true, color: '475569' })
    }
    const textItems = bullets.slice(0, 8).map((b) => ({
      text: b,
      options: { bullet: true, breakLine: true, fontSize: 13.5, color: '1E293B', paraSpaceAfter: 8 },
    }))
    slide.addText(textItems, { x: 0.6, y: subtitle ? 1.55 : 1.25, w: 8.8, h: 3.7, valign: 'top' })
    slide.addText(`AI Innovation Mentor • ${domain}`, { x: 0.5, y: 5.2, w: 9, h: 0.3, fontSize: 9, color: '94A3B8' })
  }

  // Slide 1: Cover
  const cover = pptx.addSlide()
  cover.background = { color: '0F172A' }
  cover.addShape('rect', { x: 0, y: 4.5, w: 10, h: 0.08, fill: { color: '2563EB' } })
  cover.addText('AI INNOVATION MENTOR', { x: 0.7, y: 1.1, w: 8.6, h: 0.4, fontSize: 13, bold: true, color: '38BDF8', charSpacing: 3 })
  cover.addText(title, { x: 0.7, y: 1.65, w: 8.6, h: 1.6, fontSize: 32, bold: true, color: 'FFFFFF' })
  cover.addText(`Domain: ${domain}  |  Grounded Research & Engineering Plan`, { x: 0.7, y: 3.55, w: 8.6, h: 0.5, fontSize: 16, color: 'CBD5E1' })

  const papers = data?.papers || []
  const datasets = data?.datasets || []
  const algorithms = data?.algorithms || []
  const techs = data?.technologies || []
  const phases = getPhases(data)
  const risks = getRisks(data)
  const validation = getValidation(data)

  addContentSlide('2. Executive Summary', [
    data?.description || 'N/A',
    data?.analysis?.project_summary || 'Grounded project analysis completed.',
    `Feasibility Score: ${data?.analysis?.feasibility_score ?? 'N/A'}/100`,
    `Complexity Level: ${data?.complexity?.level ?? 'Moderate'} (${data?.complexity?.score ?? 'N/A'}/100)`,
  ])

  addContentSlide('3. Problem Scope & Domain', [
    `Canonical Domain: ${domain}`,
    `Detection Source: ${data?.domain_source || 'auto'}`,
    ...(data?.analysis?.innovation_highlights || ['Grounded in retrieved knowledge base records.']),
  ])

  addContentSlide('4. Grounded Literature Review',
    papers.length
      ? papers.map((p: any) => `${p.title} (${p.year || 'N/A'}) — [${p.paper_id || p.id}]`)
      : ['No matching papers retrieved from the knowledge base.'],
    `Retrieval mode: ${data?.paper_retrieval_mode || 'domain_filtered'}`
  )

  addContentSlide('5. Benchmark Datasets',
    datasets.length
      ? datasets.map((d: any) => `${d.name || d.title} (${d.task || 'General'}) — ${d.domain || domain}`)
      : ['Custom domain data collection recommended.']
  )

  addContentSlide('6. Recommended Algorithms',
    algorithms.length
      ? algorithms.map((a: any) => `${a.name} (${a.complexity || 'N/A'} complexity): ${String(a.rationale || a.reason || '').slice(0, 120)}`)
      : ['Baseline ML algorithms recommended.']
  )

  addContentSlide('7. Technology Stack',
    techs.map((t: any) => `${t.name} [${t.category || 'Tool'}]: ${t.purpose || t.reason || ''}`)
  )

  addContentSlide('8. Complexity Assessment',
    [
      `Overall Score: ${data?.complexity?.score ?? 'N/A'}/100 (${data?.complexity?.level ?? 'N/A'})`,
      `Estimated Effort: ${data?.complexity?.estimated_effort?.min_hours ?? 60}-${data?.complexity?.estimated_effort?.max_hours ?? 120} hrs`,
      ...(data?.complexity?.factors || []).map((f: any) => `${f.factor}: ${f.score}/100 (weight ${(f.weight * 100).toFixed(0)}%)`),
    ]
  )

  addContentSlide('9. Key Implementation Challenges',
    data?.complexity?.key_challenges || ['Standard data curation and integration challenges.']
  )

  phases.slice(0, 4).forEach((ph: any, idx: number) => {
    addContentSlide(`${10 + idx}. Roadmap — Phase ${ph.phase || idx + 1}: ${ph.name || ph.title}`,
      [
        `Objective: ${ph.objective || ''}`,
        ...(ph.tasks || []).slice(0, 4),
        `Milestone: ${ph.milestone || ''}`,
      ],
      ph.duration || ''
    )
  })

  addContentSlide('14. Validation Strategy',
    validation.length ? validation : ['Holdout testing, benchmarking, and end-to-end verification.']
  )

  addContentSlide('15. Risk Analysis & Mitigations',
    risks.length
      ? risks.map((r: any) => `${r.risk} → ${r.mitigation}`)
      : ['Monitor data quality, overfitting, and API latency.']
  )

  addContentSlide('16. Final Recommendation & Next Steps', [
    data?.analysis?.final_recommendation || 'Execute Phase 1 literature benchmarking and validate baseline metrics.',
    `Total Roadmap Phases: ${phases.length}`,
    `Evidence IDs: ${papers.length} papers, ${datasets.length} datasets, ${algorithms.length} algorithms`,
    'Ready for academic proposal submission and sprint execution.',
  ])

  const output = (await pptx.write({ outputType: 'nodebuffer' })) as Buffer
  return {
    buffer: Buffer.from(output),
    filename,
    mediaType: 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
  }
}
