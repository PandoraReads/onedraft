import {h, render} from 'preact'
import type {ComponentType} from 'preact'
import {setFrame} from './frame-api'

type WidgetProps = Record<string, unknown>
const modes = new Set(['draw', 'action', 'both'])

function verifyCaptions(raw: unknown, maxMs: number) {
  if (!Array.isArray(raw) || !raw.length || raw.length > 160) throw Error('请填写 1 至 160 个字幕词')
  let previousEnd = 0
  for (const token of raw) {
    if (!token || typeof token !== 'object' || typeof token.text !== 'string' ||
        !token.text.trim() || token.text.length > 45 ||
        !Number.isFinite(token.startMs) || !Number.isFinite(token.endMs) ||
        token.startMs < previousEnd || token.endMs <= token.startMs || token.endMs > maxMs ||
        (token.speaker !== undefined && (typeof token.speaker !== 'string' || token.speaker.length > 16))) {
      throw Error('字幕需按先后填入文字和不重叠的毫秒区间')
    }
    previousEnd = token.endMs
  }
}

function editedProps(baseline: WidgetProps, input: unknown) {
  const edits = typeof input === 'string' ? JSON.parse(input) : input ?? {}
  if (!edits || typeof edits !== 'object' || Array.isArray(edits) ||
      Object.keys(edits).some(key => !Object.hasOwn(baseline, key))) throw Error('动效参数包含未知字段')
  return {...baseline, ...edits}
}

export function mountWidget(Component: ComponentType<any>) {
  const root = document.querySelector<HTMLDivElement>('#root')!
  const host = document.querySelector<HTMLDivElement>('#remocn-host')!
  const input = (window as any).__OC_VARS ?? {}
  const gsap = (window as any).gsap
  const seconds = Number(root.dataset.duration)
  const mode = host.dataset.mode
  const count = mode === 'caption' ? Math.round(seconds * 30) : Number(host.dataset.frames)
  const timeline = gsap.timeline({paused: true})
  const cursor = {at: 0}
  window.__timelines = {root: timeline}
  if (input.bg === 'transparent') root.classList.add('bg-transparent')
  try {
    const original = JSON.parse(document.querySelector('#remocn-default')!.textContent!)
    const props = editedProps(original, input.props)
    if (typeof props.color !== 'string' || !/^#[a-f0-9]{6}$/i.test(props.color)) throw Error('颜色请用六位十六进制')
    const bounds = host.parentElement!.getBoundingClientRect()
    if (mode === 'icon') {
      if (!modes.has(props.animation) || typeof props.loop !== 'boolean' || !Number.isFinite(props.speed) ||
          props.speed < .25 || props.speed > 4 || !Number.isFinite(props.size) || props.size < 48 || props.size > 700 ||
          !Number.isFinite(props.strokeWidth) || props.strokeWidth < .5 || props.strokeWidth > 4) {
        throw Error('请检查描边、尺寸、速度和循环模式')
      }
      props.size *= Math.min(bounds.width, bounds.height) / 1080
    } else {
      verifyCaptions(props.captions, Math.max(4000, seconds * 1000))
      if (!Number.isFinite(props.fontSize) || props.fontSize < 20 || props.fontSize > 120) throw Error('字号应在 20 至 120 之间')
      props.fontSize *= Math.min(bounds.width / 1920, bounds.height / 1080)
    }
    const draw = () => {
      setFrame(Math.min(count - 1, Math.round(cursor.at)), count)
      render(h(Component, props), host)
    }
    draw()
    timeline.to(cursor, {at: count - 1, duration: seconds, ease: 'none', onUpdate: draw})
  } catch (error) {
    host.dataset.error = (error as Error).message
    host.textContent = '动效数据有误。' + host.dataset.error
    timeline.set({}, {}, seconds)
  }
}
