<script setup>
import { ref } from 'vue'
import { api, errMsg } from '../api/client'
import { useProjet } from '../stores/projet'
import { exempleTerrainCsv } from '../config/exempleTerrain'
defineProps({ present: Boolean })
const emit = defineEmits(['change'])
const s = useProjet(), busy = ref(false), err = ref('')
async function envoyer(nom, contenu, exemple) {
  busy.value = true; err.value = ''
  try { await api.preuves({ projet_id: s.projet_id, nom_fichier: nom, contenu, exemple }); emit('change') } catch (e) { err.value = errMsg(e) } finally { busy.value = false }
}
async function fichier(e) { const f = e.target.files[0]; if (f) await envoyer(f.name, await f.text(), false); e.target.value = '' }
async function retirer() { busy.value = true; try { await api.retirerPreuves(s.projet_id); emit('change') } catch (e) { err.value = errMsg(e) } finally { busy.value = false } }
</script>
<template>
  <div class="card space-y-3 text-sm no-print">
    <div class="flex flex-wrap gap-2">
      <label class="btn-ghost cursor-pointer !py-2">{{ busy ? 'Lecture…' : 'Importer mes données terrain (CSV / JSON)' }}<input type="file" accept=".csv,.json,text/csv,application/json" class="hidden" @change="fichier" /></label>
      <button v-if="!present" class="btn-ghost !py-2" :disabled="busy" @click="envoyer('exemple-fictif.csv', exempleTerrainCsv(), true)">Charger un exemple fictif (démo)</button>
      <button v-else class="btn-ghost !py-2" :disabled="busy" @click="retirer">Retirer ces données</button>
    </div>
    <details class="text-xs text-mu"><summary class="cursor-pointer">Format attendu</summary>
      <p class="mt-2">Une ligne par observation. Colonnes obligatoires : <b class="text-tx">date</b> (AAAA-MM-JJ) et <b class="text-tx">type</b> (essai, enquete, precommande, vente). Optionnelles : segment, lieu, reussite (oui/non, pour un essai), satisfaction (0-100), intention_achat (oui/non, pour une enquête), quantite, montant_F.</p></details>
    <p v-if="err" class="text-rd">{{ err }}</p>
  </div>
</template>
