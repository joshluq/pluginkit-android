package es.joshluq.pluginkit.buildlogic

import org.gradle.api.Plugin
import org.gradle.api.Project
import org.gradle.kotlin.dsl.dependencies

/**
 * Android DataStore Convention Plugin.
 *
 * Configures modern local key-value persistence with Jetpack DataStore.
 *
 * Dependencies:
 * - `androidx-datastore-preferences` (implementation)
 */
@Suppress("unused")
class AndroidDataStoreConventionPlugin : Plugin<Project> {
    override fun apply(target: Project) {
        with(target) {
            dependencies {
                add("implementation", libs.findLibrary("androidx-datastore-preferences").get())
            }
        }
    }
}
