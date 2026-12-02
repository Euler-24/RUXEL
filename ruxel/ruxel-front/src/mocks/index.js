import { pointsSolutions, pointsFonctionnalite, pointsDifferenciation, MAX_SOLUTIONS, MAX_DIFF } from '../config/baremes'
const wait = (ms = 500) => new Promise((r) => setTimeout(r, ms))
const clamp = (v, a, b) => Math.max(a, Math.min(b, v))
const verdictOf = (s) => (s >= 65 ? 'go' : s >= 40 ? 'pivot' : 'stop')
const F = (n) => Math.round(n).toLocaleString('fr-FR') + ' F'
const MARCHE = 300 // population fictive : clients potentiels

const PROFIL = {
  domaine: 'produit_physique', nom: 'Produit physique',
  parametres: [
    { id: 'qualite', nom: 'Qualité du matériel du produit', unite: '/100', champ: 'niveaux', defaut: 75 },
    { id: 'prix', nom: 'Prix de vente', unite: 'F', champ: 'prix_marge', marge_defaut: 80000, defaut: 150000 },
    { id: 'quantite', nom: 'Nombre de produits réalisés', unite: '', champ: 'curseur', min: 10, max: 500, defaut: 100 },
    { id: 'marketing', nom: 'Budget marketing', unite: 'F', champ: 'curseur', min: 0, max: 1000000, defaut: 200000 }
  ],
  clients_types: [
    { id: 'mairie', nom: 'Mairie', sensibilite_prix: 60, exigence: 70, usage_semaine: 7 },
    { id: 'collecte', nom: 'Entreprise de collecte', sensibilite_prix: 50, exigence: 60, usage_semaine: 6 },
    { id: 'universite', nom: 'Université', sensibilite_prix: 70, exigence: 40, usage_semaine: 5 }
  ]
}
let VARIANTES = [
  { id: 'A', nom: 'Standard', cout_conception: 300000, cout_unitaire: 70000, confiance: 'moyenne', composants: ['Plastique recyclé', 'Capteur ultrason'] },
  { id: 'B', nom: 'Connectée', cout_conception: 600000, cout_unitaire: 95000, confiance: 'basse', composants: ['Plastique recyclé', 'Capteur ultrason', 'Module GSM'] },
  { id: 'C', nom: 'Économique', cout_conception: 150000, cout_unitaire: 45000, confiance: 'haute', composants: ['Métal', 'Capteur simple'] }
]
let sims = {}, POP = null, TERRAIN = null
const norm = (k) => String(k).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '')
function lireFichier(nom, txt) {
  txt = txt.replace(/^\uFEFF/, '').trim()
  if (!txt) throw { code: 'POPULATION_INVALIDE', message: 'Le fichier est vide.' }
  let rows
  try {
    if (/\.json$/i.test(nom) || '[{'.includes(txt[0])) { const d = JSON.parse(txt); rows = Array.isArray(d) ? d : d.clients || d.population }
    else { const L = txt.split(/\r?\n/).filter(Boolean), sep = L[0].includes(';') ? ';' : ',', cols = L[0].split(sep).map((c) => c.trim()); rows = L.slice(1).map((l) => Object.fromEntries(l.split(sep).map((v, i) => [cols[i], v.trim()]))) }
  } catch { rows = null }
  if (!Array.isArray(rows) || !rows.length || typeof rows[0] !== 'object') throw { code: 'POPULATION_INVALIDE', message: 'Fichier illisible : envoyez un JSON (liste de clients) ou un CSV avec une ligne d’en-tête.' }
  return rows.map((r) => Object.fromEntries(Object.entries(r).map(([k, v]) => [norm(k), v])))
}

