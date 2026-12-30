import {h, render} from 'preact'
import type {ComponentType} from 'preact'
import {setFrame, setSize} from './frame-api'
import {setShotCaption} from './shot-text'

function verified(input: unknown, sample: unknown): any {
  if (Array.isArray(sample)) {
    if (!Array.isArray(input) || input.length !== sample.length) throw Error('请保留示例的项目数量')
    return sample.map((value,i) => verified(input[i],value))
  }
  if (sample && typeof sample === 'object') {
    if (!input || typeof input !== 'object' || Array.isArray(input)) throw Error('请输入 JSON 对象')
    const edits = input as Record<string, unknown>
    const expected = sample as Record<string, unknown>
    if (Object.keys(edits).some(key => !Object.hasOwn(expected,key))) throw Error('存在未知参数')
    return Object.fromEntries(Object.entries(expected).map(([key,value]) =>
      [key,Object.hasOwn(edits,key) ? verified(edits[key],value) : value]))
  }
  if (typeof input !== typeof sample) throw Error('参数类型与示例不同')
  if (typeof input === 'number' && (!Number.isFinite(input) || Math.abs(input)>1e9)) throw Error('数值超出支持范围')
  if (typeof input === 'string' && (input.length>240 || /\b(?:url\s*\(|https?:|data:|file:)/i.test(input))) {
    throw Error('请输入不含外部素材链接的短文字')
  }
  if (typeof sample === 'string' && /^#[a-f0-9]{6}$/i.test(sample) &&
      (typeof input !== 'string' || !/^#[a-f0-9]{6}$/i.test(input))) throw Error('颜色请用六位十六进制')
  return input
}

export function mountScene(Component: ComponentType<any>) {
  const host = document.querySelector<HTMLDivElement>('#remocn-host')!
  const root = document.querySelector<HTMLDivElement>('#root')!
  const bounds = host.parentElement!.getBoundingClientRect()
  const shader = host.dataset.shader === 'true'
  const width = shader ? Math.round(bounds.width) : Number(host.dataset.width)
  const height = shader ? Math.round(bounds.height) : Number(host.dataset.height)
  const frames = Number(host.dataset.frames), duration = Number(root.dataset.duration)
  const input = (window as any).__OC_VARS ?? {}
  host.style.width = width+'px'
  host.style.height = height+'px'
  host.style.transform = 'translate(-50%,-50%) scale(' + Math.min(bounds.width/width,bounds.height/height) + ')'
  const timeline = (window as any).gsap.timeline({paused:true})
  ;(window as any).__timelines = {root:timeline}
  if (input.bg === 'transparent') root.classList.add('bg-transparent')
  try {
    const sample = JSON.parse(document.querySelector('#remocn-default')!.textContent!)
    const props = verified(typeof input.props==='string' ? JSON.parse(input.props): input.props ?? {}, sample)
    if (shader) {
      if (!document.createElement('canvas').getContext('webgl2')) throw Error('此版式需要 WebGL 2')
      ;(window as any).ODSeek = () => new Promise<void>(resolve =>
        requestAnimationFrame(() => requestAnimationFrame(() => resolve())))
    }
    setShotCaption(props.shotCaption)
    setSize(width,height)
    const clock={value:0}
    const draw=()=>{
      setFrame(Math.min(frames-1,Math.round(clock.value)),frames)
      render(h(Component,props),host)
    }
    draw()
    timeline.to(clock,{value:frames-1,duration,ease:'none',onUpdate:draw})
  } catch(error) {
    host.dataset.error=(error as Error).message
    host.textContent='动效数据有误。'+host.dataset.error
    timeline.set({}, {}, duration)
  }
}
