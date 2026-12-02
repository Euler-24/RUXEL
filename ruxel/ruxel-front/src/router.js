import { createRouter, createWebHistory } from 'vue-router'
import { useProjet } from './stores/projet'
const r = (path, name, file, need) => ({ path, name, component: () => import(`./pages/${file}.vue`), meta: { need } })
const router = createRouter({
  history: createWebHistory(),
  routes: [
    r('/', 'home', 'HomePage'),
    r('/idee', 'idee', 'IdeaPage'),
    r('/originalite', 'originalite', 'OriginalityPage', 'projet'),
    r('/variantes', 'variantes', 'VariantsPage', 'projet'),
    r('/parametres', 'parametres', 'ParamsPage', 'variante'),
    r('/simulation', 'simulation', 'SimulationPage', 'simulation'),
    r('/resultats', 'resultats', 'ResultsPage', 'resultat'),
    r('/3d', 'scene', 'ScenePage', 'resultat'),
    r('/investisseur', 'investisseur', 'InvestorPage', 'resultat'),
    { path: '/:pathMatch(.*)*', redirect: '/' }
  ],
  scrollBehavior: () => ({ top: 0 })
})
router.beforeEach((to) => {
  const s = useProjet(), n = to.meta.need
  const ok = { projet: s.projet_id, variante: s.variante, simulation: s.simulation_id, resultat: s.resultat }
  if (n && !ok[n]) return '/idee'
})
export default router
