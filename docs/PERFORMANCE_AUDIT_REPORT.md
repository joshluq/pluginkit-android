# Informe de Auditoría de Rendimiento y Mejoras — PluginKit

Este informe recoge el análisis técnico de rendimiento de **PluginKit** (fase de configuración/compilación en Gradle 9.x / AGP 9.x, peso de dependencias y rendimiento en runtime/Compose) y lo contrasta con la hoja de ruta definida en [ROADMAP_PLUGINS.md](ROADMAP_PLUGINS.md).

> **Nota sobre Publishing (`afterEvaluate`)**: Tras revisar el commit `5839bc4e84b679ae2fb112ae35df1864d600b9e0`, se mantiene el uso de `afterEvaluate` en `AndroidPublishingConventionPlugin` y `JvmPublishingConventionPlugin`, ya que es necesario para resolver el componente diferido `"release"` de AGP y leer las propiedades configuradas en las extensiones de los módulos consumidores.

---

## 1. Problemas de Rendimiento Detectados

### A. Cuellos de Botella en Gradle (`build-logic`, `gradle.properties` y `gradle-catalog`)
1. **Heap limitado y ausencia de flags incrementales explícitos** (`gradle.properties` L9-L31):
   - `org.gradle.jvmargs=-Xmx2048m` es ajustado para builds multimódulo con AGP 9, KSP, Hilt, Compose, Detekt y Kover, lo que provoca pausas frecuentes de GC.
   - Falta `org.gradle.configuration-cache=true` (requiere validar compatibilidad de plugins externos) y flags explícitos como `kotlin.incremental=true` / `ksp.incremental=true`.
2. **Escaneo excesivo en Spotless** (`FormattingConventionPlugin.kt` L29-L30):
   - `target("**/*.kt")` con `targetExclude("**/build/**/*.kt")` recorre todo el árbol del módulo en lugar de acotarse a `src/**/*.kt`.
3. **E/S síncrona y versión literal en `QualityConventionPlugin`** (`QualityConventionPlugin.kt` L47-L86):
   - `files("src/main/java", "src/main/kotlin").filter { it.exists() }` y `baselineFile.exists()` ejecutan comprobaciones en disco durante la fase de configuración.
   - `toolVersion = "1.23.8"` está fijado literalmente en lugar de leer `detektVersion` desde `libs.versions.toml`.
   - `SonarExtension` y `KoverProjectExtension` se configuran dentro de `afterEvaluate`.
4. **Cableado manual de tareas en el catálogo** (`gradle-catalog/build.gradle.kts` L15-L37):
   - `generateCatalogAsToml` usa `dependsOn(processCatalogToml)` en lugar de enlazar directamente el `Provider` de salida de la tarea.

### B. Sobrecarga de Dependencias, Compilación y Runtime
1. **Bundle `compose` sobredimensionado** (`gradle-catalog/libs.versions.toml` L62, L101-L108):
   - Incluye `androidx-material-icons-extended` por defecto para todos los módulos con `pluginkit.android.compose` o `pluginkit.android.feature`, añadiendo decenas de miles de clases vectoriales al classpath de Kotlin, D8/R8 y al APK.
2. **Bundle `navigation` duplicado (Nav2 + Nav3)** (`gradle-catalog/libs.versions.toml` L130-L138):
   - Combina `androidx-navigation3-*` con `androidx-navigation-compose` y `hilt-navigation-compose`, resolviendo e indexando ambos frameworks en cada módulo `feature`.
3. **Minificación R8 desactivada en `release`** (`AndroidApplicationConventionPlugin.kt` L42-L50):
   - `isMinifyEnabled = false` y ausencia de `isShrinkResources = true` impiden optimizaciones de R8 (eliminación de código muerto, *class merging* y reducción de APK). *(Nota: los KDoc de `AndroidApplicationConventionPlugin` y `AndroidLibraryConventionPlugin` en L21 aún mencionan `Java 11` aunque configuran `JVM_17`).*
