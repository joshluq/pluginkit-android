package es.joshluq.pluginkit.buildlogic

import com.android.build.api.dsl.ApplicationExtension
import org.gradle.api.Plugin
import org.gradle.api.Project
import org.gradle.kotlin.dsl.configure
import org.gradle.api.JavaVersion
import org.gradle.kotlin.dsl.dependencies
import org.jetbrains.kotlin.gradle.dsl.JvmTarget
import org.jetbrains.kotlin.gradle.dsl.KotlinAndroidProjectExtension

/**
 * Android Application Convention Plugin.
 *
 * Configures the base setup for an Android Application module.
 * Applies the following plugins:
 * - `com.android.application`
 *
 * Sets up:
 * - SDK versions (compileSdk, minSdk, targetSdk).
 * - Compilation options (Java 11).
 * - Default build types.
 * - Core Android dependencies (core-ktx, lifecycle-runtime-ktx).
 */
@Suppress("unused")
class AndroidApplicationConventionPlugin : Plugin<Project> {
    override fun apply(target: Project) {
        with(target) {
            with(pluginManager) {
                apply("com.android.application")
            }

            val sdkVersion = getCompileSdkVersion()
            extensions.configure<ApplicationExtension> {
                compileSdk {
                    version = release(sdkVersion.major) {
                        sdkVersion.minor?.let { minorApiLevel = it }
                    }
                }
                defaultConfig {
                    minSdk = getIntVersion("android-minSdk", 24)
                    targetSdk = getIntVersion("android-targetSdk", 37)
                    testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
                }


                buildTypes {
                    release {
                        isMinifyEnabled = false
                        proguardFiles(
                            getDefaultProguardFile("proguard-android-optimize.txt"),
                            "proguard-rules.pro"
                        )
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