// Modèle de simulation du mock (le vrai moteur est côté backend)
function calc(b) {
  const P = b.parametres || {}, ctx = b.contexte_idee || { score_nouveaute: 50, nb_solutions: 0, budget: 2e6 }
  const v = VARIANTES.find((x) => x.id === b.variante_id) || VARIANTES[0], cu = b.cout_unitaire ?? v.cout_unitaire
  const p0 = { prix: cu + 80000, qualite: 75, quantite: 100, marketing: 200000, ...P }
  const types = b.population_id && POP?.id === b.population_id ? POP.clients_types : PROFIL.clients_types
  const c = types.find((x) => x.id === b.client_type?.id) || types[0]
  const fPrix = Math.exp(-(0.5 + c.sensibilite_prix / 50) * (p0.prix / 150000 - 1))
  const fQual = 1 / (1 + Math.exp(-6 * (p0.qualite / 100 - c.exigence / 100 + 0.15)))
  const fInnov = 0.7 + 0.6 * (ctx.score_nouveaute / 100), fConc = 1 - 0.12 * Math.min(4, ctx.nb_solutions)
  const fMkt = 0.8 + 0.6 * Math.sqrt(clamp(p0.marketing / 1e6, 0, 1))
  const p = clamp(0.5 * fPrix * fQual * fInnov * fConc * fMkt, 0, 0.95)
  const demande = Math.round(MARCHE * p), ventes = Math.min(demande, Math.round(p0.quantite))
  const ca = ventes * p0.prix, cout = v.cout_conception + p0.marketing + p0.quantite * cu, benefice = ca - cout, roi = benefice / cout
  let cumul = -cout, pm = null
  for (let m = 1; m <= 12; m++) { cumul += ca * ((1 - Math.exp(-m / 3)) - (1 - Math.exp(-(m - 1) / 3))) / (1 - Math.exp(-4)); if (cumul >= 0 && !pm) pm = m }
  const budgetS = cout <= ctx.budget ? 100 : clamp((100 * ctx.budget) / cout, 0, 100)
  let score = Math.round(0.4 * clamp(40 + roi * 60, 0, 100) + 0.3 * clamp(p * 250, 0, 100) + 0.2 * budgetS + 0.1 * ctx.score_nouveaute)
  if (cout > ctx.budget) score = Math.min(score, 64)
  score = clamp(score, 0, 100)
  return { p, demande, ventes, ca, cout, benefice, roi, pm, score, verdict: verdictOf(score), depasse: cout > ctx.budget, p0, cu, v, c, ctx }
}

