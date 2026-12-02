<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api, errMsg } from '../api/client'
import { useProjet } from '../stores/projet'
import ScoreGauge from '../components/ScoreGauge.vue'
import VerdictBadge from '../components/VerdictBadge.vue'
import KpiCard from '../components/KpiCard.vue'
import SourceTag from '../components/SourceTag.vue'
import BarChart from '../components/BarChart.vue'
import LineChart from '../components/LineChart.vue'
import TerrainImport from '../components/TerrainImport.vue'
import Spinner from '../components/Spinner.vue'
import ErrorBox from '../components/ErrorBox.vue'
const s = useProjet(), router = useRouter()
const d = ref(null), loading = ref(false), err = ref('')
async function load() {
  loading.value = true; err.value = ''
  try { d.value = await api.dossier(s.projet_id, s.simulation_id) } catch (e) { err.value = errMsg(e) } finally { loading.value = false }
}
onMounted(load)
const imprimer = () => window.print()
const RED = '#D93A2E', MU = '#9B9892'   // couleurs lisibles sur fond noir et sur papier blanc
const F = (n) => (n == null ? '—' : Math.round(n).toLocaleString('fr-FR') + ' F')
const N = (n) => (n == null ? '—' : Math.round(n).toLocaleString('fr-FR'))
const P = (n) => (n == null ? '—' : n + ' %')
const mois = (m) => new Date(m + '-01').toLocaleDateString('fr-FR', { month: 'short', year: '2-digit' })
const dateFr = (x) => new Date(x).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' })
const t = computed(() => d.value?.terrain), r = computed(() => d.value?.simulation)
const src = computed(() => (t.value?.exemple ? 'exemple' : 'terrain'))
const alerte = computed(() => d.value?.avertissements.find((a) => a.startsWith('DONNÉES')))
const barSeg = computed(() => t.value.par_segment.map((x) => ({ label: x.segment, values: [x.satisfaction_moy, x.intention_pct] })))
const barCompare = computed(() => d.value.comparaison.filter((c) => c.unite !== 'F').map((c) => ({ label: c.indicateur, values: [c.simule, c.observe] })))
const lignes = computed(() => ({ labels: t.value.par_mois.map((m) => mois(m.mois)), series: [
  { name: 'Précommandes cumulées', color: RED, values: t.value.par_mois.map((m) => m.precommandes_cumul) }, { name: 'Essais du mois', color: MU, values: t.value.par_mois.map((m) => m.essais) }] }))
