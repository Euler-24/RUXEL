<script setup>
import { SOLUTIONS, FONCTIONNALITES, MAX_SOLUTIONS, MAX_DIFF } from '../config/baremes'
</script>
<template>
  <details class="card text-sm">
    <summary class="cursor-pointer text-[11px] uppercase tracking-widest text-mu">Voir le barème utilisé</summary>
    <div class="mt-4 grid gap-6 sm:grid-cols-2">
      <div><div class="label">Solutions identiques déjà vendues ({{ MAX_SOLUTIONS }} max)</div>
        <table class="w-full"><tr v-for="x in SOLUTIONS" :key="x.nb" class="border-t border-ln"><td class="py-1.5 text-mu">{{ x.txt }}</td><td class="py-1.5 text-right font-bold">{{ x.pts }}</td></tr></table></div>
      <div><div class="label">Différenciation ({{ MAX_DIFF }} max)</div>
        <table class="w-full"><tr v-for="(b, k) in FONCTIONNALITES" :key="k" class="border-t border-ln"><td class="py-1.5 text-mu">{{ b.txt }}</td><td class="py-1.5 text-right font-bold">{{ b.min }}–{{ b.max }}</td></tr></table></div>
    </div>
  </details>
</template>
