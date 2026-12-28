// frontend/src/components/Navbar.tsx
import React, { useEffect, useState } from 'react'

const NAV_ITEMS = [
  { id: 'overview', label: 'Overview' },
  { id: 'papers', label: 'Research Papers' },
  { id: 'datasets', label: 'Datasets' },
  { id: 'algorithms', label: 'Algorithms' },
  { id: 'technologies', label: 'Technologies' },
  { id: 'complexity', label: 'Complexity' },
  { id: 'roadmap', label: 'Roadmap' },
  { id: 'validation', label: 'Validation' },
  { id: 'risks', label: 'Risks' },
  { id: 'traceability', label: 'Traceability' },
  { id: 'resource-analyzer', label: 'Resource Analyzer' },
  { id: 'reports', label: '📥 Download Reports', highlight: true },
]

export const Navbar: React.FC = () => {
  const [activeId, setActiveId] = useState<string>('overview')

  useEffect(() => {
    if (typeof IntersectionObserver === 'undefined') return

    const elements = NAV_ITEMS.map((item) => document.getElementById(item.id)).filter(
      (el): el is HTMLElement => el !== null
    )
    if (elements.length === 0) return

    const visible = new Map<string, number>()

    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            visible.set(entry.target.id, entry.intersectionRatio)
          } else {
            visible.delete(entry.target.id)
          }
        }
        if (visible.size === 0) return
        let bestId = ''
        let bestTop = Infinity
        for (const id of visible.keys()) {
          const el = document.getElementById(id)
          if (!el) continue
          const dist = Math.abs(el.getBoundingClientRect().top - 90)
          if (dist < bestTop) {
            bestTop = dist
            bestId = id
          }
        }
        if (bestId) setActiveId(bestId)
      },
      {
        rootMargin: '-18% 0px -58% 0px',
        threshold: [0, 0.15, 0.35],
      }
    )

    for (const el of elements) observer.observe(el)
    return () => observer.disconnect()
  }, [])

  return (
    <nav className="sticky-nav" aria-label="Analysis sections">
      <div className="container">
        <div className="nav-links">
          {NAV_ITEMS.map((item) => {
            const isActive = activeId === item.id
            return (
              <a
                key={item.id}
                href={`#${item.id}`}
                className={isActive ? 'active' : undefined}
                aria-current={isActive ? 'location' : undefined}
                onClick={() => setActiveId(item.id)}
                style={item.highlight ? { color: 'var(--accent-blue)', fontWeight: 700 } : undefined}
              >
                {item.label}
              </a>
            )
          })}
        </div>
      </div>
    </nav>
  )
}