const barClients = computed(() => r.value.par_client_type.map((c) => ({ label: c.nom, values: [c.score] })))
const lecture = (l) => (l === 'Écart important' ? '!border-rd !text-rd' : '')
</script>
<template>
  <Spinner v-if="loading">Préparation du dossier…</Spinner>
  <ErrorBox v-else-if="err" :message="err" @retry="load" />
  <div v-else-if="d" class="space-y-10">
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div class="max-w-2xl"><p class="mb-2 text-[11px] uppercase tracking-[0.3em] text-rd">Dossier investisseur</p>
        <h1 class="h1">{{ s.description.length > 110 ? s.description.slice(0, 108) + '…' : s.description }}</h1>
        <p class="mt-2 text-sm text-mu">{{ s.pays }} · budget {{ F(s.budget) }} · variante {{ d.variante.id }} « {{ d.variante.nom }} » · généré le {{ dateFr(d.genere_le) }}</p></div>
      <div class="no-print flex gap-2"><button class="btn-ghost !py-2" @click="router.push('/resultats')">← Résultats</button><button class="btn !py-2" @click="imprimer()">Imprimer / PDF</button></div>
    </div>

    <section v-if="alerte" class="border-2 border-rd bg-rd/10 p-4 text-sm font-bold">⚠ {{ alerte }}</section>
    <section class="border-l-2 border-rd bg-p1 p-4 text-sm text-mu">
      <div class="mb-2 flex gap-2"><SourceTag source="simule" /><SourceTag :source="t ? src : 'simule'" v-if="t" /></div>
      <p><b class="text-tx">Simulé</b> = estimation par le modèle. <b class="text-tx">Terrain</b> = observation réelle fournie par le porteur du projet. Seul le terrain est une preuve.</p></section>

    <section class="space-y-5">
      <h2 class="text-lg font-bold">1. Ce que dit la simulation</h2>
      <div class="card flex flex-wrap items-center gap-6"><ScoreGauge :value="r.score" label="score" :size="140" />
        <div class="min-w-[220px] flex-1 space-y-2"><VerdictBadge :verdict="r.verdict" /><ul class="space-y-1 text-sm"><li v-for="x in r.raisons" :key="x">— {{ x }}</li></ul></div></div>
      <div class="grid grid-cols-2 gap-3 md:grid-cols-4">
        <KpiCard label="Innovation" :value="d.innovation ? d.innovation.score_nouveaute + ' / 100' : '—'" :sub="d.innovation ? d.innovation.solutions_identiques.nombre + ' solution(s) existante(s)' : ''" source="simule" />
        <KpiCard label="Ventes estimées" :value="N(r.ventes)" :sub="'Demande ' + N(r.demande) + ' · produits ' + N(r.produits)" source="simule" />
        <KpiCard label="Chiffre d’affaires" :value="F(r.chiffre_affaires)" :sub="'Coût total ' + F(r.cout_total)" source="simule" />
        <KpiCard label="Point mort" :value="r.point_mort_mois ? r.point_mort_mois + ' mois' : 'Jamais'" :sub="'Retour sur investissement ' + Math.round(r.roi * 100) + ' %'" source="simule" />
      </div>
      <div class="grid gap-4 md:grid-cols-2">
        <div class="card"><h3 class="label">Score par type de client</h3><BarChart :items="barClients" :series="[{ name: 'Score', color: RED }]" /></div>
        <div class="card"><h3 class="label">Hypothèses et confiance</h3>
          <table class="w-full text-sm"><tbody><tr v-for="h in r.hypotheses" :key="h.nom" class="border-t border-ln"><td class="py-1.5 text-mu">{{ h.nom }}</td><td class="py-1.5 font-bold">{{ h.valeur }}</td><td class="py-1.5 text-right"><span class="tag" :class="h.confiance === 'basse' ? '!border-rd !text-rd' : ''">{{ h.confiance }}</span></td></tr></tbody></table></div>
      </div>
    </section>

    <section class="space-y-5">
      <div class="flex flex-wrap items-center justify-between gap-3"><h2 class="text-lg font-bold">2. Preuves du prototype sur le terrain</h2>
        <span v-if="t" class="flex items-center gap-2 text-xs text-mu"><SourceTag :source="src" />{{ t.n }} observations · {{ dateFr(t.periode.debut) }} → {{ dateFr(t.periode.fin) }} · confiance {{ t.confiance }}</span></div>
      <div v-if="!t" class="card text-sm text-mu"><p class="font-bold text-tx">Aucune preuve terrain importée.</p><p class="mt-1">Importez vos essais, enquêtes, précommandes et ventes pour que cette page montre ce qui est réellement observé, à côté de la simulation.</p></div>
      <template v-else>
        <div class="grid grid-cols-2 gap-3 md:grid-cols-3">
          <KpiCard label="Essais" :value="N(t.essais.n)" :sub="t.essais.reussis + ' réussis'" :source="src" />
          <KpiCard label="Réussite des essais" :value="P(t.essais.reussite_pct)" :source="src" />
          <KpiCard label="Satisfaction" :value="t.satisfaction_moy == null ? '—' : t.satisfaction_moy + ' / 100'" :sub="t.satisfaction_n + ' avis'" :source="src" />
          <KpiCard label="Intention d’achat" :value="P(t.enquete.intention_pct)" :sub="t.enquete.n + ' personnes interrogées'" :source="src" />
          <KpiCard label="Précommandes" :value="N(t.precommandes.n)" :sub="F(t.precommandes.montant_total)" :source="src" />
          <KpiCard label="Ventes réelles" :value="N(t.ventes.n)" :sub="F(t.ventes.montant_total)" :source="src" />
        </div>
        <div class="grid gap-4 md:grid-cols-[200px_1fr]">
          <div class="card flex flex-col items-center justify-center gap-2"><h3 class="label !mb-0 text-center">Essais réussis</h3><ScoreGauge :value="t.essais.reussite_pct || 0" label="%" :size="130" /></div>
          <div class="card"><h3 class="label">Évolution par mois</h3><LineChart :labels="lignes.labels" :series="lignes.series" /></div>
        </div>
        <div class="grid gap-4 md:grid-cols-2">
          <div class="card"><h3 class="label">Satisfaction et intention d’achat par segment</h3><BarChart :items="barSeg" :series="[{ name: 'Satisfaction (/100)', color: RED }, { name: 'Intention d’achat (%)', color: MU }]" /></div>
          <div class="card"><h3 class="label">Simulation contre terrain</h3><BarChart :items="barCompare" :series="[{ name: 'Simulé', color: MU }, { name: 'Terrain', color: RED }]" /></div>
        </div>
        <div class="card overflow-x-auto"><h3 class="label">Détail par segment</h3>
          <table class="w-full min-w-[560px] text-left text-sm"><thead class="text-[11px] uppercase text-mu"><tr><th class="pb-2">Segment</th><th>Obs.</th><th>Essais</th><th>Réussite</th><th>Satisf.</th><th>Enquêtes</th><th>Intention</th><th>Précom.</th></tr></thead>
            <tbody><tr v-for="x in t.par_segment" :key="x.segment" class="border-t border-ln"><td class="py-2 font-bold">{{ x.segment }}</td><td>{{ x.n }}</td><td>{{ x.essais }}</td><td>{{ P(x.reussite_pct) }}</td><td>{{ x.satisfaction_moy ?? '—' }}</td><td>{{ x.enquetes }}</td><td>{{ P(x.intention_pct) }}</td><td>{{ x.precommandes }}</td></tr></tbody></table></div>
      </template>
      <div class="card overflow-x-auto"><h3 class="label">Écart entre simulation et terrain</h3>
        <table class="w-full min-w-[520px] text-left text-sm"><thead class="text-[11px] uppercase text-mu"><tr><th class="pb-2">Indicateur</th><th>Simulé</th><th>Terrain</th><th>Écart</th><th class="text-right">Lecture</th></tr></thead>
          <tbody><tr v-for="c in d.comparaison" :key="c.indicateur" class="border-t border-ln"><td class="py-2 font-bold">{{ c.indicateur }}</td>
            <td>{{ c.simule ?? '—' }} {{ c.simule != null ? c.unite : '' }}</td><td>{{ c.observe ?? '—' }} {{ c.observe != null ? c.unite : '' }}</td>
            <td>{{ c.ecart_pct == null ? '—' : (c.ecart_pct > 0 ? '+' : '') + c.ecart_pct + ' %' }}</td><td class="text-right"><span class="tag" :class="lecture(c.lecture)">{{ c.lecture }}</span></td></tr></tbody></table></div>
      <TerrainImport :present="!!t" @change="load" />
    </section>

    <section class="space-y-4">
      <h2 class="text-lg font-bold">3. Paramètres et limites</h2>
      <div class="grid gap-4 md:grid-cols-2">
        <div class="card"><h3 class="label">Paramètres retenus</h3>
          <table class="w-full text-sm"><tbody>
            <tr class="border-t border-ln"><td class="py-1.5 text-mu">Prix de vente</td><td class="font-bold">{{ F(d.parametres.prix) }}</td></tr>
            <tr class="border-t border-ln"><td class="py-1.5 text-mu">Coût unitaire</td><td class="font-bold">{{ F(d.variante.cout_unitaire) }}</td></tr>
            <tr class="border-t border-ln"><td class="py-1.5 text-mu">Bénéfice par unité</td><td class="font-bold">{{ F(d.parametres.prix - d.variante.cout_unitaire) }}</td></tr>
            <tr class="border-t border-ln"><td class="py-1.5 text-mu">Qualité du matériel</td><td class="font-bold">{{ Math.round(d.parametres.qualite) }} / 100</td></tr>
            <tr class="border-t border-ln"><td class="py-1.5 text-mu">Produits réalisés</td><td class="font-bold">{{ N(d.parametres.quantite) }}</td></tr>
            <tr class="border-t border-ln"><td class="py-1.5 text-mu">Budget marketing</td><td class="font-bold">{{ F(d.parametres.marketing) }}</td></tr>
            <tr class="border-t border-ln"><td class="py-1.5 text-mu">Clients</td><td class="font-bold">{{ d.population.source === 'fournie' ? 'Données fournies' : 'Base fictive' }} · {{ N(d.population.n) }} · confiance {{ d.population.confiance }}</td></tr></tbody></table></div>
        <div class="card"><h3 class="label">Risques et avertissements</h3>
          <ul class="space-y-2 text-sm"><li v-for="x in r.risques" :key="x" class="flex gap-2"><span class="text-rd">▲</span>{{ x }}</li></ul>
          <ul class="mt-3 space-y-1.5 border-t border-ln pt-3 text-xs text-mu"><li v-for="a in d.avertissements" :key="a">⚠ {{ a }}</li></ul></div>
      </div>
    </section>
  </div>
</template>
