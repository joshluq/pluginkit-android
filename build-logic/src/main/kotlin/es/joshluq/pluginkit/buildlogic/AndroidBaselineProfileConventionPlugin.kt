package es.joshluq.pluginkit.buildlogic

import org.gradle.api.Plugin
import org.gradle.api.Project

/**
 * Android Baseline Profile Convention Plugin.
 *
 * Configures Baseline Profile generation and consumption using `androidx.baselineprofile`.
 * Applies:
 * - `androidx.baselineprofile`
 */
@Suppress("unused")
class AndroidBaselineProfileConventionPlugin : Plugin<Project> {
    override fun apply(target: Project) {
        with(target) {
            pluginManager.apply("androidx.baselineprofile")
        }
    }
}
