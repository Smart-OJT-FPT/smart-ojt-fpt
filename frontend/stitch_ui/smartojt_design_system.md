---
name: "SmartOJT Design System"
description: "Warm academic-enterprise light-mode design system for FPT University HCM SmartOJT platform, built around FPT Orange (#F37021), Warm Space Canvas (#FFFCF9), and crisp Arial typography."
---

## Overview

SmartOJT is the OJT Management & AI-Assisted Placement System for FPT University HCM. The visual atmosphere is warm, bright, structured, and trustworthy — combining the warm cream canvas (`#FFFCF9`) of `aithucchien.learnharness.org` with the crisp white card surfaces (`#FFFFFF`), high-contrast charcoal ink (`#17141F`), and FPT Orange (`#F37021` / `#C2410C`) accents of `voting-veteran.vercel.app` and the official FPT Education brand identity.

- **Density:** 4 / 10 — Airy, generous whitespace (`16px–24px` gaps) designed for 3-second visual scanning.
- **Variance:** 3 / 10 — Structured, predictable, symmetric layouts for administrative and application workflows.
- **Motion:** 4 / 10 — Subtle tactile feedback (`150ms–200ms`).
- **Two Mandatory Rules:**
  1. **Anti-Text-Clutter:** Single-line page titles, concise 1-sentence subtitles (`<= 12` words), max 3–4 data points per list card, no explanatory paragraphs on operational screens.
  2. **Single-Responsibility Screen:** Each screen (`SCR-01`..`SCR-32`) serves strictly its assigned primary function without cross-screen feature bloat.

## Colors

The palette pairs warm cream and pure white surfaces with deep charcoal ink and FPT's signature orange, blue, and green brand accents. Semantic status colors (`success`, `warning`, `error`, `info`) are reserved strictly for operational states and validation feedback.

```yaml
colors:
  surface-canvas: "#FFFCF9"
  surface-app: "#FAFAFA"
  surface: "#FFFFFF"
  surface-subtle: "#F6F7F9"
  on-surface: "#17141F"
  on-surface-body: "#1F2937"
  on-surface-secondary: "#4B5563"
  on-surface-muted: "#6B7280"
  border-warm: "#ECE4DC"
  border-hairline: "#E7E9EE"
  border-steel: "#D8DCE3"
  fpt-orange: "#F37021"
  fpt-orange-soft: "#F7863B"
  primary: "#C2410C"
  on-primary: "#FFFFFF"
  primary-tint: "#FFF4EC"
  on-primary-tint: "#C2410C"
  primary-peach: "#FFEADB"
  primary-border: "#FFD9BF"
  fpt-blue: "#0B5FB0"
  fpt-green: "#1F9D48"
  success: "#15803D"
  success-bg: "#ECFDF3"
  success-border: "#BBF0CF"
  warning: "#92400E"
  warning-bg: "#FFFBEB"
  warning-border: "#FDE68A"
  error: "#B42318"
  error-bg: "#FEF3F2"
  error-border: "#FECDCA"
  info: "#2563EB"
  info-bg: "#F1F6FF"
  info-border: "#DBE7FF"
```

## Typography

All UI elements use **Arimo** (the metrically compatible Google Font substitute for **Arial**, since Arial is a system font not hosted on Google Fonts) for clean, consistent legibility across academic and enterprise portals, with **Cousine** (the metrically compatible Google Font substitute for **Courier New**) reserved exclusively for student codes, config keys, or technical identifiers. Tabular numerals (`tabular-nums`) are applied to KPIs, quotas, and countdown timers.

