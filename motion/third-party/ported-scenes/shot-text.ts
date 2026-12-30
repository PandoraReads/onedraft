let value: string | undefined
export function setShotCaption(caption: unknown) {
  value = typeof caption === 'string' ? caption : undefined
}
export function shotText(original: string) {
  return value ?? original
}
