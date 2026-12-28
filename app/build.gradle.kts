plugins { alias(libs.plugins.android.application) }

android {
    enableKotlin = false
    namespace = "it.arthorius.doppiaalba"
    compileSdk = 36
    defaultConfig {
        applicationId = "it.arthorius.doppiaalba"
        minSdk = 34          // Wear OS 5 o successivo (Watch Face Format 2)
        targetSdk = 34
        versionCode = (System.getenv("GITHUB_RUN_NUMBER") ?: "1").toInt()
        versionName = "1.0.$versionCode"
    }
    signingConfigs {
        // Chiave solo per installazione personale: serve a poter aggiornare l'app senza disinstallarla.
        create("personale") {
            storeFile = rootProject.file("tools/firma-personale.jks")
            storePassword = "android"; keyAlias = "quadrante"; keyPassword = "android"
        }
    }
    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = false
            signingConfig = signingConfigs.getByName("personale")
        }
    }
}
