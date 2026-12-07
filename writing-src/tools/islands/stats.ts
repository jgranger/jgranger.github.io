// Stands in for momoProto's use-ask-product-stats.ts. The article shows one fixed snapshot
// (figures-snapshot.json), never live momoGood data, so nothing here fetches.
import snapshot from '../../asking-around/graphics/figures-snapshot.json'

const figures = snapshot.page as any
const state = { figures, live: false, settled: true }
export const SNAPSHOT_FIGURES = figures
export type AskProductStats = typeof state
export function useAskProductStats() {
  return state
}
export function figuresNote(_: AskProductStats): string {
  const day = new Date(`${figures.asOf.slice(0, 10)}T12:00:00Z`).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric', timeZone: 'UTC' })
  return `Production figures as of ${day}.`
}