```yaml
typography:
  display-lg:
    fontFamily: "Arimo"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.015em
  headline-lg:
    fontFamily: "Arimo"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 30px
    letterSpacing: -0.015em
  headline-md:
    fontFamily: "Arimo"
    fontSize: 20px
    fontWeight: 700
    lineHeight: 26px
  headline-sm:
    fontFamily: "Arimo"
    fontSize: 16px
    fontWeight: 700
    lineHeight: 22px
  body-lg:
    fontFamily: "Arimo"
    fontSize: 15px
    fontWeight: 400
    lineHeight: 22px
  body-md:
    fontFamily: "Arimo"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
  label-lg:
    fontFamily: "Arimo"
    fontSize: 14px
    fontWeight: 700
    lineHeight: 20px
  label-md:
    fontFamily: "Arimo"
    fontSize: 13px
    fontWeight: 700
    lineHeight: 18px
  label-sm:
    fontFamily: "Arimo"
    fontSize: 12px
    fontWeight: 700
    lineHeight: 16px
    letterSpacing: 0.04em
  mono-sm:
    fontFamily: "Cousine"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
```

## Layout & Spacing

The system uses a **Centered Card Layout** (`max-width: 440px` to `640px`) for Auth/Public shells (`SCR-01`, `SCR-02`, `SCR-14`) and a **Fixed-Max-Width Grid** (`1280px` for Student/Recruiter, `1360px` for Admin) for Authenticated Workspace shells. Mobile (`360px–767px`) collapses grids to 1 column with minimum `44px × 44px` touch targets.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 48px
  page-margin: 20px
```

## Elevation & Depth

Hierarchy is communicated through subtle warm borders (`1px solid #ECE4DC` or `#E7E9EE`) combined with soft, diffused ambient shadows (`0 1px 2px rgba(16,24,40,0.04), 0 8px 24px -6px rgba(16,24,40,0.06)`). Sticky topbars (`68px`) use translucent white (`rgba(255,255,255,0.88)`) with a `1px` bottom hairline border. Auth pages feature a subtle warm top radial glow (`#FFF4EC`) over `#FFFCF9`.

## Shapes

Rounded corners follow a clean, approachable geometric scale: `10px` for buttons and form inputs, `14px` for tables and filter bars, `16px–20px` for elevated cards and auth containers, and `9999px` for status pills and segmented tabs.

```yaml
rounded:
  sm: 6px
  DEFAULT: 10px
  md: 14px
  lg: 16px
  xl: 20px
  full: 9999px
```

## Motion & Micro-interaction

Interactions are crisp and understated (`150ms–200ms`) with a smooth deceleration curve (`cubic-bezier(0.22, 1, 0.36, 1)`). Primary buttons shift `1px` on active press; nothing loops or animates decoratively.

```yaml
motion:
  state-change:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.22, 1, 0.36, 1)
  surface-enter:
    duration: 200ms
    delay: 0ms
    timingFunction: cubic-bezier(0.22, 1, 0.36, 1)
```

## Voice & Content Strategy

All interface copy is in clear, direct Vietnamese matching FPT University academic-enterprise terminology. Action buttons use specific verb phrases (`"Đăng nhập"`, `"Cập nhật mật khẩu"`, `"Xác nhận đổi mật khẩu"`). Error messages are inline, specific, and preserve user input.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Tabs** → `@components/tabs.html` — `tabs-horizontal`, `tabs-with-icon`

## Do's and Don'ts

- **Do** use `Arial` across 100% of UI elements (`"Courier New"` only for codes/MSSV).
- **Do** style all primary CTA buttons with `bg-fpt-orange` (`#F37021`, hover `bg-fpt-orange-soft` `#F7863B`) and white text (`text-on-primary`).
- **Do** include the official tri-color FPT Education logo (`F` `#0B5FB0`, `P` `#F37021`, `T` `#1F9D48`) + vertical divider + `SmartOJT` in every header and centered above auth card titles.
- **Do** keep `SCR-01` strictly to 2 tabs (`Google` and `FEID (Sinh viên)`) with NO self-registration or forgot-password links.
- **Don't** use pure black (`#000000`), neon purple/cyan gradients, or dark mode by default.
- **Don't** use `Inter`, `Roboto`, `Times New Roman`, `Georgia`, or decorative emojis as icons.
- **Don't** add text walls, multi-sentence explanations, or cross-screen features.
