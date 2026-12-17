// Builds momoProto's Ask Product components into one script for the article.
// momoProto is the private repo momoGoodhq/momoProto, pinned in build.sh and linked at ./.mp.
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import fs from 'node:fs'

const here = path.dirname(fileURLToPath(import.meta.url))
const mp = path.join(here, '.mp')
const out = process.env.ISLANDS_OUT ?? path.join(here, 'dist')

// momoProto's stylesheet without its font imports: the islands set the book's fonts, so
// momoProto's own families would only ship unused files. Written beside the original so its
// relative paths still resolve.
const styles = fs.readFileSync(path.join(mp, 'src/styles.css'), 'utf8').replace(/^@import "@fontsource[^\n]*\n/gm, '')
fs.writeFileSync(path.join(mp, 'src/.islands-styles.css'), styles)

// The article's own copies: fixed figures instead of the live poller, and the avatar beside the script.
const swap = {
  name: 'article-swaps',
  enforce: 'pre',
  resolveId(source, importer) {
    if (source.endsWith('use-ask-product-stats') && importer?.includes('ask-product-guide')) return path.join(here, 'stats.ts')
  },
  transform(code, id) {
    if (id.endsWith('/ask-product-guide/numbers.tsx')) {
      return code
        .replace(/caption: .*answers saved someone the search.*minutes to check it\.`/, 'caption: `Each of the ${h.answersSavingTime} questions answered saves an estimated hour for the person asking and an hour for the product team.`')
        .replace('An answer a reviewer changed isn’t counted. ', '')
        .replace(/decimals: 1,(\s*label: 'Hours saved')/, 'decimals: 0,$1')
    }
    if (id.endsWith('/learning-flywheel-art.tsx')) {
      return code
        .replace('10 50 540 470', '60 65 540 470')
        .replace('{compact ? null : <circle ref={dot}', '{compact && s.lit < 0 ? null : <circle ref={dot}')
    }
    if (id.endsWith('/learning-flywheel.tsx')) {
      return code
        .replace('const rim =', 'const mobileRim = useRef<SVGGElement>(null)\n  const mobileDot = useRef<SVGCircleElement>(null)\n  const rim =')
        .replace(' compact />', ' compact rim={mobileRim} dot={mobileDot} />')
        .replace(/^( +)rim\.current.*$/m, line => line + '\n' + line.replace('rim.current', 'mobileRim.current'))
        .replace('      const path =', `      mobileDot.current?.setAttribute('cx', String(p.x))
      mobileDot.current?.setAttribute('cy', String(p.y))
      const path =`)
    }
    // The "Context from the team" scene is the thread told in the book (chapter 9), and the
    // professional pieces use nothing from the book, so the film drops it.
    // It is cut from the source, not filtered at run time, so its words never ship.
    if (id.endsWith('hero-scenes.ts')) {
      const cut = code.replace(/\n  scene\('context',[\s\S]*?\n  \]\),(?=\n  scene\()/, '')
      if (cut === code) throw new Error('hero-scenes.ts changed: the book scene was not found to remove')
      return cut.replace(/\nconst MIGRATE_Q = .*\n/, '\n')
    }
    if (id.endsWith('hero-slack.tsx')) return code.replace("'/ask-product/ask-product-avatar.png'", 'new URL("./ask-product-avatar.png", import.meta.url).href')
    // In the shadow root nothing matches :root, so momoProto's theme variables move to :host.
    if (id.includes('islands.css')) return code.replace(/:root\b/g, ':host')
  },
}

export default defineConfig({
  root: here,
  base: './',
  // Tailwind runs through its Vite plugin; don't pick up the book's own postcss.config.mjs.
  css: { postcss: { plugins: [] } },
  logLevel: 'warn',
  resolve: { alias: { '@': path.join(mp, 'src') }, dedupe: ['react', 'react-dom'] },
  plugins: [swap, tailwindcss(), react()],
  build: {
    outDir: out,
    emptyOutDir: true,
    sourcemap: false,
    minify: process.env.NOMIN ? false : 'oxc',
    assetsInlineLimit: 0,
    cssCodeSplit: false,
    rollupOptions: { input: path.join(here, 'entry.tsx'), output: { entryFileNames: 'islands.js', assetFileNames: '[name][extname]', format: 'es' } },
  },
})
