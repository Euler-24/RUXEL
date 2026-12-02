// Barèmes du cahier Ruxel. Tout se règle ici : l'affichage et les mocks lisent ce fichier.

// ── Score d'innovation (total 100) ──
export const MAX_SOLUTIONS = 40
export const MAX_DIFF = 60
export const SOLUTIONS = [
  { nb: '0', pts: 40, txt: 'Aucune solution existante' },
  { nb: '1', pts: 25, txt: '1 solution existe déjà' },
  { nb: '2', pts: 15, txt: '2 solutions existent déjà' },
  { nb: '3', pts: 5, txt: '3 solutions existent déjà' },
  { nb: '4 et +', pts: 0, txt: '4 solutions ou plus' }
]
export const pointsSolutions = (n) => (n >= 4 ? 0 : [40, 25, 15, 5][Math.max(0, n)])

// Bandes de points par type de fonctionnalité (à confirmer : voir remarques du cahier)
export const FONCTIONNALITES = {
  existante: { min: 0, max: 7, txt: 'Déjà présente chez les concurrents' },
  nouvelle_importante: { min: 40, max: 60, txt: 'Nouvelle, besoin important' },
  nouvelle_moyenne: { min: 20, max: 40, txt: 'Nouvelle, besoin moins important' },
  nouvelle_faible: { min: 0, max: 10, txt: 'Nouvelle, besoin pas important' }
}
export const cleFonctionnalite = (f) =>
  f.statut === 'existante' ? 'existante' : ({ importante: 'nouvelle_importante', moins_importante: 'nouvelle_moyenne' })[f.importance] || 'nouvelle_faible'
export const bandeFonctionnalite = (f) => FONCTIONNALITES[cleFonctionnalite(f)]
// Position dans la bande : "niveau" (0 à 1) fixé par l'analyse. Valeur 0,5 si absente.
export const pointsFonctionnalite = (f) => { const b = bandeFonctionnalite(f); return Math.round(b.min + (f.niveau ?? 0.5) * (b.max - b.min)) }
// Hypothèse : la différenciation retient la meilleure fonctionnalité de l'idée (plafond 60).
export const pointsDifferenciation = (fs) => Math.min(MAX_DIFF, Math.max(0, ...fs.map(pointsFonctionnalite)))
export const IMPORTANCE = { importante: 'Importante', moins_importante: 'Moins importante', pas_importante: 'Pas importante' }

// ── Qualité du matériel (score) ──
// Le cahier indique « Basse : moins de 40 » mais rien entre 40 et 65 : on prend 0–65 en attendant confirmation.
export const QUALITE = [
  { id: 'basse', nom: 'Basse', min: 0, max: 65, defaut: 50 },
  { id: 'moyenne', nom: 'Moyenne', min: 65, max: 85, defaut: 75 },
  { id: 'tres_bonne', nom: 'Très bonne', min: 85, max: 100, defaut: 92 }
]
export const niveauQualite = (score) => QUALITE.find((b) => score < b.max) || QUALITE[2]
