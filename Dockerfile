# Versió offline que utilitza paquets locals
FROM python:3.11-slim

WORKDIR /app

# Copiar només els paquets necessaris del venv local
COPY venv/lib/python3.11/site-packages/bleak/ /usr/local/lib/python3.11/site-packages/bleak/
COPY venv/lib/python3.11/site-packages/bleak-1.0.1.dist-info/ /usr/local/lib/python3.11/site-packages/bleak-1.0.1.dist-info/
COPY venv/lib/python3.11/site-packages/paho/ /usr/local/lib/python3.11/site-packages/paho/
COPY venv/lib/python3.11/site-packages/paho_mqtt-2.1.0.dist-info/ /usr/local/lib/python3.11/site-packages/paho_mqtt-2.1.0.dist-info/
COPY venv/lib/python3.11/site-packages/dbus_fast/ /usr/local/lib/python3.11/site-packages/dbus_fast/
COPY venv/lib/python3.11/site-packages/dbus_fast-2.44.2.dist-info/ /usr/local/lib/python3.11/site-packages/dbus_fast-2.44.2.dist-info/
COPY venv/lib/python3.11/site-packages/typing_extensions.py /usr/local/lib/python3.11/site-packages/typing_extensions.py
COPY venv/lib/python3.11/site-packages/typing_extensions-4.14.1.dist-info/ /usr/local/lib/python3.11/site-packages/typing_extensions-4.14.1.dist-info/

# Copiar codi Python
COPY xiaoxiang_bms.py ./
COPY mqtt_publisher_simple.py ./
COPY bms_to_mqtt_simple.py ./

# Variables d'entorn
ENV BMS_MAC_ADDRESS=""
ENV MQTT_BROKER_HOST=""
ENV MQTT_BROKER_PORT="1883"
ENV MQTT_USERNAME=""
ENV MQTT_PASSWORD=""
ENV MONITORING_INTERVAL="30"
ENV LOG_LEVEL="INFO"

# Punt d'entrada
ENTRYPOINT ["python3", "bms_to_mqtt_simple.py"]