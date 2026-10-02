# VeriCite Frontend Architecture & UI Audit

**Stack:** React 18, TypeScript 5.6, Vite 6, TailwindCSS 3.4, Lucide React, Geist / JetBrains Mono fonts.  
**Auditor:** Senior Frontend Engineer & UI/UX Specialist.  
**Status:** Audit & Architecture Documentation (Updated with Hotfix Resolutions).  
**Evidence Ledger:** Cross-referenced against [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md)

---

## 1. Executive Summary

The VeriCite frontend exhibits a clean, modern aesthetic utilizing a dark-mode palette, glassmorphic card containers, and curated typographic hierarchy. Recent updates have addressed several of the prominent UI defects and contract mismatches:

- ✅ **IntegrityRing Layout Overflow Resolved [[FIND-06](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-06)]:** Typography dynamically scales based on container `size`; the "Score" subtitle is hidden when `size < 60`, eliminating text blowout on Document card badges.
- ✅ **API Contract Mismatch Resolved [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04)]:** Backend implemented `GET /documents/{document_id}`, making frontend `api.getDocument(id)` calls succeed.
- ✅ **Mock State Persistence Resolved [[FIND-10](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-10)]:** `uploadAndAnalyze` mock branch now pushes newly analyzed essays to `mockDocuments` and registers them in `mockReports`.
- ✅ **Dynamic User Session Resolved [[FIND-11](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-11)]:** Dashboard greeting and Shell navigation dynamically load user data from `api.getCurrentUser()`.
- 🔴 **Remaining Core UX Issue [[FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05)]:** In real backend mode, `uploadAndAnalyze` bypasses `onStepChange`. The upload modal progress bar sits frozen at 15% for the duration of the request.
- 🔴 **Testing Gap:** 0% automated frontend test coverage (no Vitest or Playwright suites configured).

---

## 2. IntegrityRing Circular Score Bug & Resolution [[FIND-06](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-06) - FIXED]

### Symptom & Geometric Defect in v2.0:
When rendered at `size={44}`, `strokeWidth={4}` on Document grid cards:
- Container Inner Usable Diameter: $44\text{px} - 2 \times 4\text{px} = 36\text{px}$.
- Original unscaled content height: `text-2xl` (font 24px, line-height 32px) + `text-2xs` "Score" (14px) + margin (2px) = $48\text{px}$ (133% of inner diameter).
- Visual Result: Score numbers and "SCORE" label bled outside the SVG arc boundary.

### Implemented Resolution ([IntegrityRing.tsx:80-102](file:///c:/Project/DACNTT/veri-cite/frontend/src/components/analysis/IntegrityRing.tsx#L80-L102)):
```tsx
{/* Center text — scales with size prop */}
<div className="absolute inset-0 flex flex-col items-center justify-center text-center" style={{ overflow: 'hidden' }}>
  <span
    className={`font-bold leading-none tabular-nums ${
      size < 60
        ? 'text-xs'
        : size < 90
        ? 'text-base'
        : 'text-2xl stat-number'
    }`}
    style={{ color: theme.text }}
  >
    {animatedScore}%
  </span>
  {size >= 60 && (
    <span
      className="font-medium uppercase tracking-wider mt-0.5"
      style={{ fontSize: size < 90 ? '9px' : '10px', color: 'var(--text-xmuted)' }}
    >
      Score
    </span>
  )}
</div>
```
- **Verification:** At `size={44}`, typography renders at `text-xs leading-none tabular-nums` (12px), and the subtitle "Score" is suppressed. The score fits cleanly within the 36px inner circle with zero clipping.

---

## 3. Upload Progress Tracking Discrepancy [[FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05) - OPEN]

In `frontend/src/services/api.ts` lines 161–225:

### Mock Mode Branch (`USE_MOCK = true`):
Progress callback `onStepChange(step, percent)` is actively driven through 4 simulated stages:
- `extract` (25%) after 700ms $\to$ `verify` (55%) after 900ms $\to$ `compare` (80%) after 800ms $\to$ `report` (100%) after 500ms.
- Modal animates smoothly through each step.

### Real Backend Mode Branch (`USE_MOCK = false`):
```typescript
const formData = new FormData();
formData.append('file', file);
const response = await fetchWithRetry(`${API_BASE_URL}/documents/upload`, {
  method: 'POST',
  body: formData,
});
if (!response.ok) throw new Error('Upload analysis failed');
return response.json();
```
- **The Defect:** `onStepChange` is never invoked in the real backend branch.
- In `Documents.tsx:63` and `Dashboard.tsx:51`, the component initializes progress with `setAnalysisProgress(15)`.
- Because the backend upload call blocks synchronously for 100–220+ seconds, the UI progress bar sits frozen at 15% with a spinning indicator until the HTTP request completes.

---

## 4. API Contract & Integration Audit

### 1. Document Entity Contract [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04) - FIXED]
- In `services/api.ts:85-93`:
  ```typescript
  async getDocument(id: string): Promise<DocumentItem | undefined> {
    const response = await fetchWithRetry(`${API_BASE_URL}/documents/${id}`);
    if (!response.ok) throw new Error('Document not found');
    return response.json();
  }
  ```
- Backend has implemented `GET /documents/{document_id}` in `backend/app/api/v1/endpoints/analysis.py:38-51`.
- Single document lookup in real backend mode now functions correctly.

### 2. Mock State Persistence [[FIND-10](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-10) - FIXED]
- In `services/api.ts:183-209`:
  - `mockDocuments.unshift({...})` inserts the newly analyzed document into the mock list.
  - `mockReports[newReport.id] = newReport` registers the report for detail view.
  - Navigating back to `/documents` preserves the newly analyzed essay.

### 3. Dynamic User Profile [[FIND-11](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-11) - FIXED]
- `Dashboard.tsx:38-40, 76` and `MainLayout.tsx:24-32` now initialize active user state via `api.getCurrentUser()`.
- Greeting displays `{currentUser ? currentUser.name.split(' ')[0] : '...'}` dynamically rather than hardcoding "Vo".

---

## 5. Responsive Design & Accessibility Audit

| Area | Audit Finding | Severity | Recommendation |
| :--- | :--- | :---: | :--- |
| **Mobile Breakpoints** | Grids collapse cleanly to single-column on `<640px`. Mobile header menu functions well. | Passed | Maintain existing Tailwind responsive prefixes. |
| **Long Filenames** | Document cards apply `.truncate`; tooltips (`title={doc.filename}`) present on cards. | Passed | Verify across all custom views. |
| **Color Contrast** | Muted text (`var(--text-xmuted)`) slightly below WCAG AA on dark cards (3.8:1). | P3 | Adjust `--text-xmuted` from `#52525b` to `#71717a`. |
| **Keyboard Navigation**| Modal components catch ESC key and click-outside; table rows could use full ARIA tags. | P3 | Add standard ARIA drawer tags. |

---

## 6. Frontend Test Coverage Audit

- **Test Suite Status:** **0 Tests (0% Coverage)**.
- **Tooling:** No test runner configured in `package.json`.
- **Target Strategy:**
  - Install `vitest` + `@testing-library/react` for component unit tests (e.g. `IntegrityRing` scaling verification).
  - Install `@playwright/test` for E2E workflows (PDF Upload $\to$ Progress Modal $\to$ Report View $\to$ Documents List).
