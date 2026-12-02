import { mock } from '../mocks'
const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false'
const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

async function http(method, path, body) {
  let res
  try {
    res = await fetch(BASE + path, { method, headers: { 'Content-Type': 'application/json' }, body: body ? JSON.stringify(body) : undefined })
  } catch { throw { code: 'RESEAU', message: 'Impossible de joindre le serveur. Vérifiez votre connexion.' } }
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw data.erreur || { code: 'ERREUR_SERVEUR', message: 'Une erreur est survenue. Réessayez.' }
  return data
}
const call = (method, path, body, m) => USE_MOCK ? m(body) : http(method, path, body)

export const api = {
  profiles: () => call('GET', '/api/profiles', null, mock.profiles),
  profile: (d) => call('GET', `/api/profiles/${d}`, null, () => mock.profile(d)),
  analyze: (b) => call('POST', '/api/analyze', b, mock.analyze),
  originality: (b) => call('POST', '/api/originality', b, mock.originality),
  variants: (b) => call('POST', '/api/variants', b, mock.variants),
  patchVariant: (id, b) => call('PATCH', `/api/variants/${id}`, b, () => mock.patchVariant(id, b)),
  population: (b) => call('POST', '/api/population', b, mock.population),
  preuves: (b) => call('POST', '/api/preuves', b, mock.preuves),
  retirerPreuves: (pid) => call('DELETE', `/api/projets/${pid}/preuves`, null, mock.retirerPreuves),
  dossier: (pid, sid) => call('GET', `/api/projets/${pid}/dossier?simulation_id=${sid}`, null, () => mock.dossier(sid)),
  preview: (b) => call('POST', '/api/preview', b, mock.preview),
  simulate: (b) => call('POST', '/api/simulate', b, mock.simulate),
  simulation: (id) => call('GET', `/api/simulations/${id}`, null, () => mock.simulation(id)),
  resultat: (id) => call('GET', `/api/simulations/${id}/resultat`, null, () => mock.resultat(id))
}
export const errMsg = (e) => e?.message || 'Une erreur est survenue.'