const OUI = ['1', 'oui', 'vrai', 'true', 'o', 'yes', 'y'], NON = ['0', 'non', 'faux', 'false', 'n', 'no']
const bool = (v) => { const s = String(v ?? '').trim().toLowerCase(); return OUI.includes(s) ? true : NON.includes(s) ? false : null }
const dateOf = (v) => { const s = String(v ?? '').trim(); let m = s.match(/^(\d{4})-(\d{2})-(\d{2})$/); if (m) return s; m = s.match(/^(\d{2})\/(\d{2})\/(\d{4})$/); return m ? `${m[3]}-${m[2]}-${m[1]}` : null }
const moy = (xs) => (xs.length ? +(xs.reduce((a, x) => a + x, 0) / xs.length).toFixed(1) : null)
const pct = (o, n) => (n ? +((100 * o) / n).toFixed(1) : null)
const nombre = (v) => { const x = parseFloat(String(v ?? '').replace(',', '.')); return isNaN(x) ? null : x }
function agregerTerrain(nom, txt, exemple) {   // même logique que services/terrain_service.py
  const brut = lireFichier(nom, txt)
  if (!('date' in brut[0]) || !('type' in brut[0])) throw { code: 'PREUVES_INVALIDES', message: 'Colonnes obligatoires : « date » et « type ».' }
  const ALIAS = { essais: 'essai', enquetes: 'enquete', precommandes: 'precommande', pre_commande: 'precommande', ventes: 'vente' }, err = [], rows = []
  brut.forEach((r, i) => {
    const k = norm(r.type || ''), type = ALIAS[k] || k, d = dateOf(r.date), sat = nombre(r.satisfaction), mt = nombre(r.montant_f ?? r.montant), q = nombre(r.quantite)
    if (!['essai', 'enquete', 'precommande', 'vente'].includes(type)) err.push(`ligne ${i + 2} : type « ${r.type} » inconnu`)
    else if (!d) err.push(`ligne ${i + 2} : date illisible`)
    else if (sat != null && (sat < 0 || sat > 100)) err.push(`ligne ${i + 2} : satisfaction hors 0-100`)
    else rows.push({ date: d, type, segment: String(r.segment || 'Non précisé').trim() || 'Non précisé', reussite: bool(r.reussite), satisfaction: sat, intention: bool(r.intention_achat), quantite: q, montant: mt })
  })
  if (err.length) throw { code: 'PREUVES_INVALIDES', message: 'Fichier refusé. ' + err.slice(0, 3).join(' ; ') }
  const de = (t) => rows.filter((r) => r.type === t), essais = de('essai'), enq = de('enquete'), pre = de('precommande'), ven = de('vente')
  const ok = essais.filter((r) => r.reussite != null).map((r) => r.reussite), ints = enq.filter((r) => r.intention != null).map((r) => r.intention)
  const sats = [...essais, ...enq].filter((r) => r.satisfaction != null).map((r) => r.satisfaction), somme = (L, k) => L.reduce((a, r) => a + (r[k] || 0), 0)
  const mois = [...new Set(rows.map((r) => r.date.slice(0, 7)))].sort(); let cumul = 0
  const par_mois = mois.map((m) => { const s = rows.filter((r) => r.date.startsWith(m)), p = s.filter((r) => r.type === 'precommande').length; cumul += p
    return { mois: m, essais: s.filter((r) => r.type === 'essai').length, enquetes: s.filter((r) => r.type === 'enquete').length, precommandes: p, ventes: s.filter((r) => r.type === 'vente').length, precommandes_cumul: cumul } })
  const par_segment = [...new Set(rows.map((r) => r.segment))].sort().map((seg) => {
    const s = rows.filter((r) => r.segment === seg), e = s.filter((r) => r.type === 'essai' && r.reussite != null).map((r) => r.reussite), i = s.filter((r) => r.type === 'enquete' && r.intention != null).map((r) => r.intention)
    return { segment: seg, n: s.length, essais: s.filter((r) => r.type === 'essai').length, reussite_pct: pct(e.filter(Boolean).length, e.length), satisfaction_moy: moy(s.filter((r) => r.satisfaction != null).map((r) => r.satisfaction)),
      enquetes: s.filter((r) => r.type === 'enquete').length, intention_pct: pct(i.filter(Boolean).length, i.length), precommandes: s.filter((r) => r.type === 'precommande').length } })
  const n = rows.length, avert = [], qte = somme([...pre, ...ven], 'quantite'), dates = rows.map((r) => r.date).sort()
  if (n < 30) avert.push('Moins de 30 observations : ces preuves sont peu significatives.')
  if (mois.length < 2) avert.push('Observations sur moins de deux mois : l’évolution n’est pas mesurable.')
  if (!essais.length) avert.push('Aucun essai du prototype dans le fichier.')
  return { source: exemple ? 'exemple' : 'fournie', exemple, nom, n, periode: { debut: dates[0], fin: dates[n - 1] },
    essais: { n: essais.length, reussis: ok.filter(Boolean).length, reussite_pct: pct(ok.filter(Boolean).length, ok.length) }, satisfaction_moy: moy(sats), satisfaction_n: sats.length,
    enquete: { n: enq.length, intention_oui: ints.filter(Boolean).length, intention_pct: pct(ints.filter(Boolean).length, ints.length) },
    precommandes: { n: pre.length, quantite: Math.round(somme(pre, 'quantite')), montant_total: Math.round(somme(pre, 'montant')) }, ventes: { n: ven.length, quantite: Math.round(somme(ven, 'quantite')), montant_total: Math.round(somme(ven, 'montant')) },
    prix_moyen: qte ? Math.round(somme([...pre, ...ven], 'montant') / qte) : null, par_mois, par_segment, confiance: n < 30 ? 'basse' : n < 100 ? 'moyenne' : 'haute', avertissements: avert }
}
const ligne = (indicateur, unite, simule, observe) => {
  if (simule == null || observe == null) return { indicateur, unite, simule, observe, ecart_pct: null, lecture: 'Pas de donnée terrain' }
  const e = simule ? +(((observe - simule) / simule) * 100).toFixed(1) : null, a = e == null ? 999 : Math.abs(e)
  return { indicateur, unite, simule, observe, ecart_pct: e, lecture: a <= 15 ? 'Cohérent' : a <= 30 ? 'Écart modéré' : 'Écart important' }
}

