# VeriCite Frontend Architecture & UI Audit

**Stack:** React 18, TypeScript 5.6, Vite 6, TailwindCSS 3.4, Lucide React, Geist / JetBrains Mono fonts.  
**Auditor:** Senior Frontend Engineer & UI/UX Specialist.  
**Status:** Audit & Defect Documentation Only. No code modifications applied.  
**Evidence Ledger:** Cross-referenced against [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md)

---

## 1. Executive Summary

The VeriCite frontend exhibits a clean, modern aesthetic utilizing a dark-mode palette, glassmorphic card containers, and curated typographic hierarchy. However, beneath the visual layer lie critical layout bugs, API integration contract mismatches, and progress tracking defects:

1. **IntegrityRing Layout Bug (P1) [[FIND-06](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-06)]:** The circular progress badge completely overflows its SVG boundary when rendered at `size={44}` in Document card grids.
2. **API Contract Mismatch (P1) [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04)]:** Frontend `api.getDocument(id)` calls `GET /documents/${id}`, but backend exposes only `GET /documents` and `GET /reports/{id}`, resulting in HTTP 404/405 errors.
3. **Upload Progress Freezing (P1) [[FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05)]:** Real backend mode ignores the upload progress callback. The UI stays frozen at 15% for minutes during analysis.
4. **Volatile Mock State (P2) [[FIND-10](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-10)]:** The mock API layer fails to persist newly uploaded documents into `mockDocuments`, causing newly analyzed essays to disappear on list refresh.
5. **Hardcoded User Identity (P2) [[FIND-11](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-11)]:** Application shell greeting hardcodes `mockCurrentUser` ("Vo") rather than reflecting authenticated session data.
6. **Zero Test Automation:** The frontend package contains no unit test framework (Vitest/Jest), no component testing library, and no end-to-end testing suite (Playwright).

---

## 2. IntegrityRing Circular Score Bug Deep-Dive [[FIND-06](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-06)]

### Symptom & Observed Defect:
On the Documents page (`/documents`), when cards are viewed in the default Grid mode, the integrity score badge rendered in the card footer displays numbers (e.g. `0%`, `100%`) and an uppercase "SCORE" label that physically spill and misalign outside the circular SVG boundary.

```
       Visual Representation of Bug at size={44}:

            ┌───────────────┐
         ┌──┤   ┌───────┐   ├──┐
        │   │   │  0%   │   │   │  <-- text-2xl (24px) spills vertically
        │   │   │ SCORE │   │   │  <-- "SCORE" subtitle bleeds outside
         └──┤   └───────┘   ├──┘
            └───────────────┘
```

### Forensic Code Inspection:

1. **Invocation in `frontend/src/pages/Documents.tsx` line 241:**
   ```tsx
   <IntegrityRing score={doc.integrityScore} size={44} strokeWidth={4} />
   ```
2. **Implementation in `frontend/src/components/analysis/IntegrityRing.tsx` lines 9–13, 80–88:**
   ```tsx
   export const IntegrityRing: React.FC<IntegrityRingProps> = ({
     score,
     size = 120,
     strokeWidth = 10,
   }) => {
     ...
     {/* Center text */}
     <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
       <span className="stat-number text-2xl" style={{ color: theme.text }}>
         {animatedScore}%
       </span>
       <span className="text-2xs font-medium uppercase tracking-wider mt-0.5" style={{ color: 'var(--text-xmuted)' }}>
         Score
       </span>
     </div>
   ```
3. **Geometric & Mathematical Analysis:**
   - Container size: $44\text{px} \times 44\text{px}$.
   - Stroke width: $4\text{px}$.
   - Radius $r = (44 - 4) / 2 = 20\text{px}$.
   - **Usable Inner Diameter:** $20\text{px} \times 2 - 4\text{px} = 36\text{px}$.
   - **Inner Content Box:**
     - `.stat-number.text-2xl`: Font size is `24px` ($1.5\text{rem}$), line height is `32px` ($2\text{rem}$).
     - `.text-2xs`: Font size is `10px`, line height is `14px`.
     - Subtitle top margin: `0.125rem` ($2\text{px}$).
     - **Total Vertical Height Required:** $32\text{px} + 14\text{px} + 2\text{px} = \mathbf{48\text{px}}$.
   - **Overflow Ratio:** $\frac{48\text{px}}{36\text{px}} = 133\%$. The text element is $33\%$ taller than the internal diameter of the circle.

### Test Matrix across Values & Formats:

