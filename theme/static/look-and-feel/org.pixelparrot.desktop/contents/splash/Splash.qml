// PixelParrot login splash (KSplash): mascot + segmented progress bar.
import QtQuick

Rectangle {
    id: root
    color: "#0B0B0B"
    property int stage: 0

    onStageChanged: {
        if (stage === 2) introAnimation.running = true
    }

    Image {
        id: mascot
        source: "images/mascot.png"
        smooth: false
        anchors.centerIn: parent
        anchors.verticalCenterOffset: -40
        SequentialAnimation on anchors.verticalCenterOffset {
            loops: Animation.Infinite
            NumberAnimation { to: -46; duration: 300 }
            NumberAnimation { to: -40; duration: 300 }
        }
    }

    Row {
        id: bar
        spacing: 4
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: mascot.bottom
        anchors.topMargin: 32
        Repeater {
            model: 12
            Rectangle {
                width: 12; height: 12
                color: index < Math.round(root.stage * 12 / 6) ? "#FF8200" : "#2A2622"
            }
        }
    }

    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: bar.bottom
        anchors.topMargin: 16
        text: "LOADING..."
        color: "#F4EBDD"
        font.family: "Departure Mono"
        font.pixelSize: 22
    }

    OpacityAnimator {
        id: introAnimation
        running: false
        target: mascot
        from: 0.6
        to: 1
        duration: 400
    }
}
