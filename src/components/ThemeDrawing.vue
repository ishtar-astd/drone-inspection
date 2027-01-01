<script setup lang="ts">
import { currentTheme } from '@/styles/theme'
</script>

<template>
  <svg v-if="currentTheme.key !== 'classic'" class="theme-drawing" aria-hidden="true" viewBox="0 0 600 150" fill="none" stroke="currentColor">
    <g v-if="currentTheme.key === 'rhine'">
      <g transform="translate(339 77)">
        <circle r="107" stroke-dasharray="1 3" stroke-width="5"/>
        <circle r="97"/><circle r="60" stroke-dasharray="2 3"/>
        <circle r="26" stroke-width="11" stroke="var(--marker)"/>
        <ellipse rx="193" ry="39" transform="rotate(-19)"/>
        <ellipse rx="155" ry="55" transform="rotate(25)"/>
        <ellipse rx="105" ry="44" transform="rotate(-65)"/>
        <path d="M-319 0H261M0-80V80M-18-18L18 18M-18 18L18-18" stroke-width=".7"/>
        <path d="M-177 64h30m-15-15v30M107-57h16m-8-8v16"/>
        <g fill="currentColor"><circle cx="98" r="4"/><circle cx="-94" cy="-53" r="4"/><circle cx="-151" cy="25" r="6"/></g>
      </g>
      <path d="M34 44H169L240 115H294M392 39H565" stroke-width=".6"/>
      <path d="M41 44h46M529 39h21" stroke-width="5"/>
    </g>
    <g v-else-if="currentTheme.key === 'chart'" transform="translate(316 85)">
      <circle v-for="r in [33,65,97,130,162]" :key="r" :r="r" stroke-width=".7"/>
      <circle r="100" stroke-dasharray="1 4" stroke-width="6"/>
      <path d="M-290 0H285M0-92V72M-160-80L160 80M160-80L-160 80" stroke-dasharray="4 4"/>
      <path d="M-268 52L-159 20L-110 35L-18-21L45 5L160-56H244" stroke-width="2"/>
      <g fill="var(--command-header)" stroke-width="2"><circle cx="-159" cy="20" r="5"/><circle cx="-110" cy="35" r="5"/><circle cx="-18" cy="-21" r="5"/><circle cx="45" cy="5" r="5"/></g>
      <path d="M160-56l-20 4 7 5 2 7z" fill="currentColor"/>
    </g>
    <g v-else stroke-width="1.3">
      <path v-for="i in 16" :key="i" :transform="'translate(0 '+i*7+')'" d="M0 37C148 38 111-60 236-30S363 64 440 14S522-20 610-64" opacity=".3"/>
      <path stroke-width="2" d="M0 124C165 144 233-30 343 59S501 65 571 0" stroke-dasharray="5 4"/>
      <circle cx="343" cy="59" r="7" fill="white" stroke-width="3"/>
      <circle cx="343" cy="59" r="14"/>
    </g>
  </svg>
</template>
