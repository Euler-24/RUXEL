<script setup>
import { RouterLink } from 'vue-router'
import { useProjet } from '../stores/projet'
useProjet().reset()
</script>
<template>
  <section class="py-10 sm:py-20">
    <p class="mb-4 text-[11px] uppercase tracking-[0.3em] text-rd">Simulateur d’idées</p>
    <h1 class="text-4xl font-bold leading-[1.05] sm:text-6xl">Testez votre idée<br />avant de <span class="text-rd">la lancer.</span></h1>
    <p class="mt-6 max-w-xl text-mu">Décrivez votre projet. Ruxel estime sa nouveauté, simule la demande et rend un verdict clair : <b class="text-tx">Go</b>, <b class="text-tx">Pivot</b> ou <b class="text-tx">Stop</b>.</p>
    <RouterLink to="/idee" class="btn mt-8">Commencer →</RouterLink>
    <div class="mt-14 grid gap-px bg-ln sm:grid-cols-3"><div v-for="[n, t] in [['01', 'Décrivez'], ['02', 'Réglez'], ['03', 'Décidez']]" :key="n" class="bg-bk p-5"><div class="text-rd font-bold">{{ n }}</div><div class="mt-1 uppercase tracking-wider">{{ t }}</div></div></div>
  </section>
</template>
