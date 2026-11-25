// App nativa «Entrenamientos» (spec 0033): Kotlin + Jetpack Compose. Los datos llegan en assets/datos.json.
pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}
rootProject.name = "Entrenamientos"
include(":app")