export const mock = {
  profiles: async () => { await wait(200); return { profils: [{ domaine: 'produit_physique', nom: 'Produit physique' }, { domaine: 'application', nom: 'Application' }, { domaine: 'general', nom: 'Général' }] } },
  profile: async () => { await wait(300); return PROFIL },
  analyze: async (b) => {
    await wait(900)
    if (!b.description || b.description.length < 20) throw { code: 'DESCRIPTION_TROP_COURTE', message: 'Décrivez votre idée en 20 caractères au moins.' }
    const app = /app|livraison|plateforme|mobile/i.test(b.description)
    return { projet_id: 'p_01', domaine: app ? 'application' : 'produit_physique', confiance_domaine: 'moyenne',
      categorie: app ? 'Application mobile' : 'Objet connecté', cible_probable: ['Mairies', 'Universités'], contexte: b.pays }
  },
  originality: async () => {
    await wait(800)
    const fonctionnalites = [
      { nom: 'Alerte automatique à la mairie quand la poubelle est pleine', statut: 'nouvelle', importance: 'importante', niveau: 0.6 },
      { nom: 'Tableau de bord des tournées de collecte', statut: 'nouvelle', importance: 'moins_importante', niveau: 0.5 },
      { nom: 'Compactage des déchets à l’énergie solaire', statut: 'existante', niveau: 0.5 }
    ].map((f) => ({ ...f, points: pointsFonctionnalite(f) }))
    const liste = [{ nom: 'Poubelles solaires urbaines', note: 'Compactage solaire, sans alerte de remplissage' }, { nom: 'Bacs connectés importés', note: 'Très chers pour le marché local' }]
    const pS = pointsSolutions(liste.length), pD = pointsDifferenciation(fonctionnalites)
    return { score_nouveaute: pS + pD,
      solutions_identiques: { nombre: liste.length, points: pS, max: MAX_SOLUTIONS, liste },
      differenciation: { points: pD, max: MAX_DIFF, fonctionnalites },
      conseil: 'Protégez votre idée auprès de l’OAPI avant de publier.' }
  },
  variants: async () => { await wait(800); return { variantes: VARIANTES } },
  patchVariant: async (id, b) => { await wait(300); VARIANTES = VARIANTES.map((v) => (v.id === id ? { ...v, ...b } : v)); return VARIANTES.find((v) => v.id === id) },
  population: async (b) => {
    await wait(400)
    const rows = lireFichier(b.nom_fichier || '', b.contenu), COLS = ['sensibilite_prix', 'exigence', 'usage_semaine'], g = {}
    rows.forEach((r) => (g[String(r.segment || 'Tous les clients')] ||= []).push(r))
    const avert = [], types = Object.entries(g).map(([nom, L], i) => {
      const t = { id: norm(nom) || 'segment_' + (i + 1), nom, n: L.length }
      COLS.forEach((c) => { const v = L.map((r) => parseFloat(String(r[c]).replace(',', '.'))).filter((x) => !isNaN(x)); t[c] = v.length ? +(v.reduce((a, x) => a + x, 0) / v.length).toFixed(1) : 50 })
      return t })
    COLS.forEach((c) => { if (!rows.some((r) => !isNaN(parseFloat(r[c])))) avert.push(`Colonne « ${c} » absente ou vide : valeur par défaut utilisée.`) })
    const petit = types.filter((t) => t.n < 30); if (petit.length) avert.push(`Moins de 30 clients dans : ${petit.map((t) => t.nom).join(', ')}. Les moyennes sont peu fiables.`)
    POP = { id: 'pop_' + Date.now(), source: 'fournie', nom: b.nom_fichier, n: rows.length, colonnes: Object.keys(rows[0]), segments: types.length, confiance: petit.length ? 'basse' : 'moyenne', avertissements: avert, clients_types: types }
    return POP
  },
  preuves: async (b) => { await wait(400); TERRAIN = agregerTerrain(b.nom_fichier || '', b.contenu, !!b.exemple); return TERRAIN },
  retirerPreuves: async () => { TERRAIN = null; return { ok: true } },
  dossier: async (sid) => {
    await wait(400)
    const res = await mock.resultat(sid), req = sims[sid]?.req || {}, o = await mock.originality(), c = calc(req), t = TERRAIN
    const pop = req.population_id && POP?.id === req.population_id ? POP : null
    const avert = ['Les résultats simulés sont des estimations issues d’hypothèses : ils ne garantissent aucun résultat réel.',
      pop ? `Clients issus des données fournies (${pop.n} clients), confiance ${pop.confiance}.` : 'Les clients sont simulés (base fictive) : confiance basse.']
    if (!t) avert.push('Aucune preuve terrain n’a été importée : cette page ne contient que des simulations.')
    else { if (t.exemple) avert.unshift('DONNÉES D’EXEMPLE FICTIVES : ne pas les présenter comme des preuves réelles.'); avert.push(...t.avertissements) }
    return { genere_le: new Date().toISOString().slice(0, 10), projet: { id: 'p_01', domaine: 'produit_physique' }, variante: c.v, parametres: c.p0,
      simulation: res, innovation: o, population: { source: pop ? 'fournie' : 'fictive', n: pop ? pop.n : MARCHE, confiance: pop ? pop.confiance : 'basse' }, terrain: t,
      comparaison: [ligne('Satisfaction', '/100', res.scene.utilisation.satisfaction, t?.satisfaction_moy ?? null), ligne('Intention d’achat', '%', +(res.scene.marche.proba_achat * 100).toFixed(1), t?.enquete.intention_pct ?? null),
        ligne('Prix moyen payé', 'F', res.ventes ? Math.round(res.chiffre_affaires / res.ventes) : null, t?.prix_moyen ?? null)], avertissements: avert }
  },
  preview: async (b) => { await wait(150); const r = calc(b); return { score: r.score, verdict: r.verdict, benefice: Math.round(r.benefice) } },
  simulate: async (b) => { await wait(300); const id = 's_' + Date.now(); sims[id] = { t0: Date.now(), req: b }; return { simulation_id: id } },
  simulation: async (id) => {
    await wait(100)
    const p = clamp(Math.round(((Date.now() - (sims[id]?.t0 || Date.now())) / 6000) * 100), 0, 100)
    const E = ['Clients types créés', 'Demande calculée', 'Ventes simulées', 'Coûts et point mort', 'Usage et usure', 'Score et verdict']
    return { statut: p >= 100 ? 'termine' : 'en_cours', progression: p, clients_simules: Math.round(p * 18), achats: Math.round(p * 4.6),
      etapes: E.map((nom, i) => ({ nom, fait: p >= ((i + 1) / E.length) * 100 })) }
  },
  resultat: async (id) => {
    await wait(300)
    const req = sims[id]?.req || {}, r = calc(req), s = r.score, v = r.verdict
    const par = (req.population_id && POP?.id === req.population_id ? POP.clients_types : PROFIL.clients_types).map((c) => ({ id: c.id, nom: c.nom, score: calc({ ...req, client_type: { id: c.id } }).score }))
    const essais = [['Prix −20 %', { prix: r.p0.prix * 0.8 }], ['Marketing +50 %', { marketing: Math.min(1e6, r.p0.marketing * 1.5) }], ['Production −50 %', { quantite: Math.max(10, r.p0.quantite / 2) }]]
    const pistes = essais.map(([changement, d]) => ({ changement, score: calc({ ...req, parametres: { ...r.p0, ...d } }).score })).filter((x) => x.score > s).sort((a, b) => b.score - a.score)
    const raisons = []
    if (r.depasse) raisons.push('Le coût total dépasse le budget')
    if (r.roi < 0) raisons.push('Les revenus ne couvrent pas les coûts')
    if (r.demande < r.p0.quantite * 0.7) raisons.push('Beaucoup de produits resteraient invendus')
    if (v === 'go') raisons.push(`Projet rentable (retour de ${Math.round(r.roi * 100)} %)`, 'Demande solide à ce prix')
    const pop = req.population_id && POP?.id === req.population_id ? POP : null, conf = pop ? pop.confiance : 'basse'
    return { score: s, verdict: v, raisons: raisons.slice(0, 3).length ? raisons.slice(0, 3) : ['Résultat intermédiaire : plusieurs indicateurs à améliorer'],
      demande: r.demande, produits: Math.round(r.p0.quantite), ventes: r.ventes, chiffre_affaires: Math.round(r.ca), cout_total: Math.round(r.cout),
      point_mort_mois: r.pm, roi: +r.roi.toFixed(2), par_client_type: par,
      risques: ['Coûts estimés à confirmer avec des devis', 'Population de clients simulée', ...(r.ctx.nb_solutions >= 2 ? ['Plusieurs solutions déjà vendues'] : [])],
      hypotheses: [{ nom: 'Prix de vente', valeur: F(r.p0.prix), confiance: 'moyenne' }, { nom: `Coût unitaire (variante ${r.v.id})`, valeur: F(r.cu), confiance: r.v.confiance },
        { nom: 'Qualité du matériel', valeur: `${Math.round(r.p0.qualite)} / 100`, confiance: 'moyenne' }, { nom: 'Comportement des clients', valeur: pop ? `Données fournies (${pop.n} clients)` : 'Base fictive (modèle)', confiance: conf }],
      pistes, innovation: r.ctx.score_nouveaute, confiance_population: conf,
      scene: { marche: { proba_achat: +r.p.toFixed(2), clients: 30, concurrents: Math.min(4, r.ctx.nb_solutions), mois: 6 },
        prototype: { forme: 'cylindre', composant: r.v.composants[0], couleur: '#D93A2E' },
        utilisation: { semaines: 26, usage_semaine: r.c.usage_semaine, usure_finale: +clamp(0.9 - r.p0.qualite / 130, 0.1, 0.9).toFixed(2), satisfaction: clamp(Math.round(r.p0.qualite), 0, 100) } } }
  }
}
