---
name: legal-compliance-audit
description: Audits mobile and web legal compliance (Terms and Conditions, Privacy Policy, GDPR/RGPD, App Store & Google Play account deletion requirements, and Astro legal content collections).
---

# Legal & Regulatory Compliance Audit

Audits regulatory compliance across **mobile apps (`KmSafe`) and static web portals (`kilomenos-web`)**, covering Terms & Conditions, Privacy Policy, GDPR/RGPD, and mandatory store account-deletion flows.

---

## 1. Google Play & App Store Mandatory Compliance Checklist

### 1.1 Privacy Policy (`/legal/politica-de-privacidad`)
- [ ] Explicit Data Controller identity (legal entity/developer name, contact email).
- [ ] Complete inventory of personal and device data processed:
  - Account identity: Email, user UUID.
  - Vehicle & contract records: Plate numbers, contract dates, mileage allowances.
  - Optional telemetry: Bluetooth/trip sensor data (explicit opt-in purpose).
- [ ] GDPR legal basis per processing activity (Consent, Contract performance, Legitimate interest).
- [ ] Explicit retention schedule (active account duration + statutory tax/legal period).
- [ ] Sub-processors disclosed: Supabase (EU DB/Auth hosting), Google Play / Firebase (Billing & FCM push).

### 1.2 Public Account & Data Deletion Portal (`/eliminar-cuenta`)
- [ ] Dedicated public URL reachable **without installing or opening the mobile app** (mandatory Google Play Data Safety rule).
- [ ] Step-by-step deletion request mechanism, scope of purged vs. legally retained records, and maximum SLA ($\le 30$ days).
- [ ] Paired in-app deletion action inside Android account settings.

### 1.3 Terms and Conditions (`/legal/terminos-y-condiciones`)
- [ ] Informational nature disclaimer (leasing provider contract terms prevail for final billing).
- [ ] Freemium/Premium subscription tiers, renewal, trial, and Google Play cancellation rules.
- [ ] Governing law and consumer jurisdiction.

---

## 2. Astro Content Collection & Semantic Layout Standard (`kilomenos-web`)

Author legal texts as typed Markdown entries in `src/content/legal/*.md` rendered by a zero-JS semantic Astro layout:

```markdown
---
title: "Política de Privacidad y Supresión de Datos"
effectiveDate: "2026-11-26"
version: "2.1"
lang: "es"
description: "Tratamiento de datos personales RGPD y canal público de borrado de cuenta en KiloMenos."
---

## 1. Responsable del Tratamiento
El responsable del tratamiento de los datos vinculados a **KiloMenos** es...

## 2. Derecho de Supresión y Borrado de Cuenta
Puede solicitar la eliminación integral de su cuenta y registros de kilometraje desde
Ajustes en la app o sin iniciar sesión en [Eliminar Cuenta](/eliminar-cuenta) (plazo máximo: 30 días).
```

- **Accessibility & SEO Gates**: Render inside semantic `<header>`, `<main>`, `<article>`, and `<footer>` landmarks with `<html lang="es">`, sequential headings (`h1` -> `h2`), contrast $\ge 4.5:1$, and zero third-party tracking scripts.
