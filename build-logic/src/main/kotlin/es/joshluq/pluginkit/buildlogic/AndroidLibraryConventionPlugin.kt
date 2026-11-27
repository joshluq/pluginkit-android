package es.joshluq.pluginkit.buildlogic

import com.android.build.api.dsl.LibraryExtension
import org.gradle.api.Plugin
import org.gradle.api.Project
import org.gradle.api.JavaVersion
import org.gradle.kotlin.dsl.configure
import org.gradle.kotlin.dsl.dependencies
import org.jetbrains.kotlin.gradle.dsl.JvmTarget
import org.jetbrains.kotlin.gradle.dsl.KotlinAndroidProjectExtension

/**
 * Android Library Convention Plugin.
 *
 * Configures the base setup for an Android Library module.
 * Applies the following plugins:
 * - `com.android.library`
 *
 * Sets up:
 * - SDK versions (compileSdk, minSdk).
 * - Compilation options (Java 17).
 * - Consumer proguard rules.
 * - Core Android dependencies (core-ktx, lifecycle-runtime-ktx).
 */
@Suppress("unused")
class AndroidLibraryConventionPlugin : Plugin<Project> {
    override fun apply(target: Project) {
        with(target) {
            with(pluginManager) {
                apply("com.android.library")
            }

            val sdkVersion = getCompileSdkVersion()
            extensions.configure<LibraryExtension> {
                compileSdk {
                    version = release(sdkVersion.major) {
                        sdkVersion.minor?.let { minorApiLevel = it }
                    }
                }
                defaultConfig {
                    minSdk = getIntVersion("android-minSdk", 24)
                    consumerProguardFiles("consumer-rules.pro")
                }


                buildTypes {
                    release {
                        isMinifyEnabled = false
                    }
                }

                compileOptions {
                    sourceCompatibility = JavaVersion.VERSION_17
                    targetCompatibility = JavaVersion.VERSION_17
                }
            }

            extensions.configure<KotlinAndroidProjectExtension> {
                compilerOptions {
                    jvmTarget.set(JvmTarget.JVM_17)
                }
            }

            dependencies {
                add("implementation", libs.findLibrary("androidx-core-ktx").get())
                add("implementation", libs.findLibrary("androidx-lifecycle-runtime-ktx").get())
            }
        }
    }
}