| Score Tested | Rendered String | Behavior at `size={120}` (Report) | Behavior at `size={96}` (ReportViewer) | Behavior at `size={44}` (Documents Grid) |
| :-: | :-: | :---: | :---: | :--- |
| **0%** | `"0%"` | Centered, clean | Centered, clean | **ESCAPES**: "0%" hits top boundary; "Score" clips bottom. |
| **1%** | `"1%"` | Centered, clean | Centered, clean | **ESCAPES**: Number clipped; label unreadable. |
| **25%** | `"25%"` | Centered, clean | Centered, clean | **ESCAPES**: Width 28px + 10px label exceeds padding. |
| **50%** | `"50%"` | Centered, clean | Centered, clean | **ESCAPES**: Digits overflow vertically. |
| **75%** | `"75%"` | Centered, clean | Centered, clean | **ESCAPES**: Digits overflow vertically. |
| **99%** | `"99%"` | Centered, clean | Centered, clean | **ESCAPES**: Two digits + `%` fills entire 36px width. |
| **100%**| `"100%"` | Centered, clean | Centered, clean | **SEVERE OVERFLOW**: 4 characters (`"100%"`) extend horizontally beyond circle edges. |

### Recommended Architectural Solution (Refactor Phase):
Do not hardcode font classes. Compute typography dynamically from `size`:
```tsx
const isMini = size <= 50;
const isMedium = size > 50 && size <= 90;

const fontClass = isMini ? 'text-[11px] leading-none font-bold' : isMedium ? 'text-lg' : 'text-2xl';
const showSubtitle = !isMini;
```

---

## 3. Upload Progress Tracking Discrepancy [[FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05)]

In `frontend/src/services/api.ts` lines 129–169:

### Mock Mode Branch (`USE_MOCK = true`):
Progress callback `onStepChange(step, percent)` is actively driven through 4 simulated stages:
- `onStepChange?.('extract', 25)` after 700ms.
- `onStepChange?.('verify', 55)` after 900ms.
- `onStepChange?.('compare', 80)` after 800ms.
- `onStepChange?.('report', 100)` after 500ms.
The UI smoothly animates through each stage in the modal.

### Real Backend Mode Branch (`USE_MOCK = false`):
```typescript
const formData = new FormData();
formData.append('file', file);
const response = await fetch(`${API_BASE_URL}/documents/upload`, {
  method: 'POST',
  body: formData,
});
if (!response.ok) throw new Error('Upload analysis failed');
return response.json();
```
- **The Defect:** `onStepChange` is completely ignored.
- In `Documents.tsx:63` and `Dashboard.tsx:51`, the component initializes progress to 15% (`setAnalysisProgress(15)`).
- Because the backend upload call blocks synchronously for 100–220+ seconds, the UI progress bar sits frozen at 15% with a spinning indicator until the entire HTTP request completes, giving the user the impression that the server has stalled.

---

## 4. API Contract & Integration Audit

### 1. Document Entity Mismatch [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04)]
- In `services/api.ts:85-93`:
  ```typescript
  async getDocument(id: string): Promise<DocumentItem | undefined> {
    ...
    const response = await fetch(`${API_BASE_URL}/documents/${id}`);
    ...
  }
  ```
- Backend `backend/app/api/v1/endpoints/analysis.py` defines `GET /documents` (list) but has **no route for `GET /documents/{id}`**.
- When `USE_MOCK=false`, invoking `getDocument` returns HTTP 404/405.

### 2. Mock State Volatility [[FIND-10](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-10)]
- In `services/api.ts:150-159`: Uploading in mock mode creates a simulated report with `id: rep-${Date.now()}`.
- However, the function fails to push a new item to `mockDocuments`. Navigating back to `/documents` causes the uploaded essay to vanish.

### 3. Hardcoded User Header [[FIND-11](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-11)]
- `Dashboard.tsx:74` hardcodes `{mockCurrentUser.name.split(' ')[0]}`.
- `MainLayout.tsx:15` directly imports `mockCurrentUser`.
- Neither component consumes dynamic authentication session state from `/auth/me`.

---

## 5. Responsive Design & Accessibility Audit

| Area | Audit Finding | Severity | Recommendation |
| :--- | :--- | :---: | :--- |
| **Mobile Breakpoints** | Dashboard and Documents grids collapse cleanly to single-column on `<640px`. Mobile header menu works well. | Passed | Maintain existing Tailwind responsive prefixes. |
| **Long Filenames** | Document cards apply `.truncate`, but tooltips (`title={doc.filename}`) are missing on some elements, truncating long student names. | P3 | Add tooltip or full name popup on hover. |
| **Color Contrast** | Text muted (`var(--text-xmuted)`) on dark backgrounds measures ~3.8:1 contrast ratio, slightly below WCAG AA (4.5:1). | P3 | Adjust `--text-xmuted` from `#52525b` to `#71717a`. |
| **Keyboard Navigation**| Modal components catch ESC key and click-outside, but table rows lack full `aria-expanded` attributes on citation drawers. | P3 | Add standard ARIA drawer tags. |

---

## 6. Frontend Test Coverage Audit

- **Test Suite Status:** **0 Tests (0% Coverage)**.
- **Tooling:** No test runner configured in `package.json`.
- **Target Strategy:**
  - Install `vitest` + `@testing-library/react` for component and typography regression tests.
  - Install `@playwright/test` for E2E user workflow tests (Upload PDF $\to$ Progress Modal $\to$ Report View $\to$ Documents List).
