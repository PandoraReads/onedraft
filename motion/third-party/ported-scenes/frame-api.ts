import {createContext, h} from 'preact'
import type {ComponentChildren} from 'preact'
import {useContext} from 'preact/hooks'
import {useCurrentFrame as nativeFrame, useVideoConfig as nativeConfig, Easing as nativeEasing} from '../remocn-native/frame-api'
export * from '../remocn-native/frame-api'

const location = createContext<number | null>(null)
let width = 1920
let height = 1080
export const setSize = (w: number, h: number) => {width = w; height = h}
export const useCurrentFrame = () => useContext(location) ?? nativeFrame()
export const useVideoConfig = () => ({...nativeConfig(), width, height})
export const Easing = {...nativeEasing, ease: nativeEasing.bezier(.42,0,1,1),
  bezierFn: nativeEasing.bezier,
}

export function Sequence({from = 0, durationInFrames = Infinity, layout, children}:
  {from?: number, durationInFrames?: number, layout?: string, children?: ComponentChildren}) {
  const frame = useCurrentFrame() - from
  if (frame < 0 || frame >= durationInFrames) return null
  const contents = layout === 'none' ? children
    : h('div', {style:{position:'absolute',inset:0,display:'flex',flexDirection:'column'}}, children)
  return h(location.Provider, {value: frame}, contents)
}

export function Freeze({frame, children}: {frame: number, children?: ComponentChildren}) {
  return h(location.Provider, {value: frame}, children)
}

// Native capture already awaits rendering through ODSeek.
export const delayRender = () => 0
export const continueRender = (_handle: number) => {}
