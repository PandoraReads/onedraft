import {h, render} from 'preact'
import type {ComponentType} from 'preact'
import {setFrame} from './frame-api'

export function mountMotion(Component: ComponentType<any>) {
  const host = document.querySelector<HTMLDivElement>('#remocn-host')!
  const root = document.querySelector<HTMLDivElement>('#root')!
  const {width, height} = host.parentElement!.getBoundingClientRect()
  const scale = Math.min(width / 1920, height / 1080)
  host.style.transform = 'translate(-50%, -50%) scale(' + scale + ')'
  const duration = Number(root.dataset.duration)
  const count = Number(host.dataset.frames)
  const gsap = (window as any).gsap
  const timeline = gsap.timeline({paused:true})
  const clock = {at:0}
  try {
    const baseline = JSON.parse(document.querySelector('#remocn-default')!.textContent!)
    const input = (window as any).__OC_VARS?.props
    const override = typeof input === 'string' ? JSON.parse(input) : input ?? {}
    if (override === null || typeof override !== 'object' || Array.isArray(override)) throw Error('请填写 JSON 对象')
    for (const [key, value] of Object.entries(override)) {
      if (!Object.hasOwn(baseline, key) || typeof value !== typeof baseline[key]) throw Error('请核对字段 ' + key)
      if (typeof value === 'string' && value.length > 100) throw Error('文字最多 100 字')
      if (typeof value === 'string' && /^#[a-f0-9]{6}$/i.test(baseline[key]) && !/^#[a-f0-9]{6}$/i.test(value)) {
        throw Error('颜色请用六位十六进制')
      }
      if (typeof value === 'number' && (!Number.isFinite(value) || Math.abs(value) > 1e6)) throw Error('数值超出支持范围')
      if (key === 'theme' && value !== 'dark' && value !== 'light') throw Error('主题可选 dark 或 light')
    }
    const props = {...baseline, ...override}
    const draw = () => {
      setFrame(Math.round(clock.at), count)
      render(h(Component, props), host)
    }
    draw()
    timeline.to(clock,{at:count,duration,ease:'none',onUpdate:draw})
  } catch (error) {
    host.dataset.error = (error as Error).message
    host.textContent = '动效数据有误。' + host.dataset.error
    timeline.set({}, {}, duration)
  }
  ;(window as any).__timelines = {root:timeline}
}
