# VeriCite Frontend — UI Change Documentation

> **Phiên bản:** Redesign v2.0  
> **Ngày:** 2026-09-18  
> **Phạm vi:** Toàn bộ giao diện — Design System, Layout, Pages, Components, Theme

---

## Mục lục

1. [Tổng quan](#1-tổng-quan)
2. [Design System](#2-design-system)
   - 2.1 [Typography](#21-typography)
   - 2.2 [Color Palette](#22-color-palette)
   - 2.3 [Spacing & Shape](#23-spacing--shape)
   - 2.4 [Motion & Animation](#24-motion--animation)
3. [Cấu trúc file](#3-cấu-trúc-file)
4. [CSS Variables Reference](#4-css-variables-reference)
5. [Component API](#5-component-api)
   - 5.1 [Button](#51-button)
   - 5.2 [Input](#52-input)
   - 5.3 [Card](#53-card)
   - 5.4 [Badge](#54-badge)
   - 5.5 [Modal](#55-modal)
   - 5.6 [StatCard](#56-statcard)
   - 5.7 [EmptyState](#57-emptystate)
   - 5.8 [ProgressBar](#58-progressbar)
6. [Specialized Components](#6-specialized-components)
   - 6.1 [IntegrityRing](#61-integriTyring)
   - 6.2 [FileUpload](#62-fileupload)
   - 6.3 [CitationBadge](#63-citationbadge)
   - 6.4 [CitationTable](#64-citationtable)
   - 6.5 [CitationDetailDrawer](#65-citationdetaildrawer)
   - 6.6 [AnalysisProgressModal](#66-analysisprogressmodal)
7. [Layout](#7-layout)
   - 7.1 [MainLayout](#71-mainlayout)
   - 7.2 [AuthLayout](#72-authlayout)
8. [Pages](#8-pages)
   - 8.1 [Login](#81-login)
   - 8.2 [Register](#82-register)
   - 8.3 [Dashboard](#83-dashboard)
   - 8.4 [Documents](#84-documents)
   - 8.5 [AnalysisReport](#85-analysisreport)
   - 8.6 [History](#86-history)
   - 8.7 [Settings](#87-settings)
9. [Theme System (Dark / Light)](#9-theme-system-dark--light)
10. [CSS Utility Classes](#10-css-utility-classes)
11. [Before / After Comparison](#11-before--after-comparison)

---

## 1. Tổng quan

VeriCite frontend đã được redesign hoàn toàn từ một dark-mode "AI purple glassmorphism" aesthetic sang một **Zinc-based editorial SaaS** aesthetic lấy cảm hứng từ Linear, Notion, và Vercel.

### Triết lý thiết kế (theo taste-skill)

| Nguyên tắc | Mô tả |
|-----------|-------|
| **Substance over style** | Mọi element đều có lý do tồn tại, không có decoration thừa |
| **Restraint** | Palette tối giản, chỉ dùng màu khi có ý nghĩa semantic |
| **Editorial** | Typography-first, generous whitespace, left-aligned content |
| **Functional beauty** | Animation chỉ để guide attention, không để impress |

### Packages thêm mới

```bash
npm install @fontsource/geist @fontsource/geist-mono @fontsource/jetbrains-mono
```

> **Lưu ý:** Do app chạy trong Docker container, fonts được load qua **Google Fonts CDN** thay vì `@fontsource`. Package đã cài nhưng không dùng trong môi trường container.

```css
/* index.css — dòng 1 */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@...');
```

---

## 2. Design System

### 2.1 Typography

| Role | Font | Weight | Size | Tracking |
|------|------|--------|------|----------|
| Body / UI | **DM Sans** | 400, 500 | 14px | normal |
| Headings | **DM Sans** | 600 | varies | -0.02em |
| Numbers / Data | **JetBrains Mono** | 400, 500 | varies | -0.04em |
| Labels / Caps | **DM Sans** | 500 | 10–11px | +0.08em |

**Trước:** Inter (body) + Outfit (headings) — generic, không có character riêng.  
**Sau:** DM Sans ≈ Geist — optical sizing, clean geometric, authentic SaaS feel.

### 2.2 Color Palette

#### Dark Mode (mặc định)

```
Background layers:
  --bg-base:       #09090b   ← canvas chính (gần đen thuần)
  --bg-surface:    #111113   ← sidebar, panel nền
  --bg-elevated:   #18181b   ← input fields, elevated elements
  --bg-card:       #1c1c1f   ← card backgrounds
  --bg-card-hover: #222226   ← card hover state

Borders (hairline):
  --border-subtle:  rgba(255,255,255,0.05)  ← most borders
  --border-default: rgba(255,255,255,0.09)  ← interactive borders
  --border-strong:  rgba(255,255,255,0.16)  ← focus, active
  --border-focus:   rgba(255,255,255,0.28)  ← input focus ring

Text:
  --text-primary:   #fafafa  ← headings, primary content
  --text-secondary: #a1a1aa  ← subtext, labels
  --text-muted:     #52525b  ← placeholder, icons
  --text-xmuted:    #3f3f46  ← metadata, timestamps
```

#### Light Mode

```
Background layers:
  --bg-base:       #ffffff
  --bg-surface:    #fafafa
  --bg-elevated:   #f4f4f5
  --bg-card:       #ffffff
  --bg-card-hover: #f9f9f9

Borders:
  --border-subtle:  rgba(0,0,0,0.06)
  --border-default: rgba(0,0,0,0.10)
  --border-strong:  rgba(0,0,0,0.18)
  --border-focus:   rgba(0,0,0,0.32)

Text:
  --text-primary:   #09090b
  --text-secondary: #52525b
  --text-muted:     #71717a
  --text-xmuted:    #a1a1aa
```

#### Semantic Status Colors

| Status | Dark Mode | Light Mode | Dùng cho |
|--------|-----------|------------|----------|
| **Verified** | `#4ade80` | `#16a34a` | Citations xác thực |
| **Suspicious** | `#fbbf24` | `#d97706` | Context mismatch |
| **Hallucinated** | `#f87171` | `#dc2626` | Nguồn bịa đặt |
| **Mismatch** | `#fb923c` | `#ea580c` | Metadata sai |
| **Unverifiable** | `#71717a` | `#71717a` | Không kiểm tra được |

**Trước:** Màu tím/indigo gradient (`#6366f1 → #3b82f6`) dùng cho accent chính.  
**Sau:** Accent chính là **trắng** (dark) / **đen** (light) — neutral, không lấn át data.

### 2.3 Spacing & Shape

```
Border radius:
  Buttons:     8px
  Inputs:      8px
  Cards:       12px
  Modals:      12px (rounded-xl)
  Tags/pills:  999px (rounded-full)

Sidebar width: 224px (w-56)
Top bar height: 48px (h-12)
Max content width: 72rem (max-w-6xl)
```

**Trước:** Bo tròn quá mức (24px, 32px) — trông toy-ish.  
**Sau:** Radius vừa phải (8–12px) — professional, editorial.

### 2.4 Motion & Animation

| Animation | Duration | Easing | Dùng cho |
|-----------|----------|--------|----------|
| `slide-up` | 220ms | spring `cubic-bezier(0.16,1,0.3,1)` | Modal, page enter |
| `slide-left` | 250ms | spring | Drawer slide-in |
| `fade-in` | 180ms | ease-out | Backdrop, overlays |
| `count-up` | 350ms | ease-out | StatCard numbers |
| `fill-bar` | 700ms | `cubic-bezier(0.4,0,0.2,1)` | ProgressBar segments |
| `ring-fill` | 900ms | `cubic-bezier(0.4,0,0.2,1)` | IntegrityRing SVG |
| `shimmer` | 1600ms | linear (infinite) | Skeleton loading |
| **Theme switch** | 180ms | ease | Background/color transitions |

**Trước:** Nhiều animation rối (`pulse-glow`, `float`) — distracting.  
**Sau:** Chỉ animation có ý nghĩa functional — guide user attention.

---

## 3. Cấu trúc file

```
src/
├── contexts/
│   └── ThemeContext.tsx        ← MỚI: Dark/Light theme provider
├── layouts/
│   ├── MainLayout.tsx          ← THAY ĐỔI: Sidebar redesign + theme toggle
│   └── AuthLayout.tsx          ← Không đổi (pass-through)
├── pages/
│   ├── Login.tsx               ← THAY ĐỔI: Split-screen editorial layout
│   ├── Register.tsx            ← THAY ĐỔI: Same split-screen
│   ├── Dashboard.tsx           ← THAY ĐỔI: Left-aligned, zinc table
│   ├── Documents.tsx           ← THAY ĐỔI: Underline tabs, grid/list
│   ├── AnalysisReport.tsx      ← THAY ĐỔI: Breadcrumb, structured grid
│   ├── History.tsx             ← THAY ĐỔI: Underline tabs, clean table
│   └── Settings.tsx            ← THAY ĐỔI: Border-t sections, white toggle
├── components/
│   ├── ui/
│   │   ├── Button.tsx          ← THAY ĐỔI: White primary, no gradient
│   │   ├── Input.tsx           ← THAY ĐỔI: Zinc palette, focus ring
│   │   ├── Card.tsx            ← THAY ĐỔI: No glassmorphism
│   │   ├── Badge.tsx           ← THAY ĐỔI: CSS badge-* classes
│   │   ├── Modal.tsx           ← THAY ĐỔI: Zinc-900, no blur
│   │   ├── StatCard.tsx        ← THAY ĐỔI: Mono numbers, minimal
│   │   ├── EmptyState.tsx      ← THAY ĐỔI: Clean minimal
│   │   └── ProgressBar.tsx     ← THAY ĐỔI: CSS var colors
│   ├── analysis/
│   │   ├── IntegrityRing.tsx   ← THAY ĐỔI: CSS vars, no glow filter
│   │   └── AnalysisProgressModal.tsx ← THAY ĐỔI: Zinc panel, clean steps
│   ├── citations/
│   │   ├── CitationBadge.tsx   ← THAY ĐỔI: Uses badge-* CSS classes
│   │   ├── CitationTable.tsx   ← THAY ĐỔI: Underline tabs, zinc table
│   │   └── CitationDetailDrawer.tsx ← THAY ĐỔI: Zinc surface, no blur
│   └── documents/
│       └── FileUpload.tsx      ← THAY ĐỔI: Minimal drop zone
├── index.css                   ← THAY ĐỔI TOÀN BỘ: Design system mới
├── tailwind.config.js          ← THAY ĐỔI: DM Sans, Zinc colors
└── App.tsx                     ← THAY ĐỔI: ThemeProvider wrapper
```

---

## 4. CSS Variables Reference

Tất cả components đều dùng CSS variables thay vì hardcoded hex. Không bao giờ dùng màu trực tiếp trong component — luôn dùng variables.

```css
/* Backgrounds */
style={{ background: 'var(--bg-base)' }}
style={{ background: 'var(--bg-surface)' }}
style={{ background: 'var(--bg-elevated)' }}
style={{ background: 'var(--bg-card)' }}

/* Borders */
style={{ border: '1px solid var(--border-subtle)' }}
style={{ border: '1px solid var(--border-default)' }}
style={{ borderBottom: '1px solid var(--border-subtle)' }}

/* Text */
style={{ color: 'var(--text-primary)' }}
style={{ color: 'var(--text-secondary)' }}
style={{ color: 'var(--text-muted)' }}
style={{ color: 'var(--text-xmuted)' }}

/* Status colors */
style={{ color: 'var(--status-verified)' }}
style={{ background: 'var(--status-verified-bg)' }}
style={{ border: '1px solid var(--status-verified-border)' }}
/* Tương tự: suspicious, hallucinated, mismatch, unverifiable */
```

---

## 5. Component API

### 5.1 Button

**File:** [`src/components/ui/Button.tsx`](file:///d:/veri-cite/frontend/src/components/ui/Button.tsx)

```tsx
<Button
  variant="primary" | "secondary" | "ghost" | "danger" | "outline"
  size="xs" | "sm" | "md" | "lg" | "xl"
  loading={boolean}
  leftIcon={<ReactNode />}
  rightIcon={<ReactNode />}
  disabled={boolean}
  id="unique-id"        // ← luôn cung cấp id cho các nút quan trọng
  onClick={handler}
>
  Label
</Button>
```

| Variant | Dark Mode | Light Mode | Dùng cho |
|---------|-----------|------------|----------|
| `primary` | bg trắng, text đen | bg đen, text trắng | CTA chính |
| `secondary` | bg zinc mờ, border | bg zinc mờ, border | Action phụ |
| `ghost` | transparent, text muted | transparent, text muted | Tertiary |
| `danger` | bg đỏ mờ, text đỏ | bg đỏ mờ, text đỏ | Xoá, destructive |

**Thay đổi so với cũ:**
- ❌ Xóa: `gradient`, `glow-shadow`, `pulse` animation
- ✅ Thêm: `btn-*` CSS classes (định nghĩa trong `index.css`)
- ✅ Loading spinner dùng `animate-spin-slow` thay `animate-spin`

---

### 5.2 Input

**File:** [`src/components/ui/Input.tsx`](file:///d:/veri-cite/frontend/src/components/ui/Input.tsx)

```tsx
<Input
  id="field-id"         // bắt buộc để label liên kết
  label="Display label"
  type="text" | "email" | "password" | "number"
  placeholder="..."
  value={state}
  onChange={handler}
  leftIcon={<Icon className="w-3.5 h-3.5" />}
  rightIcon={<Icon className="w-3.5 h-3.5" />}
  helper="Helper text"  // hiện dưới input
  error="Error message" // hiện đỏ, override helper
  disabled={boolean}
/>
```

**Thay đổi so với cũ:**
- ✅ Thêm `label`, `helper`, `error` props — không cần wrapper ngoài
- ✅ Focus ring: `box-shadow: 0 0 0 3px rgba(255,255,255,0.06)` thay glow xanh
- ✅ `color-scheme` adaptive theo theme

---

### 5.3 Card

**File:** [`src/components/ui/Card.tsx`](file:///d:/veri-cite/frontend/src/components/ui/Card.tsx)

```tsx
<Card
  variant="default" | "flat" | "inset"
  padding="none" | "sm" | "md" | "lg"
  hoverable={boolean}
  onClick={handler}
  glow="none" | "verified" | "suspicious" | "hallucinated"
  className="..."
>
  content
</Card>
```

| Variant | Background | Border |
|---------|-----------|--------|
| `default` | `--bg-card` | `--border-subtle`, hover → `--border-default` |
| `flat` | `--bg-surface` | `--border-subtle` (no hover) |
| `inset` | `rgba(255,255,255,0.02)` | `--border-subtle` |

**Thay đổi so với cũ:**
- ❌ Xóa: `backdrop-filter: blur()`, `box-shadow: glow-*`
- ✅ Thêm: `variant` prop, `glow` prop cho semantic border color

---

### 5.4 Badge

**File:** [`src/components/ui/Badge.tsx`](file:///d:/veri-cite/frontend/src/components/ui/Badge.tsx)

```tsx
<Badge
  variant="neutral" | "verified" | "suspicious" | "hallucinated" | "mismatch" | "unverifiable"
  size="sm" | "md"
>
  Label
</Badge>
```

Badge sử dụng CSS classes `.badge-*` định nghĩa trong `index.css` — tự động adapt sang light mode.

---

### 5.5 Modal

**File:** [`src/components/ui/Modal.tsx`](file:///d:/veri-cite/frontend/src/components/ui/Modal.tsx)

```tsx
<Modal
  isOpen={boolean}
  onClose={handler}
  title="Modal title"
  description="Optional subtitle"
  maxWidth="sm" | "md" | "lg" | "xl" | "2xl"
>
  {children}
</Modal>
```

**Thay đổi so với cũ:**
- ❌ Xóa: `backdropFilter: blur(8px)`, `border-radius: 20px`, `inset glow`
- ✅ Backdrop: solid `rgba(0,0,0,0.75)` — nhanh hơn, no performance cost
- ✅ Panel: `--bg-elevated` background, `border-radius: 12px`

---

### 5.6 StatCard

**File:** [`src/components/ui/StatCard.tsx`](file:///d:/veri-cite/frontend/src/components/ui/StatCard.tsx)

```tsx
<StatCard
  label="Total Citations"
  value={32}                    // animate count-up khi mount
  sublabel="3 essays analyzed"
  variant="default" | "verified" | "suspicious" | "hallucinated" | "mismatch"
  icon={<Icon className="w-4 h-4" />}
/>
```

**Thay đổi so với cũ:**
- ❌ Xóa: colored background + glow shadow theo variant
- ✅ Tất cả variant đều dùng `card-flat` background — màu chỉ xuất hiện ở số và icon
- ✅ Number font: `stat-number` class (JetBrains Mono, `letter-spacing: -0.04em`)
- ✅ Count-up animation: 500ms thay 600ms

---

### 5.7 EmptyState

**File:** [`src/components/ui/EmptyState.tsx`](file:///d:/veri-cite/frontend/src/components/ui/EmptyState.tsx)

```tsx
<EmptyState
  icon={<FileText className="w-7 h-7" />}
  title="No documents found"
  description="Upload a student essay to start."
  actionLabel="Upload essay"
  onAction={handler}
/>
```

**Thay đổi so với cũ:**
- ❌ Xóa: `animate-float` (bouncing icon — gimmicky)
- ✅ Icon container: flat zinc square với `border: 1px solid var(--border-subtle)`
- ✅ Action button dùng `btn-secondary` + `Plus` icon tự động

---

### 5.8 ProgressBar

**File:** [`src/components/ui/ProgressBar.tsx`](file:///d:/veri-cite/frontend/src/components/ui/ProgressBar.tsx)

```tsx
// Simple bar
<ProgressBar value={75} size="xs" | "sm" | "md" animated={boolean} />

// Segmented bar (AnalysisReport)
<ProgressBar
  value={0}
  size="sm"
  showLabel={true}
  segments={[
    { value: 27, color: 'bg-emerald-500', label: 'Verified' },
    { value: 4,  color: 'bg-amber-500',   label: 'Suspicious' },
    { value: 1,  color: 'bg-rose-500',    label: 'Hallucinated' },
  ]}
/>
```

**Thay đổi so với cũ:**
- ❌ Xóa: `linear-gradient(90deg, #3b82f6, #6366f1)` blue gradient
- ✅ Track: `var(--border-subtle)` thay `rgba(255,255,255,0.06)`
- ✅ Segment colors map sang CSS variables (theme-aware)

---

## 6. Specialized Components

### 6.1 IntegrityRing

**File:** [`src/components/analysis/IntegrityRing.tsx`](file:///d:/veri-cite/frontend/src/components/analysis/IntegrityRing.tsx)

```tsx
<IntegrityRing
  score={85}          // 0–100
  size={120}          // SVG size in px (default: 120)
  strokeWidth={10}    // arc thickness (default: 10)
/>
```

| Score range | Ring color | Label |
|-------------|-----------|-------|
| ≥ 80 | `--status-verified` (green) | Score |
| ≥ 65 | `--status-suspicious` (amber) | Score |
| ≥ 50 | `--status-suspicious` (amber) | Score |
| < 50 | `--status-hallucinated` (red) | Score |

**Thay đổi so với cũ:**
- ❌ Xóa: `filter: drop-shadow(0 0 8px ${color}30)` — glow effect
- ✅ Track: `var(--border-subtle)` thay `rgba(255,255,255,0.06)`
- ✅ Tất cả màu qua CSS variables — tự adapt light/dark
- ✅ Animation: 900ms ease-out cubic (giảm từ 1000ms)

---

### 6.2 FileUpload

**File:** [`src/components/documents/FileUpload.tsx`](file:///d:/veri-cite/frontend/src/components/documents/FileUpload.tsx)

```tsx
<FileUpload
  onAnalyze={(file: File) => void}
  isLoading={boolean}
/>
```

**Drag & Drop zones:**
- Idle: dashed border `var(--border-default)`, transparent bg
- Hover / drag-over: `var(--border-strong)`, `rgba(255,255,255,0.02)` tint
- File selected: compact card hiện file name + size + "Ready" badge

**Thay đổi so với cũ:**
- ❌ Xóa: large icon với blue blob background (`rgba(59,130,246,0.2)`)
- ❌ Xóa: `animate-ping` pulse ring khi drag
- ✅ Icon container: zinc square nhỏ, icon chuyển màu khi drag
- ✅ Capability tags thay feature chips (format: monospace pill)
- ✅ File info card: dùng `var(--bg-card)` thay glassmorphism

---

### 6.3 CitationBadge

**File:** [`src/components/citations/CitationBadge.tsx`](file:///d:/veri-cite/frontend/src/components/citations/CitationBadge.tsx)

```tsx
<CitationBadge
  status="VERIFIED" | "SUSPICIOUS" | "HALLUCINATED" | "METADATA_MISMATCH" | "UNVERIFIABLE"
  size="sm" | "md"
/>
```

**Thay đổi so với cũ:**
- ❌ Xóa: colored dot indicator (`.w-1.5.h-1.5.rounded-full`) — redundant với màu badge
- ✅ Dùng `.badge .badge-{status}` CSS classes — auto theme-aware

---

### 6.4 CitationTable

**File:** [`src/components/citations/CitationTable.tsx`](file:///d:/veri-cite/frontend/src/components/citations/CitationTable.tsx)

**Features:**
- Filter tabs: All / Verified / Suspicious / Hallucinated (underline style)
- Search: real-time filter theo marker, title, authors, DOI, citation text
- Sort: Default / Similarity score / Risk severity
- Similarity bar: inline mini bar với semantic color
- Row click: mở `CitationDetailDrawer`

**Thay đổi so với cũ:**
- ❌ Xóa: pill filter tabs với `bg-white/8` background
- ✅ Underline tabs: `border-bottom: 1px solid var(--text-primary)` khi active
- ✅ Table container: `border: 1px solid var(--border-subtle)` thay glass card
- ✅ Row hover: `rgba(255,255,255,0.025)` thay heavy highlight

---

### 6.5 CitationDetailDrawer

**File:** [`src/components/citations/CitationDetailDrawer.tsx`](file:///d:/veri-cite/frontend/src/components/citations/CitationDetailDrawer.tsx)

Drawer slide-in từ phải, hiện full details của một citation:

```
Sections:
├── Header: #index badge + CitationBadge + close button
├── Title + Authors + Venue
├── Verification grid (2×4): Source found / Author match / Title % / Semantic %
│   └── Similarity bar với threshold marker
├── Verdict note (màu theo status)
├── In-text claim blockquote
├── Source abstract OR database search attempts
└── Technical details (collapsible): API source, cosine scores, decision rule
```

**Thay đổi so với cũ:**
- ❌ Xóa: `backdropFilter: blur(6px)` backdrop
- ❌ Xóa: `rgba(13,18,30,0.98)` custom background
- ✅ Background: `var(--bg-surface)` — adapts to light/dark
- ✅ Tất cả màu qua CSS variables

---

### 6.6 AnalysisProgressModal

**File:** [`src/components/analysis/AnalysisProgressModal.tsx`](file:///d:/veri-cite/frontend/src/components/analysis/AnalysisProgressModal.tsx)

Hiện trong quá trình phân tích essay, blocking UI:

```
Steps (sequential):
1. Symbolic Parser      — Parse PDF, extract citations
2. Existence Validator  — Query CrossRef / Semantic Scholar / OpenAlex
3. Similarity Checker   — SBERT cosine similarity
4. Decision Engine      — Apply logic rules, compute score

States per step:
- Pending:   opacity 40%, số thứ tự
- Current:   border visible, spin icon
- Completed: green check, --status-verified color
```

**Thay đổi so với cũ:**
- ❌ Xóa: gradient header (`linear-gradient(90deg, rgba(59,130,246,0.15)...)`)
- ❌ Xóa: `boxShadow: '0 0 60px rgba(59,130,246,0.08)'` glow
- ✅ Panel: `var(--bg-elevated)` + `border: 1px solid var(--border-default)`
- ✅ Progress bar: `var(--text-secondary)` thay blue gradient

---

## 7. Layout

### 7.1 MainLayout

**File:** [`src/layouts/MainLayout.tsx`](file:///d:/veri-cite/frontend/src/layouts/MainLayout.tsx)

```
Layout structure:
├── [Mobile] Top bar (h-12, sticky)
│   ├── Brand (Shield icon + "VeriCite")
│   └── [Sun/Moon toggle] + [Hamburger]
├── Sidebar (w-56, fixed MD+)
│   ├── Brand header (h-12)
│   ├── Nav section label "MENU"
│   ├── NavItems: Dashboard / Documents / History / Settings
│   ├── Tech stack tags: CrossRef / Sem. Scholar / SBERT
│   ├── [Theme toggle button + pill]  ← MỚI
│   └── User card (avatar + name + role + logout)
└── Main content area
    └── <Outlet /> (max-w-6xl, px-5→10, py-7)
```

**Nav item states:**
```
Idle:    color: --text-muted,     background: transparent
Hover:   color: --text-secondary, background: rgba(255,255,255,0.04)
Active:  color: --text-primary,   background: rgba(255,255,255,0.07)
```

**Thay đổi so với cũ:**
- ❌ Xóa: glassmorphism sidebar (`backdrop-filter: blur`)
- ❌ Xóa: gradient brand icon (`linear-gradient(135deg, #667eea, #764ba2)`)
- ✅ Sidebar: `var(--bg-surface)` + `border-right: 1px solid var(--border-subtle)`
- ✅ Thêm theme toggle button với animated pill indicator
- ✅ Tech stack info section cuối sidebar

---

### 7.2 AuthLayout

**File:** [`src/layouts/AuthLayout.tsx`](file:///d:/veri-cite/frontend/src/layouts/AuthLayout.tsx)

Pass-through layout — Login/Register tự quản lý layout riêng. Không có thay đổi.

---

## 8. Pages

### 8.1 Login

**File:** [`src/pages/Login.tsx`](file:///d:/veri-cite/frontend/src/pages/Login.tsx)

```
Layout (split-screen, lg+):
├── Left panel (w-[420px], border-right)
│   ├── Brand (Shield + "VeriCite")
│   ├── Tagline: "Academic citation integrity, automated."
│   └── Tech list: CrossRef / Semantic Scholar / OpenAlex / SBERT
└── Right panel (flex-1)
    └── Form card (max-w-sm, animate-slide-up)
        ├── "Sign in" heading
        ├── Error alert (conditional)
        ├── Email input
        ├── Password input + "Forgot password?"
        ├── Submit button (full width)
        └── "No account? Create one" link

[Floating] Theme toggle button (top-right, absolute)
```

**Thay đổi so với cũ:**
- ❌ Xóa: centered card design với glassmorphism + ambient blobs
- ✅ Split-screen editorial layout (Linear/Stripe vibes)
- ✅ Left panel: typography-first branding, no illustration

---

### 8.2 Register

**File:** [`src/pages/Register.tsx`](file:///d:/veri-cite/frontend/src/pages/Register.tsx)

Tương tự Login nhưng form có thêm `Full name` field. Cùng split-screen layout, left panel nội dung khác.

---

### 8.3 Dashboard

**File:** [`src/pages/Dashboard.tsx`](file:///d:/veri-cite/frontend/src/pages/Dashboard.tsx)

```
Sections:
├── Page header (border-bottom)
│   ├── Greeting + user first name
│   ├── "Citation integrity checker for academic essays."
│   └── "All documents" button (right)
├── "Analyze essay" section
│   ├── Section label (uppercase, widest tracking)
│   ├── Dashed border with "PDF" tag
│   └── <FileUpload />
├── "Overview" section
│   └── 4-column StatCard grid
│       Total Citations / Verified / Suspicious / Hallucinated
└── "Recent analyses" section
    ├── Header + "View all" button
    └── Zinc table (last 5 documents)
        Columns: Document / Date / Citations / Verified / Flagged / Integrity% / Report link
```

**Thay đổi so với cũ:**
- ❌ Xóa: centered hero "AI Citation Verifier" heading
- ❌ Xóa: 3 ambient blur blobs (`radial-gradient`)
- ❌ Xóa: glassmorphism upload card
- ✅ Left-aligned page header với greeting
- ✅ Inline mini integrity bar trong table (width + color)
- ✅ Section labels với `border-top` divider line

---

### 8.4 Documents

**File:** [`src/pages/Documents.tsx`](file:///d:/veri-cite/frontend/src/pages/Documents.tsx)

```
Features:
├── Page header + "Upload essay" button
├── Controls row
│   ├── Filter tabs (underline): All / Completed / Processing / Failed
│   ├── Search input
│   └── Grid/List view toggle (icon buttons)
├── Grid view: 1→2→3 column responsive
│   └── Document cards với:
│       ├── File icon + filename + date/size
│       ├── Badge "Completed"
│       ├── 3-stat grid: Verified / Suspicious / Hallucinated
│       └── IntegrityRing (44px) + "Report" link
└── List view: divide-y table rows
    Columns: icon / name+meta / V/S/H numbers / score% / arrow

Upload Modal:
└── <Modal maxWidth="lg"> + <FileUpload />
```

**Thay đổi so với cũ:**
- ❌ Xóa: pill filter tabs với bg-white/8
- ✅ Underline filter tabs
- ✅ Grid card: không còn colored border, chỉ `--border-subtle`
- ✅ List view mới: lightweight `table-row` class

---

### 8.5 AnalysisReport

**File:** [`src/pages/AnalysisReport.tsx`](file:///d:/veri-cite/frontend/src/pages/AnalysisReport.tsx)

```
Sections:
├── Breadcrumb: ← Documents
├── Page header
│   ├── Filename (h1)
│   ├── Date + Engine version + Status badge
│   └── "Export PDF" button
├── Summary card (--bg-card, border)
│   ├── IntegrityRing (110px) + verdict text + explanation
│   ├── 3 status chips: Verified / Suspicious / Hallucinated
│   └── Proportional ProgressBar (segmented)
└── Citations section
    ├── Label + count badge
    ├── "Click row to view details" hint
    └── <CitationTable />

Drawer:
└── <CitationDetailDrawer /> (slide from right)
```

**Thay đổi so với cũ:**
- ❌ Xóa: large glass hero card với glow border
- ✅ `ArrowLeft` breadcrumb thay "Back" button
- ✅ Summary: flex layout — ring bên trái, chips bên phải

---

### 8.6 History

**File:** [`src/pages/History.tsx`](file:///d:/veri-cite/frontend/src/pages/History.tsx)

```
Features:
├── Page header
├── Controls: underline tabs + search input
│   Tabs: All / With anomalies / Clean
└── Table (--border-subtle container)
    Columns: Document / Date / Citations / Verified / Suspicious / Hallucinated / Score% / Report
```

**Thay đổi so với cũ:**
- ❌ Xóa: `class="glass rounded-2xl"` table container
- ❌ Xóa: blue-tinted file icon (`rgba(59,130,246,0.08)`)
- ✅ Zinc table container + `table-row` hover class

---

### 8.7 Settings

**File:** [`src/pages/Settings.tsx`](file:///d:/veri-cite/frontend/src/pages/Settings.tsx)

```
Sections (separated by border-top, NO glass cards):
├── Profile
│   └── Name + Email inputs (2-column grid)
├── Analysis
│   ├── Citation style: APA 7th / IEEE (radio cards)
│   └── Similarity threshold slider (0.20–0.80)
│       + threshold explanation note
└── Notifications
    ├── "Analysis completed" toggle
    └── "Email notifications" toggle

Save button (bottom right)
```

**Toggle component (local):**
```
Dark mode:  track = rgba(255,255,255,0.12),  thumb = var(--text-secondary)
Light mode: track = rgba(0,0,0,0.12),        thumb = var(--bg-base) [white]

Checked:    thumb slides to right, track = --text-primary
```

**Thay đổi so với cũ:**
- ❌ Xóa: glass cards cho mỗi section
- ❌ Xóa: blue accent (`rgba(59,130,246,0.08)`) section headers
- ✅ Sections separated bởi `border-top: 1px solid var(--border-subtle)`
- ✅ Toggle: màu trắng/đen thay blue (`bg-blue-600`)

---

## 9. Theme System (Dark / Light)

### Architecture

```
ThemeContext.tsx
└── ThemeProvider (bọc toàn bộ app)
    ├── State: 'dark' | 'light'
    ├── Persist: localStorage('vericite-theme')
    ├── Init: localStorage → prefers-color-scheme → 'dark'
    └── Effect: document.documentElement.setAttribute('data-theme', theme)

useTheme() hook:
  returns { theme, toggleTheme, isDark }
```

### Cách hoạt động

```html
<!-- Dark mode -->
<html data-theme="dark">

<!-- Light mode -->
<html data-theme="light">
```

```css
/* Mặc định (:root) = dark */
:root { --bg-base: #09090b; ... }

/* Override khi light */
[data-theme="light"] { --bg-base: #ffffff; ... }
```

Vì **tất cả** components dùng CSS variables thay hardcoded colors, chỉ cần đổi variables là toàn bộ UI thay đổi theo.

### Vị trí toggle button

| Trang | Vị trí | ID element |
|-------|--------|-----------|
| Dashboard / tất cả app pages | Sidebar (desktop), top bar (mobile) | `theme-toggle-btn`, `mobile-theme-toggle` |
| Login | Top-right corner (absolute) | `auth-theme-toggle` |
| Register | Top-right corner (absolute) | `register-theme-toggle` |

### Smooth transition

```css
/* index.css */
*, *::before, *::after {
  transition-property: background-color, border-color, color, fill, stroke, box-shadow;
  transition-duration: 0.18s;
  transition-timing-function: ease;
}
```

Khi toggle theme, tất cả elements fade smoothly trong 180ms.

---

## 10. CSS Utility Classes

Các classes được định nghĩa trong `@layer components` của `index.css`. Dùng trực tiếp trong JSX.

### Surface / Layout

| Class | Mô tả |
|-------|-------|
| `.card` | Surface card với hover transition |
| `.card-flat` | Flat card (sidebar items, stat cards) |
| `.card-inset` | Inset / recessed surface |
| `.sidebar` | Sidebar container |
| `.section-divider` | `border-top: 1px solid --border-subtle` |
| `.page-header` | `padding-bottom: 24px; border-bottom` |

### Navigation

| Class | Mô tả |
|-------|-------|
| `.nav-item` | Sidebar nav link — idle state |
| `.nav-item.active` | Active route state |

### Buttons (dùng qua Button component)

| Class | Tương ứng |
|-------|----------|
| `.btn` | Base button styles |
| `.btn-primary` | White bg (dark) / black bg (light) |
| `.btn-secondary` | Zinc bg + border |
| `.btn-ghost` | Transparent |
| `.btn-danger` | Red tinted |
| `.btn-sm` | `padding: 5px 11px, font-size: 12px` |
| `.btn-lg` | `padding: 10px 20px, font-size: 14px` |
| `.btn-xl` | `padding: 13px 26px, font-size: 15px` |

### Form

| Class | Mô tả |
|-------|-------|
| `.input-field` | Styled input / textarea |
| `.upload-zone` | Dashed border drop zone |

### Data / Status

| Class | Mô tả |
|-------|-------|
| `.badge` | Base badge pill |
| `.badge-verified` | Green badge |
| `.badge-suspicious` | Amber badge |
| `.badge-hallucinated` | Red badge |
| `.badge-mismatch` | Orange badge |
| `.badge-unverifiable` | Gray badge |
| `.badge-neutral` | Zinc badge |
| `.stat-number` | JetBrains Mono, `letter-spacing: -0.04em` |
| `.table-row` | Hover + border-bottom row |
| `.table-row-selected` | Selected row (left accent border) |

### Loading

| Class | Mô tả |
|-------|-------|
| `.skeleton` | Shimmer loading placeholder |

### Ring / IntegrityRing

| Class | Dùng cho |
|-------|---------|
| `.ring-excellent` | stroke: --status-verified |
| `.ring-good` | stroke: #60a5fa |
| `.ring-warn` | stroke: --status-suspicious |
| `.ring-critical` | stroke: --status-hallucinated |

---

## 11. Before / After Comparison

### Sidebar

| | Trước | Sau |
|-|-------|-----|
| Background | `rgba(10,13,20,0.95)` + blur | `var(--bg-surface)` solid |
| Brand icon | Gradient violet-purple | Zinc square + Shield icon |
| Nav items | Gradient bg khi active | Zinc bg, underline weight |
| Width | 260px | 224px (w-56) |
| Bottom | User info only | Theme toggle + user info |

### CTA Button

| | Trước | Sau |
|-|-------|-----|
| Dark primary | `linear-gradient(135deg, #667eea, #764ba2)` | `#fafafa` (white) |
| Light primary | N/A | `#09090b` (black) |
| Shadow | `box-shadow: 0 0 30px rgba(99,102,241,0.4)` | None |
| Hover | `translateY(-1px)` + glow | `translateY(-1px)` only |

### Cards

| | Trước | Sau |
|-|-------|-----|
| Background | `rgba(16,22,38,0.95)` | `var(--bg-card)` |
| Border | `rgba(255,255,255,0.1)` | `var(--border-subtle)` |
| Border radius | 20–24px | 12px |
| Shadow | `inset 0 1px 0 rgba(255,255,255,0.08)` | None |
| Blur | `backdrop-filter: blur(20px)` | None |

### Filter Tabs

| | Trước | Sau |
|-|-------|-----|
| Container | Pill group với `bg-white/4` bg | Flush với content |
| Active style | `bg-white/8` filled | `border-bottom: 1px solid` |
| Font | `font-semibold` | `font-medium` |

### Tables

| | Trước | Sau |
|-|-------|-----|
| Container | `class="glass rounded-2xl"` | `border: 1px solid --border-subtle; border-radius: 12px` |
| Header bg | None | `rgba(255,255,255,0.015)` |
| Row hover | Custom per-page | `.table-row` class |
| File icon | Blue-tinted | Zinc-tinted |

---

> **Kết luận:** Toàn bộ redesign loại bỏ ~100% glassmorphism, gradient backgrounds, và glow effects. Thay vào đó là một hệ thống phân lớp bề mặt rõ ràng (base → surface → elevated → card) dựa trên Zinc palette, kết hợp với CSS variables cho phép light/dark mode hoạt động hoàn toàn tự động.
