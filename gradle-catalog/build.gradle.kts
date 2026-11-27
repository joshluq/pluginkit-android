plugins {
    `version-catalog`
    `maven-publish`
}

group = "es.joshluq.kit"
version = providers.gradleProperty("pluginVersion")
    .orElse(providers.gradleProperty("pluginKitVersion"))
    .getOrElse("2.0.0")



val processedTomlFile = layout.buildDirectory.file("processed-catalog/libs.versions.toml")

val processCatalogToml = tasks.register<Copy>("processCatalogToml") {
    inputs.property("targetVersion", project.version.toString())
    from("libs.versions.toml")
    into(layout.buildDirectory.dir("processed-catalog"))
    filter { line: String ->
        if (line.trim().startsWith("pluginVersion =")) {
            "pluginVersion = \"${project.version}\""
        } else {
            line
        }
    }
}


catalog {
    versionCatalog {
        from(files(processedTomlFile) { builtBy(processCatalogToml) })
    }
}

tasks.named("generateCatalogAsToml") {
    dependsOn(processCatalogToml)
}




publishing {
    publications {
        create<MavenPublication>("maven") {
            from(components["versionCatalog"])

            groupId = project.group.toString()
            artifactId = "catalog"
            version = project.version.toString()

            pom {
                name.set("Shared Gradle Catalog")
                url.set("https://github.com/${System.getenv("GITHUB_REPOSITORY")}")
                scm {
                    connection.set("scm:git:github.com/${System.getenv("GITHUB_REPOSITORY")}.git")
                    developerConnection.set("scm:git:ssh://github.com/${System.getenv("GITHUB_REPOSITORY")}.git")
                    url.set("https://github.com/${System.getenv("GITHUB_REPOSITORY")}")
                }
            }
        }
    }
    repositories {
        maven {
            name = "GitHubPackages"
            url = uri("https://maven.pkg.github.com/${System.getenv("GITHUB_REPOSITORY")}")
            credentials {
                username = System.getenv("GITHUB_ACTOR")
                password = System.getenv("GITHUB_TOKEN")
            }
        }
    }
}
