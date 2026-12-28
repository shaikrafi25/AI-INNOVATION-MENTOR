import { useEffect } from 'react'

/**
 * Attaches lightweight, zero-rerender pointer spotlight + gentle tilt effects
 * on desktop devices using requestAnimationFrame and CSS custom properties,
 * plus IntersectionObserver scroll reveals for result sections.
 * Automatically disabled on touch devices and when prefers-reduced-motion is set.
 */
export function usePointerMotion(triggerKey?: string | null) {
  useEffect(() => {
    if (typeof window === 'undefined') return
    const reduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
    if (reduced) {
      document.querySelectorAll('.reveal-section').forEach((el) => el.classList.add('is-visible'))
      return
    }

    // 1. Section entrance reveals via IntersectionObserver (graceful fallback if unavailable)
    const sections = Array.from(document.querySelectorAll('main section.card, main section.download-card'))
    let observer: IntersectionObserver | null = null
    if (typeof IntersectionObserver !== 'undefined') {
      sections.forEach((sec) => {
        const rect = sec.getBoundingClientRect()
        if (rect.top < window.innerHeight * 0.95) {
          sec.classList.add('reveal-section', 'is-visible')
        } else {
          sec.classList.add('reveal-section')
        }
      })
      observer = new IntersectionObserver(
        (entries) => {
          for (const entry of entries) {
            if (entry.isIntersecting) {
              entry.target.classList.add('is-visible')
              observer?.unobserve(entry.target)
            }
          }
        },
        { threshold: 0.06, rootMargin: '0px 0px -30px 0px' }
      )
      sections.forEach((sec) => {
        if (!sec.classList.contains('is-visible')) {
          observer?.observe(sec)
        }
      })
    } else {
      sections.forEach((sec) => sec.classList.add('is-visible'))
    }

    // 2. Pointer-following spotlight & subtle tilt (desktop hover devices only)
    const canHover = window.matchMedia?.('(hover: hover) and (pointer: fine)').matches
    if (!canHover) {
      return () => {
        observer?.disconnect()
      }
    }

    let rafId: number | null = null
    let pendingTarget: HTMLElement | null = null
    let pendingX = 0
    let pendingY = 0
    let activeCard: HTMLElement | null = null

    const headerEl = document.querySelector('.app-header') as HTMLElement | null

    const flushFrame = () => {
      rafId = null
      if (!pendingTarget) return
      const rect = pendingTarget.getBoundingClientRect()
      if (rect.width === 0 || rect.height === 0) return

      const x = pendingX - rect.left
      const y = pendingY - rect.top
      const pctX = Math.max(0, Math.min(100, (x / rect.width) * 100))
      const pctY = Math.max(0, Math.min(100, (y / rect.height) * 100))

      if (pendingTarget.classList.contains('app-header')) {
        pendingTarget.style.setProperty('--mx', `${pctX.toFixed(1)}%`)
        pendingTarget.style.setProperty('--my', `${pctY.toFixed(1)}%`)
      } else {
        pendingTarget.style.setProperty('--spot-x', `${pctX.toFixed(1)}%`)
        pendingTarget.style.setProperty('--spot-y', `${pctY.toFixed(1)}%`)
        const tiltY = ((pctX - 50) / 50) * 1.8
        const tiltX = -((pctY - 50) / 50) * 1.4
        pendingTarget.style.setProperty('--tilt-x', `${tiltX.toFixed(2)}deg`)
        pendingTarget.style.setProperty('--tilt-y', `${tiltY.toFixed(2)}deg`)
      }
    }

    const scheduleUpdate = (el: HTMLElement, clientX: number, clientY: number) => {
      pendingTarget = el
      pendingX = clientX
      pendingY = clientY
      if (rafId === null) {
        rafId = window.requestAnimationFrame(flushFrame)
      }
    }

    const onPointerMove = (e: PointerEvent) => {
      const target = e.target as HTMLElement | null
      const card = target?.closest('.card-interactive') as HTMLElement | null
      if (card) {
        activeCard = card
        scheduleUpdate(card, e.clientX, e.clientY)
        return
      }
      if (activeCard) {
        activeCard.style.setProperty('--tilt-x', '0deg')
        activeCard.style.setProperty('--tilt-y', '0deg')
        activeCard = null
      }
      if (headerEl && target?.closest('.app-header')) {
        scheduleUpdate(headerEl, e.clientX, e.clientY)
      }
    }

    const onPointerLeave = () => {
      if (activeCard) {
        activeCard.style.setProperty('--tilt-x', '0deg')
        activeCard.style.setProperty('--tilt-y', '0deg')
        activeCard = null
      }
    }

    document.addEventListener('pointermove', onPointerMove, { passive: true })
    document.addEventListener('pointerleave', onPointerLeave)

    return () => {
      observer?.disconnect()
      document.removeEventListener('pointermove', onPointerMove)
      document.removeEventListener('pointerleave', onPointerLeave)
      if (rafId !== null) {
        window.cancelAnimationFrame(rafId)
      }
    }
  }, [triggerKey])
}
