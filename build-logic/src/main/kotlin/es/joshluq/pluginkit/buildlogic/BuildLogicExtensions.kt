package es.joshluq.pluginkit.buildlogic

import org.gradle.api.Project
import org.gradle.api.artifacts.VersionCatalog
import org.gradle.api.artifacts.VersionCatalogsExtension
import org.gradle.kotlin.dsl.getByType

val Project.libs
    get(): VersionCatalog = extensions.getByType<VersionCatalogsExtension>().named("libs")

fun Project.getIntVersion(alias: String, default: Int): Int {
    return libs.findVersion(alias)
        .map { it.requiredVersion.toIntOrNull() ?: default }
        .orElse(default)
}

data class CompileSdkVersion(val major: Int, val minor: Int?)

fun Project.getCompileSdkVersion(alias: String = "android-compileSdk", defaultMajor: Int = 37): CompileSdkVersion {
    val raw = libs.findVersion(alias).map { it.requiredVersion }.orElse(defaultMajor.toString())
    val parts = raw.split('.')
    val major = parts.getOrNull(0)?.toIntOrNull() ?: defaultMajor
    val minor = parts.getOrNull(1)?.toIntOrNull()
    return CompileSdkVersion(major = major, minor = minor)
}

