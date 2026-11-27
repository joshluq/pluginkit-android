# Platform-Specific Diagnostic Playbooks

Companion reference for `senior-debugging-engineer`. Select the diagnostic tooling matching the active repository pack (`android`, `backend`, or `web`).

---

## 1. Android (`KmSafe` — Kotlin / Compose / Coroutines)

### Automated Crash & ANR Capture (`crash_listener.py` & `android-quality`)
Use `skills/senior-debugging-engineer/scripts/crash_listener.py` (or `skills/android-quality/scripts/logcat_triage.py`) to extract `FATAL EXCEPTION` and `ANR` stacktraces into SDD-compliant defect tickets:

```bash
# 1. Dump recent crashes for target package from attached device/emulator
python skills/senior-debugging-engineer/scripts/crash_listener.py --dump --package es.joshluq.kmsafe

# 2. Stream live crashes with bounded timeout
python skills/senior-debugging-engineer/scripts/crash_listener.py --live --timeout 45 --package es.joshluq.kmsafe

# 3. Parse offline logcat capture into JSON defect + Markdown incident report
python skills/senior-debugging-engineer/scripts/crash_listener.py --file logs/crash.log --output-json defect.json --output-md CRASH-REPORT.md

# 4. Offline simulation check (npe | compose | anr)
python skills/senior-debugging-engineer/scripts/crash_listener.py --simulate compose --package es.joshluq.kmsafe
```

**Common Android Root Causes**:
- Blocking I/O on `Dispatchers.Main` triggering ANR.
- Missing Navigation 3 `hiltViewModel(key = ...)` scoping causing stale entity state across screens.
- Uncaught exception inside `viewModelScope.launch` without `runCatching` / `CoroutineExceptionHandler`.

---

## 2. Backend (`kilomenos` — Hono v4 / Supabase PostgreSQL / Deno Edge)

### Automated Sanity & Migration Triage
```bash
# Validate TypeScript soundness, test suite, and PostgreSQL RLS invariants
python scripts/backend_sanity_check.py --project-dir ./ --audit-migrations-only
npx tsc --noEmit
```

**Common Backend & SQLSTATE Root Causes**:
- `42501` (*insufficient_privilege*): Missing `CREATE POLICY ... TO authenticated USING (auth.uid() = user_id)` or missing `WITH CHECK` on `UPDATE`/`INSERT`.
- `23505` (*unique_violation*): Non-idempotent sync endpoint lacking `.upsert(records, { onConflict: 'id' })`.
- `PGRST116` (`.single()` 0 or >1 rows): Unbounded query missing `.eq('user_id', user.id)` or using `.single()` instead of `.maybeSingle()`.
- **Node vs. Deno Drift**: Endpoint added to `src/index.ts` without mirroring route/CORS headers in `supabase/functions/api/index.ts`.

---

## 3. Web (`kilomenos-web` — Astro SSG / Tailwind / WCAG)

- **Build & Route Integrity**: Run `npm run build` to detect broken Markdown/MDX frontmatter schemas in `src/content/legal/*.md` or unresolved static routes.
- **CWV & Accessibility Regressions**: Inspect via Lighthouse / `browser` subagent for layout shifts (`CLS > 0.05`), slow interaction (`INP > 200ms`), or missing ARIA labels / contrast (`< 4.5:1`).
