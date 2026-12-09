import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQml.Models
Rectangle {
    id: page
    color: "#102329"
    Image { anchors.fill: parent; source: "file:///usr/share/backgrounds/nexora/Estuary.png"; fillMode: Image.PreserveAspectCrop }
    Rectangle {
        anchors.centerIn: parent
        anchors.verticalCenterOffset: keyboard.item && keyboard.item.active ? -page.height * 0.18 : 0
        width: 360; height: form.implicitHeight + 56; radius: 18; color: "#f015292d"
        ColumnLayout {
            id: form; anchors.centerIn: parent; width: parent.width - 56; spacing: 13
            Image { source: "file:///usr/share/icons/hicolor/scalable/apps/nexora.svg"; sourceSize.width: 56; sourceSize.height: 56 }
            Label { text: "NEXORA OS"; color: "#ecf4ee"; font.pixelSize: 27 }
            TextField { id: user; Layout.fillWidth: true; placeholderText: qsTr("Username"); focus: true; onAccepted: pass.forceActiveFocus() }
            TextField { id: pass; Layout.fillWidth: true; placeholderText: qsTr("Password"); echoMode: TextInput.Password; onAccepted: page.login() }
            Button { Layout.fillWidth: true; text: qsTr("Sign in"); onClicked: page.login() }
            Label { id: error; color: "#ffc7ab"; wrapMode: Text.Wrap; Layout.fillWidth: true }
        }
    }
    Instantiator {
        id: sessions
        model: sessionModel
        delegate: QtObject { required property string file }
    }
    function login() {
        for (var i = 0; i < sessions.count; ++i) {
            var session = sessions.objectAt(i)
            if (session && session.file.split("/").pop() === "nexora.desktop") {
                sddm.login(user.text, pass.text, i); return
            }
        }
        error.text = qsTr("The NEXORA desktop session is unavailable.")
    }
    Connections { target: sddm; function onLoginFailed() { error.text = qsTr("Check your username and password."); pass.clear(); pass.forceActiveFocus() } }
    Loader {
        id: keyboard; z: 5; width: parent.width; anchors.bottom: parent.bottom
        source: "Keyboard.qml"
        visible: item !== null && item.active
    }
}
