import {h, render} from 'preact'
import {setFrame} from './frame-api'
import {BarChartRace} from './upstream/bar-chart-race'
import {BulletPopList} from './upstream/bullet-pop-list'
import {ChecklistTicks} from './upstream/checklist-ticks'
import {CountUpStat} from './upstream/count-up-stat'
import {LineChartDraw} from './upstream/line-chart-draw'
import {StepProgress} from './upstream/step-progress'
import {VersusTable} from './upstream/versus-table'

import {ChapterDivider} from './upstream/chapter-divider'
import {CharDropSpring} from './upstream/char-drop-spring'
import {CountdownLeader} from './upstream/countdown-leader'
import {CssCardFlip} from './upstream/css-card-flip'
import {ExtrudedText} from './upstream/extruded-text'
import {GradientTextSweep} from './upstream/gradient-text-sweep'
import {HeadlineHighlight} from './upstream/headline-highlight'
import {KineticWordReveal} from './upstream/kinetic-word-reveal'
import {QuoteSlam} from './upstream/quote-slam'
import {SplitFlapBoard} from './upstream/split-flap-board'
import {StatSlam} from './upstream/stat-slam'
import {TextMaskReveal} from './upstream/text-mask-reveal'
import {TextScramble} from './upstream/text-scramble'
import {TypewriterTerminal} from './upstream/typewriter-terminal'
const scenes = {BarChartRace, BulletPopList, ChecklistTicks, CountUpStat, LineChartDraw, StepProgress, VersusTable,
  ChapterDivider, CharDropSpring, CountdownLeader, CssCardFlip, ExtrudedText, GradientTextSweep, HeadlineHighlight, KineticWordReveal, QuoteSlam, SplitFlapBoard, StatSlam, TextMaskReveal, TextScramble, TypewriterTerminal}
const host = document.querySelector<HTMLDivElement>('#effects-host')!
const root = document.querySelector<HTMLDivElement>('#root')!
const component = scenes[host.dataset.scene as keyof typeof scenes]
const data = JSON.parse(document.querySelector('#effects-default')!.textContent!)
const vars = (window as Window & {__OC_VARS?: {props?: unknown}}).__OC_VARS
const bounds = host.parentElement!.getBoundingClientRect()
const scale = Math.min(bounds.width / 1920, bounds.height / 1080)
host.style.transform = 'translate(-50%, -50%) scale(' + scale + ')'
const duration = Number(root.dataset.duration)
const length = Number(host.dataset.frames)
const gsap = (window as any).gsap
const timeline = gsap.timeline({paused: true})

function checked(value: unknown, schema: any): any {
  if (Array.isArray(schema)) {
    if (!Array.isArray(value) || value.length !== schema.length) throw Error('请保留示例的项目数量')
    return schema.map((item, index) => checked(value[index], item))
  }
  if (schema && typeof schema === 'object') {
    if (!value || Array.isArray(value) || typeof value !== 'object') throw Error('请使用 JSON 对象')
    const provided = value as Record<string, unknown>
    const keys = Object.keys(provided)
    if (!keys.every(key => Object.hasOwn(schema, key))) throw Error('配置含未知字段')
    return Object.fromEntries(Object.entries(schema).map(([key, example]) => [
      key, Object.hasOwn(provided, key) ? checked(provided[key], example) : example
    ]))
  }
  if (typeof value !== typeof schema) throw Error('字段类型与示例不同')
  if (typeof value === 'string') {
    if (typeof schema === 'string' && /^#[0-9a-f]{6}$/i.test(schema)) {
      if (!/^#[0-9a-f]{6}$/i.test(value)) throw Error('颜色须为六位十六进制色值')
    } else if (Array.from(value).length > 85) throw Error('文字最多 85 字')
  }
  if (typeof value === 'number' && (!Number.isFinite(value) || value < 0 || value > 1e9)) {
    throw Error('请填写 0 至 10 亿之间的有限数值')
  }
  return value
}

try {
  const raw = typeof vars?.props === 'string' ? JSON.parse(vars.props) : vars?.props
  const props = checked(raw ?? {}, data)
  if (host.dataset.scene === 'LineChartDraw' && Math.max(...props.values) <= 0) throw Error('至少需要一个正数')
  if (host.dataset.scene === 'BarChartRace') {
    if (new Set(props.series.map((item: any) => item.label)).size !== props.series.length) throw Error('系列名称须唯一')
    if (props.ticks.some((_: string, i: number) => !props.series.some((item: any) => item.values[i] > 0))) {
      throw Error('每期至少需要一个正数')
    }
  }
  const clock = {value: 0}
  const draw = () => {
    setFrame(Math.round(clock.value), length)
    render(h(component, props), host)
  }
  draw()
  timeline.to(clock, {value: length, duration, ease: 'none', onUpdate: draw})
} catch (error) {
  host.dataset.error = (error as Error).message
  host.textContent = '动效数据有误。' + host.dataset.error
  timeline.set({}, {}, duration)
}
;(window as any).__timelines = {root: timeline}