4. **Falta de perfilado de Compose Compiler** (`AndroidComposeConventionPlugin.kt` L24-L48):
   - No expone configuración de `metricsDestination` / `reportsDestination` para auditar recomposiciones e inestabilidad de parámetros.
5. **Plugins innecesarios en `showcase` y gate de CI incompleto**:
   - `showcase/build.gradle.kts` (L9-L11) aplica `pluginkit.android.room` y `pluginkit.coroutines` sin utilizarlos en código, añadiendo procesamiento KSP innecesario.
   - `.github/workflows/pr-checks.yml` (L34) no ejecuta `detekt`, `spotlessCheck` ni `testDebugUnitTest` en los módulos de muestra.

### C. UI y Renderizado (`showcase`)
1. **Inyección ansiosa sin uso en `MainActivity.kt` (L21)**:
   - `@Inject lateinit var stringProvider: StringProvider` fuerza la inicialización de `StringProviderImpl` en `onCreate()` sin utilizarse.
2. **Duplicación y recreación de lambdas en `NavDisplay` (`MainActivity.kt` L34-L49)**:
   - `onBack` está duplicado entre `ShowcaseEntryProvider` y `NavDisplay`, y las lambdas `popTransitionSpec` / `predictivePopTransitionSpec` recrean `ContentTransform` idénticos en cada recomposición.

---

## 2. Contraste con `ROADMAP_PLUGINS.md`

Al cruzar esta auditoría con las 4 fases propuestas en [ROADMAP_PLUGINS.md](ROADMAP_PLUGINS.md), se observan sinergias directas y huecos no cubiertos por el roadmap:

| Elemento del Roadmap | Estado / Evidencia en la Auditoría | Recomendación de Alineación |
| :--- | :--- | :--- |
| **Fase 1: `pluginkit.android.baselineprofile`** | `AndroidApplicationConventionPlugin` tiene `isMinifyEnabled = false` en `release`. Los Baseline Profiles alcanzan su máximo impacto junto con R8. | Acompañar la Fase 1 activando R8 (`isMinifyEnabled = true` + `isShrinkResources = true`) en `release` o mediante propiedad configurable. |
| **Fase 1: `pluginkit.android.compose.metrics`** | `AndroidComposeConventionPlugin` no configura `composeCompiler`. | **Decisión de diseño**: puede implementarse como plugin dedicado (como indica el roadmap) o integrarse como flag opt-in (`-Ppluginkit.composeMetrics=true`) dentro de `pluginkit.android.compose` para evitar boilerplate. |
| **Fase 2: `pluginkit.android.screenshot.testing`** | No hay pruebas visuales en `showcase` ni en CI (`pr-checks.yml`). | Integrar la verificación headless en `pr-checks.yml` junto con `detekt`, `spotlessCheck` y `testDebugUnitTest`. |
| **Fase 3: `pluginkit.build.analysis`** | **Validado por hallazgos reales**: `material-icons-extended` en `compose`, Nav2+Nav3 en `navigation`, y `room`/`coroutines` sin uso en `showcase`. | Priorizar la poda de bundles y la limpieza de `showcase` antes o en paralelo a la introducción de `com.autonomousapps.dependency-analysis`. |
| **Fase 4: `pluginkit.android.datastore` y `pluginkit.android.security`** | El catálogo (`libs.versions.toml` L83-L89) ya define `androidx-datastore-preferences`, `tink-android` y `androidx-biometric`, pero sin convention plugins que los expongan. | Aprovechar las entradas existentes del catálogo (añadiendo `datastore` proto y `security-crypto` si aplica) al implementar la Fase 4. |
| **Fuera del Roadmap (Nuevos frentes)** | No contempla optimización interna de `build-logic` ni tuning de Gradle. | Incorporar las mejoras de `gradle.properties` (heap/incremental), acotado de Spotless (`src/**/*.kt`), limpieza de `QualityConventionPlugin` y gate de CI como **Fase 0 (Build Hygiene)**. |

