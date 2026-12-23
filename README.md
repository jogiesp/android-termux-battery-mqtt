# Termux MQTT Battery Monitor

**Language / Sprache:** [🇬🇧 English](#termux-mqtt-battery-monitor) | [🇩🇪 Deutsch](#deutsche-version)

A lightweight Python-based battery monitoring solution for Android devices running Termux. It collects battery information and publishes the data via MQTT to a local or remote broker.

Ideal for integration with ioBroker, Home Assistant and other MQTT-based home automation systems.

📱 Features

- Continuous monitoring: Publishes battery information every 30 seconds.
- MQTT integration: Compatible with ioBroker, Home Assistant and other MQTT systems.
- Battery information: Battery level, temperature, health, charging status and current consumption.
- Power monitoring: Calculates battery power in watts.
- Average measurements: Calculates average current and power over a 10-minute measurement window.
- Battery cycle count: Reads the battery cycle count when supported by the Android device.
- Temperature monitoring: Reads CPU and charger temperatures using Android thermal zones (device-dependent).
- Wake-Lock support: Uses Termux Wake-Lock to help prevent the CPU from sleeping.
- Background operation: Can run in a persistent tmux session.
- Lightweight: Designed for continuous operation with minimal resource usage.

📋 Requirements

- Android device
- Termux
- Termux:API app
- Python 3
- Paho MQTT Python library
- MQTT broker (local or remote)
- Network connection (Wi-Fi or mobile data)

🛠️ Installation

1. Install Termux

Install Termux directly from the Google Play Store.

2. Install Termux:API

Install the Termux:API Android app from the Google Play Store as well.

Both applications are required to access Android battery information.

3. Update Termux and install required packages

Open Termux and execute:

pkg update && pkg upgrade
pkg install python tmux git termux-api
pip install paho-mqtt

4. Download the project

git clone https://github.com/jogiesp/android-termux-battery-mqtt 

cd termux-battery-mqtt

⚙️ Configuration

MQTT broker settings

Open the Python script and adjust the MQTT configuration:

broker = 'YOUR_MQTT_BROKER_IP'
port = 1883
topic_prefix = 'android_device'

Replace "YOUR_MQTT_BROKER_IP" with the IP address of your MQTT broker.

The "topic_prefix" defines the MQTT topic hierarchy. For example, use "tablet", "phone" or another device name.

Measurement settings

AVG_WINDOW_S = 600
AVG_MIN_AGE_S = 300

- "AVG_WINDOW_S": Measurement window (default: 10 minutes).
- "AVG_MIN_AGE_S": Minimum measurement time before publishing average values (default: 5 minutes).

📡 MQTT Topics

The script publishes the following information:

MQTT Topic| Description
"android_device/battery_level"| Battery level (%)
"android_device/battery_temperature"| Battery temperature (°C)
"android_device/battery_health"| Battery health
"android_device/battery_plugged"| Charging connection
"android_device/battery_status"| Charging status
"android_device/battery_current_mA"| Current (mA)
"android_device/battery_power_W"| Power (W)
"android_device/battery_current_avg_mA"| Average current (mA)
"android_device/battery_power_avg_W"| Average power (W)
"android_device/battery_cycle"| Battery cycle count
"android_device/cpu_temperature"| CPU temperature (°C)
"android_device/charger_temperature"| Charger temperature (°C)

Note: Average values are published after sufficient measurement data has been collected. Battery cycle count and thermal sensor values are only published when supported by the device.

The thermal zone names are device-dependent and may need to be adjusted for other Android devices.

🚀 Usage

Start the monitoring script

The example below assumes that the script is named "pocmqtt.py".

python pocmqtt.py

The script reads battery information every 30 seconds and publishes the available values via MQTT.

Background operation with tmux

To keep the script running after closing the terminal session, you can use tmux.

1. Create a new tmux session:

tmux new-session -d -s battery_monitor

2. Attach to the session:

tmux attach-session -t battery_monitor

3. Start the script:

python pocmqtt.py

4. Detach from the session without stopping the script:

Press "CTRL + B", followed by "D".

To reconnect later:

tmux attach-session -t battery_monitor

🏠 Integrations

Home Assistant

Add the following MQTT sensors to your "configuration.yaml":

mqtt:
  sensor:
    - name: "Android Battery Level"
      state_topic: "android_device/battery_level"
      unit_of_measurement: "%"
      device_class: battery

    - name: "Android Battery Temperature"
      state_topic: "android_device/battery_temperature"
      unit_of_measurement: "°C"
      device_class: temperature

    - name: "Android Battery Current"
      state_topic: "android_device/battery_current_mA"
      unit_of_measurement: "mA"

    - name: "Android Battery Power"
      state_topic: "android_device/battery_power_W"
      unit_of_measurement: "W"
      device_class: power

    - name: "Android Battery Average Current"
      state_topic: "android_device/battery_current_avg_mA"
      unit_of_measurement: "mA"

    - name: "Android Battery Average Power"
      state_topic: "android_device/battery_power_avg_W"
      unit_of_measurement: "W"
      device_class: power

    - name: "Android Battery Cycle Count"
      state_topic: "android_device/battery_cycle"

    - name: "Android Battery Health"
      state_topic: "android_device/battery_health"

    - name: "Android Battery Status"
      state_topic: "android_device/battery_status"

    - name: "Android Battery Plugged"
      state_topic: "android_device/battery_plugged"

    - name: "Android CPU Temperature"
      state_topic: "android_device/cpu_temperature"
      unit_of_measurement: "°C"
      device_class: temperature

    - name: "Android Charger Temperature"
      state_topic: "android_device/charger_temperature"
      unit_of_measurement: "°C"
      device_class: temperature

Adjust the topic prefix if you use a different device name.

ioBroker Integration

ioBroker can receive the MQTT data using its MQTT adapter.

Step-by-step instructions

1. Install the MQTT adapter:
   
   Open the Adapter section in ioBroker and install the MQTT adapter.

2. Configure the adapter instance:
   
   Create or configure an MQTT client/subscriber instance.
   
   Enter the IP address and port of your MQTT broker.

3. Receive MQTT data:
   
   Once the adapter is running and the Python script publishes data, the corresponding MQTT datapoints become available in ioBroker.
   
   You can find them in the Objects section under the MQTT adapter namespace, for example "mqtt.0".

4. Use the datapoints:
   
   The received values can be used in VIS dashboards, JavaScript scripts, Blockly or automation routines.

🔋 Notes

- Battery information is retrieved using "termux-battery-status".
- Current and power values depend on the information provided by the Android device.
- Average current is calculated from changes in the battery charge counter.
- Negative current values indicate battery discharge; positive values indicate battery charging.
- Battery cycle count is only available on devices that expose this information through Termux:API.
- CPU and charger temperature monitoring depends on the available Android thermal zones.
- Termux Wake-Lock helps prevent CPU sleep but does not guarantee uninterrupted operation. Android battery optimization settings may also need adjustment.

📄 License

This project is open source. License information can be added in a separate LICENSE file.

---

---

<a id="deutsche-version"></a>

## Deutsche Version 🇩🇪

[⬆️ Back to English / Zurück zur englischen Version](#termux-mqtt-battery-monitor)

Termux MQTT Akku-Monitor

Eine schlanke Python-basierte Lösung zur Akkuüberwachung von Android-Geräten mit Termux. Das Skript sammelt Akkuinformationen und überträgt diese regelmäßig per MQTT an einen lokalen oder entfernten Broker.

Ideal zur Integration in ioBroker, Home Assistant und andere MQTT-basierte Smart-Home-Systeme.

📱 Funktionen

- Kontinuierliche Überwachung: Überträgt alle 30 Sekunden aktuelle Akkudaten.
- MQTT-Integration: Kompatibel mit ioBroker, Home Assistant und anderen MQTT-Systemen.
- Umfassende Akkuinformationen: Akkustand, Temperatur, Gesundheit, Ladestatus und Stromverbrauch.
- Leistungsüberwachung: Berechnet die aktuelle Akkuleistung in Watt.
- Durchschnittswerte: Berechnet den durchschnittlichen Strom und die Leistung über ein 10-Minuten-Zeitfenster.
- Ladezyklen: Liest die Anzahl der Akku-Ladezyklen aus, sofern das Android-Gerät diese Information bereitstellt.
- Temperaturüberwachung: Liest CPU- und Laderegler-Temperaturen über Android-Thermal-Zonen aus (geräteabhängig).
- Wake-Lock: Verwendet Termux Wake-Lock, um zu verhindern, dass die CPU in den Ruhezustand wechselt.
- Hintergrundbetrieb: Kann dauerhaft in einer tmux-Sitzung laufen.
- Ressourcenschonend: Für den dauerhaften Betrieb mit möglichst geringem Ressourcenverbrauch ausgelegt.

📋 Voraussetzungen

- Android-Gerät
- Termux
- Termux:API-App
- Python 3
- Paho MQTT Python-Bibliothek
- MQTT-Broker (lokal oder extern)
- Netzwerkverbindung (WLAN oder mobile Daten)

🛠️ Installation

1. Termux installieren

Installiere Termux direkt über den Google Play Store.

2. Termux:API installieren

Installiere zusätzlich die Android-App Termux:API ebenfalls über den Google Play Store.

Beide Anwendungen werden benötigt, um auf die Akkuinformationen des Android-Geräts zugreifen zu können.

3. Termux aktualisieren und benötigte Pakete installieren

Öffne Termux und führe folgende Befehle aus:

pkg update && pkg upgrade
pkg install python tmux git termux-api
pip install paho-mqtt

4. Projekt herunterladen

git clone https://github.com/jogiesp/android-termux-battery-mqtt 

cd termux-battery-mqtt

⚙️ Konfiguration

MQTT-Broker einstellen

Passe die MQTT-Einstellungen im Python-Skript an:

broker = 'DEINE_MQTT_BROKER_IP'
port = 1883
topic_prefix = 'android_device'

Ersetze "DEINE_MQTT_BROKER_IP" durch die IP-Adresse deines MQTT-Brokers.

Mit "topic_prefix" legst du den MQTT-Pfad fest, beispielsweise "tablet", "handy" oder einen anderen Gerätenamen.

Einstellungen für Durchschnittswerte

AVG_WINDOW_S = 600
AVG_MIN_AGE_S = 300

- "AVG_WINDOW_S": Messzeitraum (Standard: 10 Minuten).
- "AVG_MIN_AGE_S": Mindestmessdauer vor der Übertragung von Durchschnittswerten (Standard: 5 Minuten).

📡 MQTT-Datenpunkte

Das Skript veröffentlicht folgende Informationen:

MQTT-Topic| Beschreibung
"android_device/battery_level"| Akkustand (%)
"android_device/battery_temperature"| Akku-Temperatur (°C)
"android_device/battery_health"| Akku-Gesundheit
"android_device/battery_plugged"| Ladeverbindung
"android_device/battery_status"| Ladestatus
"android_device/battery_current_mA"| Strom (mA)
"android_device/battery_power_W"| Leistung (W)
"android_device/battery_current_avg_mA"| Durchschnittsstrom (mA)
"android_device/battery_power_avg_W"| Durchschnittsleistung (W)
"android_device/battery_cycle"| Anzahl der Ladezyklen
"android_device/cpu_temperature"| CPU-Temperatur (°C)
"android_device/charger_temperature"| Laderegler-Temperatur (°C)

Hinweis: Durchschnittswerte werden erst nach ausreichender Messdauer übertragen. Ladezyklen und Thermal-Sensorwerte werden nur veröffentlicht, wenn das Gerät die entsprechenden Daten bereitstellt.

Die Namen der Thermal-Zonen sind geräteabhängig und müssen gegebenenfalls angepasst werden.

🚀 Verwendung

Skript starten

Das folgende Beispiel geht davon aus, dass die Python-Datei "pocmqtt.py" heißt.

python pocmqtt.py

Das Skript liest alle 30 Sekunden die Akkuinformationen aus und überträgt die verfügbaren Werte per MQTT.

Hintergrundbetrieb mit tmux

Mit tmux kann das Skript auch nach dem Schließen des Terminals weiterlaufen.

1. Neue tmux-Sitzung erstellen:

tmux new-session -d -s battery_monitor

2. Sitzung öffnen:

tmux attach-session -t battery_monitor

3. Skript starten:

python pocmqtt.py

4. Sitzung verlassen, ohne das Skript zu beenden:

"STRG + B" drücken, anschließend "D".

Später kannst du die Sitzung wieder öffnen:

tmux attach-session -t battery_monitor

🏠 Integration

Home Assistant

Die MQTT-Sensoren können mit den YAML-Beispielen aus der englischen Dokumentation oben in der "configuration.yaml" eingerichtet werden.

Passe dabei den Topic-Präfix an deinen Gerätenamen an.

ioBroker

ioBroker kann die MQTT-Daten über den MQTT-Adapter empfangen.

Schritt-für-Schritt-Anleitung

1. MQTT-Adapter installieren:
   
   Öffne in ioBroker den Bereich Adapter und installiere den MQTT-Adapter.

2. Adapter-Instanz konfigurieren:
   
   Erstelle oder konfiguriere eine MQTT-Client/Subscriber-Instanz.
   
   Trage die IP-Adresse und den Port deines MQTT-Brokers ein.

3. MQTT-Daten empfangen:
   
   Sobald der Adapter läuft und das Python-Skript Daten sendet, werden die entsprechenden MQTT-Datenpunkte in ioBroker verfügbar.
   
   Du findest sie im Objektbaum unter dem MQTT-Adapter, beispielsweise "mqtt.0".

4. Datenpunkte verwenden:
   
   Die empfangenen Werte können in VIS-Dashboards, JavaScript-Skripten, Blockly oder anderen Automatisierungen verwendet werden.

🔋 Hinweise

- Die Akkuinformationen werden über "termux-battery-status" ausgelesen.
- Strom- und Leistungswerte hängen von den Angaben des Android-Geräts ab.
- Der Durchschnittsstrom wird anhand der Veränderung des Akku-Ladungszählers berechnet.
- Negative Stromwerte bedeuten Entladung, positive Stromwerte bedeuten Laden.
- Die Ladezyklen werden nur angezeigt, wenn das Gerät diese Information über Termux:API bereitstellt.
- Die CPU- und Laderegler-Temperaturen hängen von den verfügbaren Thermal-Zonen ab.
- Termux Wake-Lock hilft, den Ruhezustand der CPU zu verhindern, garantiert aber keinen unterbrechungsfreien Betrieb. Gegebenenfalls müssen zusätzlich die Android-Energiespareinstellungen angepasst werden.

📄 Lizenz

Dieses Projekt ist Open Source. Lizenzinformationen können in einer separaten LICENSE-Datei ergänzt werden.
