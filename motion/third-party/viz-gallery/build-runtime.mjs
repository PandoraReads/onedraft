import {readFile} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
import {build} from 'esbuild'

await build({
  entryPoints: [fileURLToPath(new URL('scene.js', import.meta.url))],
  outfile: fileURLToPath(new URL('../../templates/_shared/viz-gallery.js', import.meta.url)),
  bundle: true,
  minify: true,
  legalComments: 'inline',
  target: 'chrome110',
  define: {'process.env.NODE_ENV': '"production"'},
  plugins: [{
    name: 'system-fonts',
    setup(builder) {
      builder.onLoad({filter: /EdodoDraw-[a-zA-Z0-9_-]+\.js$/}, async args => {
        const source = await readFile(args.path, 'utf8')
        const font = /const HAND_FONT_WOFF2_DATA_URI = "data:font\/woff2;base64,[^"]+";/
        if (!font.test(source)) throw Error('内嵌字体声明已变更')
        return {contents: source.replace(font, 'const HAND_FONT_WOFF2_DATA_URI = "";')
          .replace(/@font-face\s*\{[^}]*\}/g, '')}
      })
    }
  }]
})
