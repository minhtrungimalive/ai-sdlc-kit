# Frontend performance

## Measure
- **Lab**: Lighthouse (`npx lighthouse <url> --output=json --output-path=lhr.json --preset=desktop|perf`) or Lighthouse CI for every PR; use the mobile preset for mobile-first products.
- **Field**: `web-vitals` library reporting LCP, INP, CLS to your analytics; lab numbers don't show INP.
- **Bundle**: `size-limit --json > size.json` with a limit per entry; bundle analyzer (`rollup-plugin-visualizer`, `vite-bundle-visualizer`, `@next/bundle-analyzer`) to see what's inside.
- **Rendering**: React Profiler / Vue Devtools performance tab; Chrome Performance panel for long tasks.

## Default budgets (override with the TRD)
LCP ≤ 2.5 s · INP ≤ 200 ms · CLS ≤ 0.1 · TBT (lab) ≤ 200 ms · initial JS ≤ 170 KB gzip on mobile.

## Fixes, biggest first
1. Ship less JS: route-level code splitting, lazy-load below-the-fold widgets, replace heavy libraries (moment → date-fns/Temporal, lodash → native).
2. Images: modern formats (AVIF/WebP), `width`/`height` set, `loading="lazy"` except the LCP image (`fetchpriority="high"`).
3. Fonts: self-host, `font-display: swap`, subset, preload the one used above the fold.
4. Data: fetch in parallel, cache with a query library, avoid request waterfalls; paginate or virtualise long lists.
5. Rendering: avoid re-render storms (stable props, memo where profiling proves it), move expensive work off the main thread (web worker) if it's a long task.
