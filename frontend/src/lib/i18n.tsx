import { createContext, ReactNode, useCallback, useContext, useEffect, useMemo, useState } from 'react'

export type Lang = 'vi' | 'en'

const LANG_KEY = 'smartojt_lang'

export function getCurrentLang(): Lang {
  try {
    const saved = localStorage.getItem(LANG_KEY)
    if (saved === 'en' || saved === 'vi') return saved
  } catch {
    // ignore storage errors
  }
  return 'vi'
}

export function trStatic(vi: string, en: string): string {
  return getCurrentLang() === 'en' ? en : vi
}

type I18nCtx = {
  lang: Lang
  setLang: (lang: Lang) => void
  toggleLang: () => void
  tr: (vi: string, en: string) => string
}

const Ctx = createContext<I18nCtx>({
  lang: 'vi',
  setLang: () => {},
  toggleLang: () => {},
  tr: (vi) => vi,
})

export function I18nProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>(getCurrentLang)

  const setLang = useCallback((next: Lang) => {
    setLangState(next)
    try {
      localStorage.setItem(LANG_KEY, next)
    } catch {
      // ignore storage errors
    }
  }, [])

  const toggleLang = useCallback(() => {
    setLang(lang === 'vi' ? 'en' : 'vi')
  }, [lang, setLang])

  const tr = useCallback((vi: string, en: string) => (lang === 'en' ? en : vi), [lang])

  useEffect(() => {
    document.documentElement.lang = lang
  }, [lang])

  const value = useMemo(() => ({ lang, setLang, toggleLang, tr }), [lang, setLang, toggleLang, tr])

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>
}

export const useI18n = () => useContext(Ctx)

/** Nút chuyển đổi ngôn ngữ VI / EN gọn nhẹ cho màn hình đăng nhập & public. */
export function LangSwitch({ className = '' }: { className?: string }) {
  const { lang, setLang, tr } = useI18n()
  return (
    <div
      role="group"
      aria-label={tr('Chọn ngôn ngữ', 'Select language')}
      className={`inline-flex items-center p-0.5 rounded-md bg-surface-subtle border border-border-hairline ${className}`}
    >
      {(['vi', 'en'] as const).map((code) => {
        const active = lang === code
        return (
          <button
            key={code}
            type="button"
            onClick={() => setLang(code)}
            aria-pressed={active}
            className={`h-8 px-2.5 rounded-sm font-label text-label-md transition-colors duration-state-change focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary ${
              active
                ? 'bg-surface text-primary shadow-sm border border-border-hairline'
                : 'text-on-surface-muted hover:text-on-surface border border-transparent'
            }`}
          >
            {code.toUpperCase()}
          </button>
        )
      })}
    </div>
  )
}
