import sys, os
import paho.mqtt.client as mqtt
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox, QWidget, QVBoxLayout, QHBoxLayout, QFrame, QSpinBox, QLineEdit, QTextEdit, QPushButton, QLabel

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class ConnectionWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MQTT-PyClient v0.8b")
        self.setFixedSize(250, 140)
        self.setWindowIcon(QIcon(resource_path("icon.ico")))
        connectionWidget = QWidget()
        self.setCentralWidget(connectionWidget)

        mainLayout = QVBoxLayout()
        mainLayout.setContentsMargins(10, 10, 10, 10)
        mainLayout.setSpacing(10)
        connectionWidget.setLayout(mainLayout)

        settingsLayout = QVBoxLayout()
        brokerLayout = QHBoxLayout()
        self.settingsText = QLabel("<b>Connect to MQTT-broker</b>")
        self.brokerIP = QLineEdit()
        self.brokerPort = QSpinBox()
        self.connectButton = QPushButton("CONNECT")
        self.settingsText.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.brokerIP.setPlaceholderText("Broker IP, hostname or URL")
        self.brokerPort.setRange(0,65535)
        self.brokerPort.setValue(1883)
        self.brokerPort.setToolTip("Typically 1883 for MQTT, 8883 for SSL")
        brokerLayout.addWidget(self.brokerIP)
        brokerLayout.addWidget(self.brokerPort)
        settingsLayout.addWidget(self.settingsText)
        settingsLayout.addLayout(brokerLayout)
        settingsLayout.addWidget(self.connectButton)

        self.hLine = QFrame()
        self.hLine.setFrameShape(QFrame.Shape.HLine)
        self.hLine.setFrameShadow(QFrame.Shadow.Sunken)
        self.versionText = QLabel("<i><b>MQTT-PyClient v0.8b</b> by <a href=https://github.com/ffreq76/mqtt-pyclient>ffreq76</a></i>")
        self.versionText.setOpenExternalLinks(True)

        mainLayout.addLayout(settingsLayout)
        mainLayout.addWidget(self.hLine)
        mainLayout.addWidget(self.versionText)

        self.connectButton.clicked.connect(self.onConnect)

    def onConnect(self):
        self.broker = self.brokerIP.text()
        self.port = self.brokerPort.value()

        if not self.broker:
            QMessageBox.warning(self, "Error", "Enter broker IP address!")
            return
   
        print(f"Connecting to {self.broker}:{self.port}")
        try:
            self.brokerIP.setEnabled(False)
            self.brokerPort.setEnabled(False)
            self.connectButton.setEnabled(False)

            self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, protocol=mqtt.MQTTv311, clean_session=True)
            self.client.connect(self.broker, self.port, 60)
            self.client.loop_start()

            self.mainWindow = MainWindow(self.client, self.broker, self.port)
            self.mainWindow.show()
            self.close()
        except Exception as e:
            QMessageBox.critical(self, "Connection Failed", str(e))
            self.brokerIP.setEnabled(True)
            self.brokerPort.setEnabled(True)
            self.connectButton.setEnabled(True)

