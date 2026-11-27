package es.joshluq.pluginkit.buildlogic

import org.gradle.api.Plugin
import org.gradle.api.Project

/**
 * Build Analysis Convention Plugin.
 *
 * Configures autonomous dependency graph analysis to detect unused dependencies
 * and `api` vs `implementation` misconfigurations.
 * Applies:
 * - `com.autonomousapps.dependency-analysis`
 */
@Suppress("unused")
class BuildAnalysisConventionPlugin : Plugin<Project> {
    override fun apply(target: Project) {
        with(target) {
            pluginManager.apply("com.autonomousapps.dependency-analysis")
        }
    }
}
