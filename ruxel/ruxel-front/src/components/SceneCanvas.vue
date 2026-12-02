<script setup>
import { ref, watch, onMounted, onBeforeUnmount } from 'vue'
import * as THREE from 'three'
import { buildMarche, buildPrototype, buildUtilisation } from '../scene/builders'
const props = defineProps({ tab: String, scene: Object, t: Number, probaScale: { type: Number, default: 1 } })
const emit = defineEmits(['counters'])
const el = ref(null); let renderer, cam, sc, root, raf, ro
function rebuild() {
  if (!root) return
  sc.remove(root); root = new THREE.Group(); sc.add(root)
  const s = props.scene
  if (props.tab === 'marche') emit('counters', buildMarche(root, { ...s.marche, proba_achat: Math.min(1, s.marche.proba_achat * props.probaScale) }, props.t))
  else if (props.tab === 'prototype') { buildPrototype(root, s.prototype); emit('counters', null) }
  else { buildUtilisation(root, s.prototype, s.utilisation, props.t); emit('counters', null) }
}
function resize() { const w = el.value.clientWidth, h = el.value.clientHeight; renderer.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix() }
onMounted(() => {
  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true }); renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); el.value.appendChild(renderer.domElement)
  sc = new THREE.Scene(); cam = new THREE.PerspectiveCamera(45, 1, 0.1, 100); cam.position.set(0, 4, 9)
  sc.add(new THREE.AmbientLight(0xffffff, 0.7)); const d = new THREE.DirectionalLight(0xffffff, 1.1); d.position.set(4, 8, 5); sc.add(d)
  const grid = new THREE.GridHelper(20, 20, 0x2c2c2c, 0x1c1c1c); sc.add(grid)
  root = new THREE.Group(); sc.add(root); resize(); rebuild()
  ro = new ResizeObserver(resize); ro.observe(el.value)
  const loop = () => { raf = requestAnimationFrame(loop); root.rotation.y += props.tab === 'marche' ? 0.002 : 0.008; cam.lookAt(0, 1, 0); renderer.render(sc, cam) }
  loop()
})
watch(() => [props.tab, props.t, props.scene, props.probaScale], rebuild)
onBeforeUnmount(() => { cancelAnimationFrame(raf); ro?.disconnect(); renderer?.dispose() })
</script>
<template><div ref="el" class="h-[55vh] min-h-[320px] w-full border border-ln bg-p1" /></template>
