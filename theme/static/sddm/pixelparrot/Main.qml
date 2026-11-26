// PixelParrot SDDM greeter (Qt 6). Uses only QtQuick + QtQuick.Controls and
// the context objects SDDM provides: sddm, userModel, sessionModel, config.
import QtQuick
import QtQuick.Controls

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#0B0B0B"

    readonly property color accent: config.accent || "#FF8200"
    readonly property color ink: "#F4EBDD"
    readonly property string pixelFont: "Departure Mono"

    FontLoader { id: pixel; source: "DepartureMono-Regular.otf" }

    Image {
        anchors.fill: parent
        source: config.background
        fillMode: Image.PreserveAspectCrop
        smooth: false
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            message.text = "ACCESS DENIED. TRY AGAIN."
            password.text = ""
            password.forceActiveFocus()
        }
        function onLoginSucceeded() { message.text = "" }
    }

    // ---- login card ----------------------------------------------------------
    Rectangle {
        id: card
        width: 420
        height: column.implicitHeight + 48
        anchors.centerIn: parent
        anchors.verticalCenterOffset: 140
        color: "#151311"
        border.color: root.accent
        border.width: 3

        Column {
            id: column
            anchors.centerIn: parent
            width: parent.width - 48
            spacing: 12

            Text {
                text: "> LOGIN"
                color: root.accent
                font.family: pixel.name || root.pixelFont
                font.pixelSize: 22
            }

            ComboBox {
                id: user
                width: parent.width
                model: userModel
                textRole: "name"
                currentIndex: userModel.lastIndex
                font.family: pixel.name || root.pixelFont
                font.pixelSize: 22
                KeyNavigation.tab: password
            }

            TextField {
                id: password
                width: parent.width
                echoMode: TextInput.Password
                placeholderText: "PASSWORD"
                font.family: pixel.name || root.pixelFont
                font.pixelSize: 22
                focus: true
                color: root.ink
                background: Rectangle { color: "#0B0B0B"; border.color: root.accent; border.width: 2 }
                Keys.onReturnPressed: doLogin()
                Keys.onEnterPressed: doLogin()
                KeyNavigation.tab: session
            }

            ComboBox {
                id: session
                width: parent.width
                model: sessionModel
                textRole: "name"
                currentIndex: sessionModel.lastIndex
                font.family: pixel.name || root.pixelFont
                font.pixelSize: 16
                KeyNavigation.tab: loginButton
            }

            Button {
                id: loginButton
                width: parent.width
                text: "ENTER"
                font.family: pixel.name || root.pixelFont
                font.pixelSize: 22
                onClicked: doLogin()
                contentItem: Text {
                    text: loginButton.text
                    font: loginButton.font
                    color: "#0B0B0B"
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
                background: Rectangle { color: loginButton.down ? "#B35B00" : root.accent }
            }

            Text {
                id: message
                width: parent.width
                color: "#E5483E"
                wrapMode: Text.Wrap
                font.family: pixel.name || root.pixelFont
                font.pixelSize: 16
            }
        }
    }

    // ---- power buttons -------------------------------------------------------------
    Row {
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: 24
        spacing: 12
        Repeater {
            model: [
                { label: "SLEEP", can: sddm.canSuspend, act: function() { sddm.suspend() } },
                { label: "REBOOT", can: sddm.canReboot, act: function() { sddm.reboot() } },
                { label: "POWER OFF", can: sddm.canPowerOff, act: function() { sddm.powerOff() } }
            ]
            Button {
                visible: modelData.can
                text: modelData.label
                font.family: pixel.name || root.pixelFont
                font.pixelSize: 16
                onClicked: modelData.act()
            }
        }
    }

    Text {
        id: clock
        anchors.left: parent.left
        anchors.bottom: parent.bottom
        anchors.margins: 24
        color: "#8C847C"
        font.family: pixel.name || root.pixelFont
        font.pixelSize: 16
        text: Qt.formatDateTime(new Date(), "ddd d MMM  hh:mm")
        Timer {
            interval: 10000
            running: true
            repeat: true
            onTriggered: clock.text = Qt.formatDateTime(new Date(), "ddd d MMM  hh:mm")
        }
    }

    function doLogin() {
        message.text = "AUTHENTICATING..."
        sddm.login(user.currentText, password.text, session.currentIndex)
    }
}
