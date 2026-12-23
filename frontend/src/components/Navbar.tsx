// frontend/src/components/Navbar.tsx
import React from 'react'

export const Navbar: React.FC = () => {
  return (
    <nav className="sticky-nav">
      <div className="container">
        <div className="nav-links">
          <a href="#overview">Overview</a>
          <a href="#papers">Research Papers</a>
          <a href="#datasets">Datasets</a>
          <a href="#algorithms">Algorithms</a>
          <a href="#technologies">Technologies</a>
          <a href="#complexity">Complexity</a>
          <a href="#roadmap">Roadmap</a>
          <a href="#validation">Validation</a>
          <a href="#risks">Risks</a>
          <a href="#traceability">Traceability</a>
          <a href="#reports" style={{ color: 'var(--accent-blue)', fontWeight: 700 }}>
            📥 Download Reports
          </a>
        </div>
      </div>
    </nav>
  )
}
