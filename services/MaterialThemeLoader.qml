pragma Singleton
pragma ComponentBehavior: Bound

import qs
import qs.modules.common
import qs.services
import QtQuick
import Quickshell
import Quickshell.Io

/**
 * Automatically reloads generated material colors.
 * It is necessary to run reapplyTheme() on startup because Singletons are lazily loaded.
 */
Singleton {
    id: root
    property string filePath: Directories.generatedMaterialThemePath

    function reapplyTheme() {
        themeFileView.reload()
    }

    IpcHandler {
        target: "theme"
        function reload(): void {
            root.reapplyTheme()
        }
    }

    function applyColors(fileContent) {
        const json = JSON.parse(fileContent)
        console.log("MaterialThemeLoader: applying colors, keys:", Object.keys(json).length)
        for (const key in json) {
            if (json.hasOwnProperty(key)) {
                // Convert snake_case to CamelCase
                const camelCaseKey = key.replace(/_([a-z])/g, (g) => g[1].toUpperCase())
                const m3Key = `m3${camelCaseKey}`
                // Only set properties that exist on m3colors to avoid QML warnings
                if (m3Key in Appearance.m3colors) {
                    Appearance.m3colors[m3Key] = json[key]
                    if (key === "primary" || key === "background" || key === "surface") {
                        console.log("MaterialThemeLoader: set", m3Key, "=", json[key])
                    }
                }
            }
        }
        Appearance.m3colors.darkmode = (Appearance.m3colors.m3background.hslLightness < 0.5)
        console.log("MaterialThemeLoader: m3primary now:", Appearance.m3colors.m3primary)
        console.log("MaterialThemeLoader: m3background now:", Appearance.m3colors.m3background)
        // Force update of derived colors by toggling a dummy property
        Appearance.m3colors._updated = !Appearance.m3colors._updated
        // Custom window border colors are stored as palette roles, so they
        // have to be pushed to Hyprland again whenever the palette changes.
        HyprlandConfig.applyBorderColors()
    }

    function resetFilePathNextTime() {
        resetFilePathNextWallpaperChange.enabled = true
    }

    function useLockTheme() {
        root.filePath = ""
        root.filePath = Directories.generatedLockMaterialThemePath
    }

    function useLiveTheme() {
        root.filePath = ""
        root.filePath = Directories.generatedMaterialThemePath
    }

    Connections {
        id: resetFilePathNextWallpaperChange
        enabled: false
        target: Config.options.background
        function onWallpaperPathChanged() {
            root.filePath = ""
            root.filePath = Directories.generatedMaterialThemePath
            resetFilePathNextWallpaperChange.enabled = false
        }
    }

    Timer {
        id: delayedFileRead
        interval: Config.options?.hacks?.arbitraryRaceConditionDelay ?? 100
        repeat: false
        running: false
        onTriggered: {
            root.applyColors(themeFileView.text())
        }
    }

    FileView {
        id: themeFileView
        path: Qt.resolvedUrl(root.filePath)
        watchChanges: true
        onFileChanged: {
            this.reload()
            delayedFileRead.start()
        }
        onLoadedChanged: {
            const fileContent = themeFileView.text()
            root.applyColors(fileContent)
        }
        onLoadFailed: root.resetFilePathNextTime();
    }
}
