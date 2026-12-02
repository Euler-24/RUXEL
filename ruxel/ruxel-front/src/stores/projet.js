import { defineStore } from 'pinia'
export const useProjet = defineStore('projet', {
  state: () => ({
    projet_id: null, description: '', pays: 'Bénin', budget: 2000000,
    domaine: null, detection: null, originalite: null,
    variantes: [], variante: null, profil: null,
    parametres: {}, parametres_variante: null, population: null, client_type: null, simulation_id: null, resultat: null
  }),
  actions: {
    setAnalyse(input, res) {
      Object.assign(this, { description: input.description, pays: input.pays, budget: input.budget,
        projet_id: res.projet_id, domaine: res.domaine, detection: res, population: null, parametres_variante: null,
        originalite: null, variantes: [], variante: null, profil: null, simulation_id: null, resultat: null })
    },
    reset() { this.$reset() }
  }
})
