<script setup>
const props = defineProps({ r: Object })
const F = (n) => (n == null ? '—' : n.toLocaleString('fr-FR') + ' F')
const items = [['Demande estimée', props.r.demande], ['Produits réalisés', props.r.produits], ['Ventes', props.r.ventes], ['Chiffre d’affaires', F(props.r.chiffre_affaires)], ['Coût total', F(props.r.cout_total)],
  ['Point mort', props.r.point_mort_mois ? props.r.point_mort_mois + ' mois' : 'Jamais'], ['ROI', Math.round(props.r.roi * 100) + ' %']]
</script>
<template><div class="grid grid-cols-2 gap-3 sm:grid-cols-4"><div v-for="[k, v] in items" :key="k" class="card !p-4"><div class="label">{{ k }}</div><div class="text-lg font-bold">{{ v }}</div></div></div></template>
