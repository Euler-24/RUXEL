// Données d'EXEMPLE FICTIVES pour la démonstration de la page investisseur. Ne jamais les présenter comme des preuves réelles.
export function exempleTerrainCsv() {
  let seed = 2026
  const rnd = () => ((seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296)
  const seg = ['Mairie', 'Entreprise de collecte', 'Université'], L = ['date,type,segment,reussite,satisfaction,intention_achat,quantite,montant_F']
  const jour = (m, d) => `2026-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`
  const pick = () => seg[Math.floor(rnd() * 3)]
  for (let i = 0; i < 24; i++) { const m = 9 + Math.floor(i / 8); L.push(`${jour(m, 1 + Math.floor(rnd() * 27))},essai,${pick()},${rnd() < 0.85 ? 'oui' : 'non'},${Math.round(62 + rnd() * 26)},,,`) }
  for (let i = 0; i < 30; i++) { const m = 9 + Math.floor(i / 10); L.push(`${jour(m, 1 + Math.floor(rnd() * 27))},enquete,${pick()},,${Math.round(55 + rnd() * 30)},${rnd() < 0.4 ? 'oui' : 'non'},,`) }
  for (let i = 0; i < 12; i++) { const q = 2 + Math.floor(rnd() * 8), m = 10 + Math.floor(i / 6); L.push(`${jour(m, 1 + Math.floor(rnd() * 27))},precommande,${pick()},,,,${q},${q * Math.round(130000 + rnd() * 20000)}`) }
  for (let i = 0; i < 6; i++) { const q = 1 + Math.floor(rnd() * 5); L.push(`${jour(11, 1 + Math.floor(rnd() * 26))},vente,${pick()},,,,${q},${q * Math.round(140000 + rnd() * 10000)}`) }
  return L.join('\n')
}
