/** What each place is called, the paint on its walls, and what there is to see. */
import type { Manifest } from './assets'
import type { Surface } from './bank'

export interface Place { paint: string; note: string }
export const PLACES: Record<string, Place> = {
  yard: { paint: '#5f7a3c', note: 'The path from the road, under the trees' }, front: { paint: '#d2e3e6', note: 'The front of the house and the kitchen door' },
  kitchen: { paint: '#9fd3bf', note: 'Gas stove by the window, water pots, a small shrine on the lowest shelf' }, corridor: { paint: '#74b8ae', note: 'The narrow passage from the shed to the hall' },
  shed: { paint: '#b9ab8e', note: 'Tin roof, washing and firewood, open to the garden' }, hall: { paint: '#66b4b6', note: 'The middle of the house, with firewood kept up in the loft' },
  tq: { paint: '#86cad1', note: 'A desk, scattered papers and a tube light that still works' }, purple: { paint: '#5a4378', note: 'Behind the turquoise room, under a tin roof' },
  store: { paint: '#d79ab6', note: 'Clay tiles on bamboo, with sun coming through the gaps' }, cream: { paint: '#e3dfcb', note: 'A writing table and shirts on their hooks' },
  bedroom: { paint: '#86c4bd', note: 'The bed under the fan, a round clock, a curtained door to the porch' }, porch: { paint: '#c9c3b4', note: 'Side door, and the iron stairs up to the roof' },
  roof: { paint: '#a39c8e', note: 'The flat roof, with a view over the garden' }, lane: { paint: '#a9906c', note: 'The stone lane between the house and the annex' }, garage: { paint: '#e9b23a', note: 'Behind the yellow iron doors' },
  annexA: { paint: '#d99a62', note: 'First room of the building next door' }, annexB: { paint: '#e2c9a6', note: 'Middle room, almost empty' }, annexC: { paint: '#e2e0da', note: 'Back room, with baskets and sacks' },
  garden: { paint: '#48622f', note: 'Trees and fallen leaves beside the shed' }, far: { paint: '#8c8476', note: 'The road in front of the house' },
}

/** first room whose box holds the point */
export function roomAt(man: Manifest, x: number, y: number, z: number): string {
  const R = man.meta.rooms ?? {}; for (const k of man.meta.order ?? []) { const r = R[k]; if (r && x > r.lo[0] && x < r.hi[0] && y > r.lo[1] && y < r.hi[1] && z > r.lo[2] && z < r.hi[2]) return k } return 'yard'
}

export function surfaceAt(man: Manifest, room: string, x: number, y: number, z: number): Surface {
  if (room === 'roof') return x < -3.95 || (y > 3.95 && x < 3.05) ? 'sheet' : x > 3.05 && y > 3.95 ? 'clay' : 'cement'
  if (room === 'yard' && x > -3.5 && z > -.12) return 'stone'
  return (man.meta.rooms?.[room]?.surface as Surface | undefined) ?? 'dirt'
}
