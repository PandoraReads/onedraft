import {readFile} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
import path from 'node:path'
import {build} from 'esbuild'

const root=path.dirname(fileURLToPath(import.meta.url))
const file=name=>path.join(root,name)
const entries=JSON.parse(await readFile(file('scenes.json'),'utf8'))
const excluded=new Set(JSON.parse(await readFile(file('../../catalog/retired_imports.json'),'utf8')))
const selection=new Set(process.argv.slice(2))
for (const item of entries.filter(entry=>!selection.size || selection.has(entry.id))) {
  if (!/^(effects|shots|shotcraft|remocn-shader)-[a-z0-9-]+$/.test(item.id) || excluded.has(item.id) ||
      !['effects','shots','shotcraft','shader'].includes(item.sourceRepo) ||
      !/^(?:[\w-]+\/)*[\w-]+\.tsx$/.test(item.entry) || !/^\w+$/.test(item.symbol)) {
    throw Error('无效或已下架的版式')
  }
  const original=file('upstream/'+item.sourceRepo+'/'+item.entry)
  await build({
    stdin:{contents:`import {${item.symbol}} from ${JSON.stringify(original)};
      import {mountScene} from ${JSON.stringify(file('scene.ts'))};
      mountScene(${item.symbol});`,resolveDir:root},
    nodePaths:[file('node_modules')],
    alias:{react:'preact/compat',remotion:file('frame-api.ts'),
      '@/lib/remocn/frame-rate':file('../remocn-native/frame-rate.ts')},
    plugins:[{name:'system-fonts',setup(b){
      b.onResolve({filter:/^@remotion\/google-fonts\//},()=>({path:file('frame-api.ts')}))
      b.onResolve({filter:/^@\/components\/remocn\/shader-/}, args=>({
        path:file('upstream/shader/registry/remocn/'+args.path.split('/').at(-1)+'/index.tsx')
      }))
    }}],
    outfile:file('../../templates/'+item.id+'/runtime.js'),
    bundle:true,minify:true,jsx:'automatic',jsxImportSource:'preact',
    target:'chrome110',legalComments:'inline',
  })
}
