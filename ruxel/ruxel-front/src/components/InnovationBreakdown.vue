<script setup>
import { IMPORTANCE, bandeFonctionnalite } from '../config/baremes'
defineProps({ data: Object })
</script>
<template>
  <div class="space-y-4">
    <section class="card">
      <div class="mb-3 flex items-baseline justify-between"><h2 class="label !mb-0">Solutions identiques déjà vendues dans le pays</h2><b class="text-xl text-rd">{{ data.solutions_identiques.points }}<span class="text-sm text-mu"> / {{ data.solutions_identiques.max }}</span></b></div>
      <p class="mb-3 text-sm text-mu">{{ data.solutions_identiques.nombre === 0 ? 'Aucune solution identique trouvée.' : data.solutions_identiques.nombre + ' solution(s) identique(s) trouvée(s) :' }}</p>
      <div class="space-y-px bg-ln"><div v-for="x in data.solutions_identiques.liste" :key="x.nom" class="bg-p2 p-3 text-sm"><div class="font-bold">{{ x.nom }}</div><div class="text-mu">{{ x.note }}</div></div></div>
    </section>
    <section class="card">
      <div class="mb-3 flex items-baseline justify-between"><h2 class="label !mb-0">Différenciation (fonctionnalités de l’idée)</h2><b class="text-xl text-rd">{{ data.differenciation.points }}<span class="text-sm text-mu"> / {{ data.differenciation.max }}</span></b></div>
      <div class="space-y-px bg-ln"><div v-for="f in data.differenciation.fonctionnalites" :key="f.nom" class="flex items-start justify-between gap-3 bg-p2 p-3 text-sm">
        <div><div class="font-bold">{{ f.nom }}</div>
          <div class="mt-1 flex flex-wrap gap-2"><span class="tag" :class="f.statut === 'nouvelle' ? '!border-rd !text-rd' : ''">{{ f.statut === 'nouvelle' ? 'Nouvelle' : 'Existe déjà' }}</span><span v-if="f.statut === 'nouvelle'" class="tag">Besoin : {{ IMPORTANCE[f.importance] }}</span></div></div>
        <div class="text-right"><div class="font-bold">{{ f.points }}</div><div class="text-[10px] text-mu">bande {{ bandeFonctionnalite(f).min }}–{{ bandeFonctionnalite(f).max }}</div></div></div></div>
      <p class="mt-3 text-xs text-mu">Le score de différenciation retient la meilleure fonctionnalité de l’idée.</p>
    </section>
  </div>
</template>
