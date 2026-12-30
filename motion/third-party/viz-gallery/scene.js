/* VizGallery animation adapted from Remotion Effects Library, copyright 2026 Vivek Agarwal (MIT). */
import {cameraForBBox, compileEdd, sceneBBox, SvgRenderer} from 'edododraw'

const host = document.querySelector('#viz-host')
const scope = host.dataset.type
const source = window.__OC_VARS?.source ?? document.querySelector('#viz-default').textContent
const duration = Number(document.querySelector('#root').dataset.duration)
const bounds = {w: host.clientWidth, h: host.clientHeight}
const geometry = 'path, line, polyline, polygon, ellipse, rect, circle'
const progress = {value: 0}
const clamp = n => Math.min(1, Math.max(0, n))

function validateSource(input) {
  if (typeof input !== 'string' || input.length > 16000) throw Error('图解文本需少于 16000 字符')
  const unquoted = input.replace(/"(?:\\.|[^"\\])*"/g, '""')
  const header = new RegExp('^\\s*viz\\s+' + scope + '\\s+""\\s*\\{')
  if (!header.test(unquoted)) throw Error('请使用 ' + scope + ' 图解格式')
  let depth = 1
  for (const symbol of unquoted.replace(header, '')) {
    if (symbol === '{') depth += 1
    else if (symbol === '}') depth -= 1
    else if (depth === 0 && symbol.trim()) throw Error('只可填写一个图解')
    if (depth < 0) throw Error('多余的右花括号')
  }
  if (depth) throw Error('请检查未闭合的花括号')
}

function opacity(element) {
  const authored = Number.parseFloat(element.style.opacity || element.getAttribute('opacity'))
  return Number.isFinite(authored) ? authored : 1
}

function measure(scene) {
  const order = new Map(scene.nodes.map((node, index) => ['node:' + node.id, index]))
  scene.edges.forEach((edge, index) => {
    const to = order.get('node:' + edge.to.node)
    order.set('edge:' + edge.id, to === undefined ? scene.nodes.length + index : to - .5)
  })
  const groups = new Map()
  for (const group of host.querySelectorAll('[data-node], [data-edge]')) {
    const id = group.dataset.node ? 'node:' + group.dataset.node : 'edge:' + group.dataset.edge
    const title = group.dataset.vizRole === 'title'
    const key = title ? 'title' : group.dataset.vizItem ?? id
    const rank = title ? -1 : order.get(id) ?? scene.nodes.length + scene.edges.length
    const existing = groups.get(key) ?? {rank, parts: []}
    const strokes = Array.from(group.querySelectorAll(geometry)).flatMap(element => {
      const stroke = element.getAttribute('stroke')
      if (!stroke || stroke === 'none' || element.hasAttribute('stroke-dasharray')) return []
      const length = element.getTotalLength()
      const scale = element.getCTM()
      const pixels = element.getAttribute('vector-effect') === 'non-scaling-stroke' && scale
        ? length * Math.hypot(scale.a, scale.b) : length
      return pixels > 0 ? [{element, length: pixels}] : []
    })
    const length = strokes.reduce((total, stroke) => total + stroke.length, 0) || 45
    groups.set(key, {rank: Math.min(existing.rank, rank), parts: [
      ...existing.parts, {group, rank, strokes, length, alpha: opacity(group)}
    ]})
  }
  const parts = [...groups.values()].sort((a, b) => a.rank - b.rank)
    .flatMap(unit => [...unit.parts].sort((a, b) => a.rank - b.rank))
  let length = 0
  const measurements = parts.map(part => {
    const measured = {...part, start: length}
    length += part.length
    return measured
  })
  return {measurements, length}
}

function draw({measurements, length}) {
  const reached = progress.value * length
  for (const part of measurements) {
    const entered = clamp((reached - part.start) / part.length)
    part.group.style.opacity = String(part.alpha * clamp(entered * 3.5))
    let remaining = reached - part.start
    for (const stroke of part.strokes) {
      const fraction = clamp(remaining / stroke.length)
      stroke.element.style.strokeDasharray = fraction < 1 ? String(stroke.length) : ''
      stroke.element.style.strokeDashoffset = fraction < 1 ? String(stroke.length * (1 - fraction)) : ''
      remaining -= stroke.length
    }
  }
}

const timeline = gsap.timeline({paused: true})
try {
  validateSource(source)
  const {scene, diagnostics} = compileEdd('meta { style: hand-clean }\n' + source)
  if (!scene.nodes.length || diagnostics.items.some(item => item.severity === 'error')) {
    throw Error('请检查图解语法和数据')
  }
  const camera = cameraForBBox(sceneBBox(scene), bounds, {
    padX: bounds.w * .085, padY: bounds.h * .085, maxZoom: 2.3
  })
  const renderer = new SvgRenderer(host, {static: true, nonScalingStroke: true})
  renderer.mount()
  renderer.render(scene)
  renderer.setViewport(bounds)
  renderer.applyCamera(camera)
  host.style.backgroundColor = 'transparent'
  const paths = measure(scene)
  if (!paths.measurements.length) throw Error('图解没有可绘制的元素')
  draw(paths)
  timeline.to(progress, {
    value: 1, duration: duration * .82, ease: 'power2.inOut', onUpdate: () => draw(paths)
  }, duration * .04)
} catch (error) {
  host.dataset.error = error.message
  host.textContent = '图解数据有误。' + error.message
}
timeline.set({}, {}, duration)
window.__timelines = {root: timeline}
