export interface Caption {
  text: string
  startMs: number
  endMs: number
  pageBreakAfter?: boolean
}

type Token = {text: string, fromMs: number, toMs: number}
export interface TikTokPage {
  text: string
  startMs: number
  durationMs: number
  tokens: Token[]
}

interface Options {
  captions: Caption[]
  combineTokensWithinMilliseconds: number
  breakOnSilenceAfterMilliseconds: number
}

// Adapt timed words to the page structure expected by the Remocn components.
export function createTikTokStyleCaptions(options: Options) {
  const {captions, combineTokensWithinMilliseconds: limit, breakOnSilenceAfterMilliseconds: silence} = options
  const groups = captions.reduce<Caption[][]>((pages, caption) => {
    const group = pages.at(-1)
    const previous = group?.at(-1)
    if (!group || !previous || previous.pageBreakAfter || caption.startMs - previous.endMs >= silence ||
        (caption.startMs - group[0].startMs >= limit && /^\s/.test(caption.text))) {
      return [...pages, [caption]]
    }
    return [...pages.slice(0, -1), [...group, caption]]
  }, [])
  const pages: TikTokPage[] = groups.map(group => ({
    text: group.map(word => word.text).join(''),
    startMs: group[0].startMs,
    durationMs: group[group.length - 1].endMs - group[0].startMs,
    tokens: group.map(word => ({text: word.text, fromMs: word.startMs, toMs: word.endMs}))
  }))
  return {pages}
}