class MainWindow(QMainWindow):
    def __init__(self, mqtt_client, broker, port):
        super().__init__()
        self.subscribed_topics = set()
        self.client = mqtt_client
        self.broker = broker
        self.port = port
        self.setWindowTitle("MQTT-PyClient v0.8b")
        self.setGeometry(0, 0, 270, 440)
        self.setMinimumSize(270, 440)
        self.setWindowIcon(QIcon(resource_path("icon.ico")))
        widget = QWidget()
        self.setCentralWidget(widget)

        mainLayout = QVBoxLayout()
        mainLayout.setContentsMargins(10, 10, 10, 10)
        mainLayout.setSpacing(10)
        widget.setLayout(mainLayout)
        
        publisherLayout = QVBoxLayout()
        pTopicLayout = QHBoxLayout()
        self.publishText = QLabel("<b>Publish message</b>")
        self.publishTopic = QLineEdit()
        self.publishButton = QPushButton("PUBLISH")
        self.messageInput = QLineEdit()
        self.publishText.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.publishTopic.setPlaceholderText("Topic")
        self.messageInput.setPlaceholderText("Message")
        pTopicLayout.addWidget(self.publishTopic)
        pTopicLayout.addWidget(self.publishButton)
        publisherLayout.addWidget(self.publishText)
        publisherLayout.addLayout(pTopicLayout)
        publisherLayout.addWidget(self.messageInput)

        subscriberLayout = QVBoxLayout()
        sTopicLayout = QHBoxLayout()
        self.subscribeText = QLabel("<b>Received messages</b>")
        self.subscribeTopic = QLineEdit()
        self.subscribeButton = QPushButton("SUBSCRIBE")
        self.unsubscribeButton = QPushButton("UNSUBSCRIBE ALL")
        self.messageOutput = QTextEdit()
        self.clearButton = QPushButton("CLEAR LOG")
        self.subscribeText.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.subscribeTopic.setPlaceholderText("Topic")
        self.messageOutput.setMinimumHeight(150)
        self.messageOutput.setReadOnly(True)
        sTopicLayout.addWidget(self.subscribeTopic)
        sTopicLayout.addWidget(self.subscribeButton)
        subscriberLayout.addWidget(self.subscribeText)
        subscriberLayout.addLayout(sTopicLayout)
        subscriberLayout.addWidget(self.unsubscribeButton)
        subscriberLayout.addWidget(self.messageOutput)
        subscriberLayout.addWidget(self.clearButton)

        self.hLine1 = QFrame()
        self.hLine2 = QFrame()
        self.hLine1.setFrameShape(QFrame.Shape.HLine)
        self.hLine2.setFrameShape(QFrame.Shape.HLine)
        self.hLine1.setFrameShadow(QFrame.Shadow.Sunken)
        self.hLine2.setFrameShadow(QFrame.Shadow.Sunken)
        self.stateText = QLabel(f"<i>Connected to {self.broker}:{self.port}</i>")

        mainLayout.addLayout(publisherLayout)
        mainLayout.addWidget(self.hLine1)
        mainLayout.addLayout(subscriberLayout)
        mainLayout.addWidget(self.hLine2)
        mainLayout.addWidget(self.stateText)

        self.center()

        self.publishButton.clicked.connect(self.onPublish)
        self.subscribeButton.clicked.connect(self.onSubscribe)
        self.unsubscribeButton.clicked.connect(self.onUnsubscribe)
        self.clearButton.clicked.connect(self.messageOutput.clear)

        self.client.on_message = self.onMessage

    def center(self):
        screen = QApplication.primaryScreen()
        screen_geometry = screen.availableGeometry()
        window_geometry = self.frameGeometry()
        center_point = screen_geometry.center()
        window_geometry.moveCenter(center_point)
        self.move(window_geometry.topLeft())

    def onPublish(self):
        topic = self.publishTopic.text()
        message = self.messageInput.text()
        if topic and message:
            try:
                self.client.publish(topic, message)
                self.messageInput.clear()
                print(f"Sent: {topic} -> {message}")
            except Exception as e:
                QMessageBox.critical(self, "Publish Failed", str(e))

    def onSubscribe(self):
        topic = self.subscribeTopic.text()
        if topic:
            try:
                self.client.subscribe(topic)
                self.subscribed_topics.add(topic)
                print(f"Subscribed to: {topic}")
            except Exception as e:
                QMessageBox.critical(self, "Subscribe Failed", str(e))

    def onUnsubscribe(self):
        if not self.subscribed_topics:
            QMessageBox.information(self, "Information", "No active subscriptions")
            return
        reply = QMessageBox.question( self, "Unsubscribe confirmation", f"Unsubscribe from all topics?\n\n" f"Active subscriptions: {len(self.subscribed_topics)}", QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel, QMessageBox.StandardButton.Cancel)
        if reply == QMessageBox.StandardButton.Ok:
            try:
                self.client.unsubscribe(list(self.subscribed_topics))
                self.subscribed_topics.clear()
                print("Unsubscribed from all topics")
                QMessageBox.information(self, "Success", "Unsubscribed from all topics")
            except Exception as e:
                QMessageBox.critical(self, "Unsubscribe Failed", str(e))

    def onMessage(self, client, userdata, msg):
        message = f"{msg.topic}: {msg.payload.decode()}\n{'-'*30}"
        self.messageOutput.append(message)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    connectionWindow = ConnectionWindow()
    connectionWindow.show()
    sys.exit(app.exec())