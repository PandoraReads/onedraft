import {h} from 'preact'
import type {ComponentChildren, JSX} from 'preact'

let frame = 0
let frameCount = 1
export function setFrame(at: number, count: number) {
  frame = at
  frameCount = count
}
export const useCurrentFrame = () => frame
export const useVideoConfig = () => ({width: 1920, height: 1080, fps: 30, durationInFrames: frameCount})
export const loadFont = () => ({fontFamily: 'system-ui, "PingFang SC", "Microsoft YaHei", sans-serif'})

type DivProps = {style?: JSX.CSSProperties, children?: ComponentChildren}
function Div({style, children}: DivProps) {
  return h('div', {style}, children)
}
export function AbsoluteFill({style, children}: DivProps) {
  return h('div', {style: {position: 'absolute', inset: 0, boxSizing: 'border-box',
    display: 'flex', flexDirection: 'column', ...style}}, children)
}
export const Interactive = {
  Div,
  create: ({Component}: {Component: any}) => Component
}

type Curve = (x: number) => number
const unit = (x: number) => Math.max(0, Math.min(1, x))
const cubic = (t: number, a: number, b: number) => 3 * (1 - t) ** 2 * t * a + 3 * (1 - t) * t ** 2 * b + t ** 3
export const Easing = {
  linear: (x: number) => x,
  quad: (x: number) => x ** 2,
  poly: (power: number): Curve => x => x ** power,
  back: (overshoot = 1.70158): Curve => x => x * x * ((overshoot + 1) * x - overshoot),
  circle: (x: number) => 1 - Math.sqrt(1 - x * x),
  cubic: (x: number) => x ** 3,
  sin: (x: number) => 1 - Math.cos(x * Math.PI / 2),
  exp: (x: number) => x === 0 ? 0 : 2 ** (10 * (x - 1)),
  in: (curve: Curve): Curve => curve,
  out: (curve: Curve): Curve => x => 1 - curve(1 - x),
  inOut: (curve: Curve): Curve => x => x < .5 ? curve(x * 2) / 2 : 1 - curve(2 - x * 2) / 2,
  bezier: (x1: number, y1: number, x2: number, y2: number): Curve => x => {
    let low = 0
    let high = 1
    if (x <= 0 || x >= 1) return x
    for (let i = 0; i < 18; i += 1) {
      const middle = (low + high) / 2
      if (cubic(middle, x1, x2) < x) low = middle
      else high = middle
    }
    return cubic((low + high) / 2, y1, y2)
  }
}

export function random(seed: number | string) {
  let hash = 2166136261
  for (const character of String(seed)) hash = Math.imul(hash ^ character.charCodeAt(0), 16777619)
  hash ^= hash >>> 16
  hash = Math.imul(hash, 0x85ebca6b)
  return ((hash ^ (hash >>> 13)) >>> 0) / 4294967296
}

type Interpolation = {output?: string, easing?: Curve, extrapolateLeft?: string, extrapolateRight?: string}
export function interpolate(value: number, input: number[], output: (string | number)[], opts: Interpolation = {}) {
  const after = input.findIndex((n, i) => i > 0 && value <= n)
  const index = after < 0 ? input.length - 2 : after - 1
  const [a, b] = output.slice(index, index + 2)
  const span = input[index + 1] - input[index]
  let part = span ? (value - input[index]) / span : Number(value >= input[index])
  if (part < 0 && opts.extrapolateLeft === 'clamp') part = 0
  if (part > 1 && opts.extrapolateRight === 'clamp') part = 1
  const p = opts.easing?.(part) ?? part
  if (typeof a === 'number' && typeof b === 'number') {
    return opts.output === 'perceptual-scale' && a > 0 && b > 0 ? a * (b / a) ** p : a + (b - a) * p
  }
  const numbers = /-?\d+(?:\.\d+)?/g
  const from = String(a).match(numbers)?.map(Number) ?? []
  const to = String(b).match(numbers)?.map(Number) ?? []
  let i = 0
  return String(b).replace(numbers, () => {
    const left = from[i] ?? to[i]
    const next = left + (to[i] - left) * p
    i += 1
    return String(next)
  })
}

type Spring = {frame: number, fps: number, config?: {mass?: number, stiffness?: number, damping?: number, overshootClamping?: boolean}}
export function spring({frame, fps, config = {}}: Spring) {
  const {mass = 1, stiffness = 100, damping = 10, overshootClamping = false} = config
  const t = Math.max(0, frame / fps)
  const rate = damping / (2 * mass)
  const frequency = Math.sqrt(Math.max(0, stiffness / mass - rate ** 2))
  const decay = Math.exp(-rate * t)
  const position = frequency
    ? 1 - decay * (Math.cos(frequency * t) + rate / frequency * Math.sin(frequency * t))
    : 1 - decay * (1 + rate * t)
  return overshootClamping ? unit(position) : position
}

export const loadVariableFont = loadFont

export function interpolateColors(value: number, input: number[], colors: string[]) {
  const scan = document.createElement('canvas').getContext('2d')!
  const parsed = colors.map(color => {
    scan.fillStyle = '#000000'
    scan.fillStyle = color
    const rgb = scan.fillStyle
    if (rgb[0] === '#') return [1,3,5].map(i => Number.parseInt(rgb.slice(i, i + 2), 16)).concat(1)
    return rgb.match(/[\d.]+/g)?.map(Number) ?? [0, 0, 0, 1]
  })
  const mix = (channel: number) => interpolate(value, input, parsed.map(x => x[channel] ?? 1),
    {extrapolateLeft:'clamp',extrapolateRight:'clamp'})
  return 'rgba(' + [0,1,2,3].map(mix).join(',') + ')'
}
