import * as THREE from 'three'
const RED = 0xd93a2e, WHITE = 0xf1efea, GREY = 0x4a4a4a
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, flatShading: true, roughness: 0.6, ...o })

export function makeProduct(proto, wear = 0) {
  const g = new THREE.Group(), color = new THREE.Color(proto.couleur || RED).lerp(new THREE.Color(0x2a2118), wear)
  const m = mat(color)
  if (proto.forme === 'cylindre') {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.65, 1.8, 8), m); const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.88, 0.88, 0.15, 8), mat(WHITE))
    lid.position.y = 1; g.add(b, lid)
  } else if (proto.forme === 'telephone') {
    const b = new THREE.Mesh(new THREE.BoxGeometry(1, 1.9, 0.12), m), sc = new THREE.Mesh(new THREE.BoxGeometry(0.85, 1.7, 0.02), mat(0x0b0b0b)); sc.position.z = 0.07; g.add(b, sc)
  } else g.add(new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), m))
  return g
}

export function buildMarche(root, d, t) {
  const n = d.clients, buy = Math.round(n * d.proba_achat * t), hes = Math.round(n * 0.25 * t)
  const cols = 6
  for (let i = 0; i < n; i++) {
    const c = i < buy ? RED : i < buy + hes ? WHITE : GREY
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.3, 8, 6), mat(c)); s.position.set((i % cols - cols / 2) * 0.9, 0.3, Math.floor(i / cols) * 0.9 - 2); root.add(s)
  }
  for (let i = 0; i < d.concurrents; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.9, 1.2, 0.9), mat(0x1c1c1c)); b.position.set(4 + i * 1.3, 0.6, 0); root.add(b) }
  const p = makeProduct({ forme: 'cylindre', couleur: '#D93A2E' }); p.scale.setScalar(0.6); p.position.set(-4.5, 0.9, 0); root.add(p)
  return { buy, hes, pass: n - buy - hes }
}
export const buildPrototype = (root, d) => { const p = makeProduct(d); p.position.y = 1; root.add(p) }
export function buildUtilisation(root, proto, d, t) {
  const p = makeProduct(proto, d.usure_finale * t); p.position.y = 1; root.add(p)
  const pulses = Math.min(d.usage_semaine, 7)
  for (let i = 0; i < pulses; i++) { const a = (i / pulses) * Math.PI * 2, o = new THREE.Mesh(new THREE.SphereGeometry(0.12, 6, 4), mat(i / pulses < t ? RED : GREY)); o.position.set(Math.cos(a) * 1.6, 0.3, Math.sin(a) * 1.6); root.add(o) }
}
