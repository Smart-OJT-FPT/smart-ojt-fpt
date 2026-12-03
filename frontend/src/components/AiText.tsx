import React from 'react'

export function AiSummaryList({ text, className = '' }: { text?: string | null; className?: string }) {
  if (!text?.trim()) return null
  const items = text
    .split(/(?<=[.!?])\s+|\n+/)
    .map((s) => s.replace(/^[-•*]\s*/, '').trim())
    .filter(Boolean)

  if (items.length <= 1) {
    return <p className={`font-body text-body-md text-on-surface-secondary leading-relaxed ${className}`}>{text.trim()}</p>
  }

  return (
    <ul className={`flex flex-col gap-1.5 list-disc pl-4 font-body text-body-md text-on-surface-secondary leading-relaxed ${className}`}>
      {items.map((sentence, idx) => (
        <li key={idx}>{sentence}</li>
      ))}
    </ul>
  )
}

const STAR_REGEX =
  /(?:^|[•,;]\s*|\s+)(Tình huống\s*\(Situation\)|Nhiệm vụ\s*\(Task\)|Hành động\s*\(Action\)|Kết quả\s*\(Result\)|Situation|Task|Action|Result)\s*:\s*([\s\S]*?)(?=(?:[•,;]\s*|\s+)(?:Tình huống\s*\(Situation\)|Nhiệm vụ\s*\(Task\)|Hành động\s*\(Action\)|Kết quả\s*\(Result\)|Situation|Task|Action|Result)\s*:|$)/gi

export function AiTipItem({ text }: { text: string }) {
  const starMatches = [...String(text).matchAll(STAR_REGEX)]
  if (starMatches.length === 1) {
    const m = starMatches[0]
    return (
      <li className="font-body text-body-md text-on-surface-secondary leading-relaxed">
        <strong className="font-semibold text-on-surface">{m[1].trim()}:</strong>{' '}
        <span>{m[2].replace(/[,;]\s*$/, '').trim()}</span>
      </li>
    )
  }
  if (starMatches.length >= 2) {
    return (
      <ul className="flex flex-col gap-1.5 border-l-2 border-primary/40 pl-3 font-body text-body-md text-on-surface-secondary">
        {starMatches.map((m, mi) => (
          <li key={mi} className="leading-relaxed">
            <strong className="font-semibold text-on-surface">{m[1].trim()}:</strong>{' '}
            <span>{m[2].replace(/[,;]\s*$/, '').trim()}</span>
          </li>
        ))}
      </ul>
    )
  }
  return <li className="font-body text-body-md text-on-surface-secondary leading-relaxed">{text}</li>
}
