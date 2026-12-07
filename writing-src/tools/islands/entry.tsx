// Mounts momoProto's Ask Product components into the article, each in its own shadow root so
// momoProto's Tailwind reset and theme can't touch the article's type, and the article's can't
// touch them. The theme inside is the book's palette (theme.css), over momoProto's dark theme.
import { createRoot } from 'react-dom/client'
import type { ReactNode } from 'react'
import css from './islands.css?inline'
import { HeroFilm } from '@/components/ask-product-guide/hero-film'
import { LearningFlywheel } from '@/components/ask-product-guide/learning-flywheel'
import { AnswerPath } from '@/components/ask-product-guide/how-path'
import { AnswerReplies } from '@/components/ask-product-guide/answer-card-replies'
import { ScoringExample } from '@/components/ask-product-guide/grading-example'
import { OutcomeBar } from '@/components/ask-product-guide/grading-outcomes'
import { AskProductNumbers } from '@/components/ask-product-guide/numbers'
import { AskProductKnowledgeMap } from '@/components/ask-product-guide/knowledge-map'

const ISLANDS: Record<string, () => ReactNode> = {
  'slack-film': () => <HeroFilm />,
  'the-learning-flywheel': () => <LearningFlywheel />,
  'the-answer-path': () => <AnswerPath />,
  'how-the-team-answers-back': () => <AnswerReplies />,
  'how-a-corrected-answer-is-scored': () => <ScoringExample />,
  'outcomes-bar': () => <OutcomeBar />,
  'how-it-performs': () => <AskProductNumbers />,
  'where-the-answer-lived': () => <AskProductKnowledgeMap />,
}

// @property rules only register at document level, and Tailwind v4 relies on them for its
// --tw-* defaults, so they are copied out of the shadow CSS into the page head.
function lift(text: string): string {
  const out: string[] = []
  const re = /@property[^{]+\{[^}]*\}/g
  for (let m = re.exec(text); m; m = re.exec(text)) out.push(m[0])
  return out.join('\n')
}
const lifted = document.createElement('style')
lifted.textContent = lift(String(css))
document.head.append(lifted)

for (const host of document.querySelectorAll<HTMLElement>('[data-island]')) {
  const make = ISLANDS[host.dataset.island!]
  if (!make) continue
  const shadow = host.attachShadow({ mode: 'open' })
  const style = document.createElement('style')
  style.textContent = css
  const root = document.createElement('div')
  root.className = `dark book island-${host.dataset.island}`
  shadow.append(style, root)
  host.querySelector('noscript')?.remove()
  createRoot(root).render(make())
}
