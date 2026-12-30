import {fileURLToPath} from 'node:url'
import {build} from 'esbuild'

const frame = fileURLToPath(new URL('frame-api.ts', import.meta.url))
await build({
  entryPoints: [fileURLToPath(new URL('scene.ts', import.meta.url))],
  outfile: fileURLToPath(new URL('../../templates/_shared/effects-native.js', import.meta.url)),
  alias: {react: 'preact/compat', 'react-dom': 'preact/compat', remotion: frame,
    '@remotion/google-fonts/Inter': frame,'@remotion/google-fonts/Archivo': frame,'@remotion/google-fonts/Oswald': frame,'@remotion/google-fonts/Anton': frame,'@remotion/google-fonts/Outfit': frame,'@remotion/google-fonts/PlayfairDisplay': frame,'@remotion/google-fonts/DMMono': frame,'@remotion/google-fonts/AntonSC': frame,'@remotion/google-fonts/SpaceGrotesk': frame,'@remotion/google-fonts/JetBrainsMono': frame},
  jsx: 'automatic',
  jsxImportSource: 'preact',
  target: 'chrome110',
  bundle: true,
  minify: true,
  legalComments: 'inline',
  define: {'process.env.NODE_ENV': '"production"'}
})
