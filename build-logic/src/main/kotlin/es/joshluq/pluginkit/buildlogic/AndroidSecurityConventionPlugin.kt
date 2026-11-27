package es.joshluq.pluginkit.buildlogic

import org.gradle.api.Plugin
import org.gradle.api.Project
import org.gradle.kotlin.dsl.dependencies

/**
 * Android Security Convention Plugin.
 *
 * Configures cryptographic and biometric security libraries.
 *
 * Dependencies:
 * - `tink-android` (implementation)
 * - `androidx-biometric` (implementation)
 */
@Suppress("unused")
class AndroidSecurityConventionPlugin : Plugin<Project> {
    override fun apply(target: Project) {
        with(target) {
            dependencies {
                add("implementation", libs.findLibrary("tink-android").get())
                add("implementation", libs.findLibrary("androidx-biometric").get())
            }
        }
    }
}
