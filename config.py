#!/usr/bin/env python3
"""
Configuració per BMS to MQTT
"""

# Configuració del BMS
BMS_MAC_ADDRESS = "XX:XX:XX:XX:XX:XX"  # Canvia per la MAC del teu BMS

# Configuració MQTT
MQTT_BROKER_HOST = "192.168.1.100"  # Canvia per la IP del teu broker MQTT/Home Assistant
MQTT_BROKER_PORT = 1883
MQTT_USERNAME = None  # Canvia si necessites autenticació
MQTT_PASSWORD = None  # Canvia si necessites autenticació

# Configuració de monitorització
MONITORING_INTERVAL = 30  # segons entre lectures

# Configuració de logging
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR

# Topics MQTT (han de coincidir amb la configuració de Home Assistant)
MQTT_TOPICS = {
    "voltage": "olalitio/info/voltage",
    "current": "olalitio/info/current", 
    "capacity": "olalitio/info/capacity",
    "soc": "olalitio/info/soc",
    "temperature": "olalitio/info/temperature",
    "state": "olalitio/info/state",
    "cycle_count": "olalitio/info/cycle_count",
    "cell_1": "olalitio/info/cell_1",
    "cell_2": "olalitio/info/cell_2",
    "cell_3": "olalitio/info/cell_3",
    "cell_4": "olalitio/info/cell_4",
    "status": "olalitio/status"
}