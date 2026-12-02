<script setup>
import { computed } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
const route = useRoute()
const steps = [['idee', 'Idée'], ['originalite', 'Originalité'], ['variantes', 'Variantes'], ['parametres', 'Paramètres'], ['simulation', 'Simulation'], ['resultats', 'Résultats'], ['scene', '3D'], ['investisseur', 'Investisseur']]
const idx = computed(() => steps.findIndex((s) => s[0] === route.name))
</script>
<template>
  <header class="sticky top-0 z-20 border-b border-ln bg-bk/95 backdrop-blur">
    <div class="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
      <RouterLink to="/" class="text-lg font-bold tracking-tight">RUX<span class="text-rd">EL</span></RouterLink>
      <span v-if="idx >= 0" class="text-[11px] uppercase tracking-widest text-mu">Étape {{ idx + 2 }} / {{ steps.length + 1 }} · {{ steps[idx][1] }}</span>
    </div>
    <div v-if="idx >= 0" class="flex h-[3px] bg-ln"><div class="bg-rd transition-all duration-500" :style="{ width: ((idx + 1) / steps.length) * 100 + '%' }" /></div>
  </header>
  <main class="mx-auto max-w-5xl px-4 py-8 sm:py-12">
    <RouterView v-slot="{ Component }"><Transition name="f" mode="out-in"><component :is="Component" /></Transition></RouterView>
  </main>
  <footer class="border-t border-ln py-6 text-center text-[11px] uppercase tracking-widest text-mu">Ruxel · prototype · estimations à vérifier</footer>
</template>
<style>.f-enter-active,.f-leave-active{transition:opacity .2s}.f-enter-from,.f-leave-to{opacity:0}</style>