---

## 3. Ranking de Propuestas por Riesgo e Impacto

### Nivel 1: Quick Wins (Riesgo Muy Bajo / Impacto Alto)
1. **Ajustar JVM Heap y flags incrementales (`gradle.properties`)**: `-Xmx4096m -XX:+UseG1GC`, `kotlin.incremental=true`, `ksp.incremental=true`.
2. **Acotar Spotless a `src/**/*.kt` (`FormattingConventionPlugin.kt`)**: evita recorrido y hashing innecesario fuera del código fuente.
3. **Ampliar gate de CI (`pr-checks.yml`)**: añadir `detekt spotlessCheck testDebugUnitTest` para detectar regresiones en cada PR.

### Nivel 2: Mejoras Estructurales (Riesgo Bajo / Impacto Medio)
4. **Métricas opcionales de Compose Compiler (`AndroidComposeConventionPlugin.kt`)**: activar `reportsDestination` y `metricsDestination` bajo `-Ppluginkit.composeMetrics=true` (o mediante `pluginkit.android.compose.metrics`).
5. **Limpiar `showcase`**: retirar `pluginkit.android.room` y `pluginkit.coroutines` de `showcase/build.gradle.kts`, eliminar `stringProvider` sin uso y estabilizar `onBack` / `PopSlideTransition` en `MainActivity.kt`.
6. **Leer `detektVersion` del catálogo y usar `layout` (`QualityConventionPlugin.kt`)**: eliminar literal `"1.23.8"` y E/S ansiosa.
7. **Cableado lazy en `gradle-catalog/build.gradle.kts` y corrección de KDoc (`Java 11` → `Java 17`)**.

### Nivel 3: Nuevos Plugins del Roadmap (Riesgo Bajo-Medio / Impacto Medio-Alto)
8. **Ejecutar Fases 1–4 de `ROADMAP_PLUGINS.md`**: priorizando `pluginkit.android.baselineprofile`, `pluginkit.build.analysis` y `pluginkit.android.datastore` / `pluginkit.android.security` (aprovechando las dependencias ya declaradas en `libs.versions.toml`).

### Nivel 4: Cambios Breaking / Alto Impacto (Riesgo Medio-Alto / Impacto Muy Alto)
9. **Podar `androidx-material-icons-extended` del bundle `compose` (`libs.versions.toml`)**: gran ahorro en compilación y métodos DEX, pero *breaking* para módulos que usen iconos extendidos sin declararlos explícitamente.
10. **Separar Nav2 y Nav3 en el bundle `navigation` (`libs.versions.toml`)**: evita resolver dos librerías de navegación, *breaking* para consumidores que aún dependan de `navigation-compose` v2.
11. **Activar R8 (`isMinifyEnabled = true` + `isShrinkResources = true`) en `release` (`AndroidApplicationConventionPlugin.kt`)**: máximo impacto en runtime y tamaño de APK, requiere reglas ProGuard completas en las apps consumidoras.
12. **Eliminar `afterEvaluate` en `QualityConventionPlugin.kt` y activar `org.gradle.configuration-cache=true`**: acelera drásticamente la fase de configuración, pero exige validar compatibilidad completa con Sonar, Kover, Detekt y AGP.

---

## 4. Verificación Recomendada

1. **Medir tiempos de build y métricas Compose**:
   ```powershell
   ./gradlew :showcase:assembleDebug -Ppluginkit.composeMetrics=true --profile
   ```
   Revisar el informe generado en `build/reports/profile/` para comparar tiempos de configuración, KSP y compilación Kotlin antes y después de aplicar los cambios.
2. **Validar calidad y formato tras cambios en `build-logic`**:
   ```powershell
   ./gradlew :build-logic:check :showcase:detekt :showcase:spotlessCheck :showcase:testDebugUnitTest
   ```
