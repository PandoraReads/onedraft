const lengths = new Map<string, number>()

export function evolvePath(progress: number, data: string) {
  let length = lengths.get(data)
  if (length === undefined) {
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path')
    path.setAttribute('d', data)
    length = path.getTotalLength()
    lengths.set(data, length)
  }
  const visible = Math.min(1, Math.max(0, progress))
  return {strokeDasharray: length + ' ' + length, strokeDashoffset: String(length * (1 - visible))}
}
