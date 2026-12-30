import {readFile} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
import path from 'node:path'
import {build} from 'esbuild'

const base = path.dirname(fileURLToPath(import.meta.url))
const file = name => path.join(base, name)
const core = new Map(['frame-rate', 'timeline', 'glide', 'caption-core'].map(name => [
  '@/lib/remocn/' + name, file(name + '.ts')
]))
const excluded = new Set(JSON.parse(await readFile(file('../../catalog/retired_imports.json'), 'utf8')))
const entries = JSON.parse(await readFile(file('scenes.json'), 'utf8'))
const requested = new Set(process.argv.slice(2))
for (const entry of entries.filter(item => !requested.size || requested.has(item.id))) {
  if (excluded.has(entry.id) || excluded.has(entry.id.replace(/^remocn-/, '')) ||
      !/^remocn-[a-z0-9-]+$/.test(entry.id) || !/^\w+$/.test(entry.symbol) ||
      !/^registry\/remocn(?:-icons)?\/[a-z0-9-]+\/[\w.-]+\.tsx?$/.test(entry.entry)) {
    throw Error('版式记录无效')
  }
  const component = file('upstream/' + entry.entry)
  const widget = entry.mode === 'icon' || entry.mode === 'caption'
  const mount = widget ? 'mountWidget' : 'mountMotion'
  await build({
    stdin: {
      contents: `import { ${entry.symbol} } from ${JSON.stringify(component)};
        import { ${mount} } from ${JSON.stringify(file(widget ? 'scene-widgets.ts' : 'scene.ts'))};
        ${mount}(${entry.symbol});`,
      resolveDir: base
    },
    outfile: file('../../templates/' + entry.id + '/runtime.js'),
    alias: {react: 'preact/compat', 'react-dom': 'preact/compat', remotion: file('frame-api.ts'),
      '@/lib/remocn-icons': file('icons-core.ts'), '@remotion/paths': file('svg-path.ts'),
      '@remotion/captions': file('caption-pages.ts')},
    plugins: [{
      name: 'offline-runtime',
      setup(builder) {
        builder.onResolve({filter: /^@remotion\/google-fonts\//}, () => ({path: file('frame-api.ts')}))
        builder.onResolve({filter: /^@\/lib\/remocn\//}, args => {
          const target = core.get(args.path)
          return target ? {path: target} : undefined
        })
      }
    }],
    jsx: 'automatic',
    jsxImportSource: 'preact',
    target: 'chrome110',
    bundle: true,
    minify: true,
    legalComments: 'inline',
    define: {'process.env.NODE_ENV': '"production"'}
  })
}
