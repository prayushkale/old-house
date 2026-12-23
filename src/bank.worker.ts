/** Makes the sounds beside the picture, so that no first footstep or closing gate ever holds it up. */
import { make, type Order } from './bank'

onmessage = (e: MessageEvent<Order[]>) => { for (const o of e.data) { const d = make(o); postMessage({ key: o.key, i: o.i, d }, { transfer: [d.buffer] }) } close() }
