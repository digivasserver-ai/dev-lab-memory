plugins {
    alias(libs.plugins.android.application)
}

android {
    namespace = "dev.digivas.usbcopy"
    compileSdk = libs.versions.compileSdk.get().toInt()

    defaultConfig {
        applicationId = "dev.digivas.usbcopy"
        minSdk = libs.versions.minSdk.get().toInt()
        targetSdk = 32
        versionCode = 1
        versionName = "0.1"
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
