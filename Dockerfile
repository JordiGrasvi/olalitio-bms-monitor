FROM python:3.11-slim

LABEL org.opencontainers.image.source="https://github.com/JordiGrasvi/olalitio-bms-monitor" \
	  org.opencontainers.image.description="Xiaoxiang BMS monitor que publica dades a MQTT" \
	  org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 \
	PYTHONUNBUFFERED=1

WORKDIR /app

# Dependències de sistema mínimes (bluetooth + build utils si cal unwheel)
RUN apt-get update && apt-get install -y --no-install-recommends \
	bluetooth bluez bluez-tools libglib2.0-dev libbluetooth-dev dbus \
	pkg-config gcc \
	&& apt-get clean \
	&& rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

# Copiem requirements i instal·lem (layer cacheable)
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copiem només el codi necessari
COPY xiaoxiang_bms.py mqtt_publisher_simple.py bms_to_mqtt_simple.py ./

# Variables d'entorn per defecte (es poden sobreescriure en run/compose)
ENV BMS_MAC_ADDRESS="" \
	MQTT_BROKER_HOST="" \
	MQTT_BROKER_PORT="1883" \
	MQTT_USERNAME="" \
	MQTT_PASSWORD="" \
	MQTT_BASE_TOPIC="olalitio" \
	MONITORING_INTERVAL="30" \
	LOG_LEVEL="INFO"

# IMPORTANT: Necessitem accés al system bus D-Bus (socket propietat root:messagebus 660).
# L'usuari no root fallava (Connection reset/Broken pipe). Executem com root per estabilitat BLE.
# Si més endavant vols tornar a usuari no root caldrà afegir-lo al mateix GID que 'messagebus' del host
# (o canviar permisos del socket via script d'entrada) — més complex i fràgil.
USER root

# Assegurem variable del system bus (normalment no cal, però ajuda en entorns especials)
ENV DBUS_SYSTEM_BUS_ADDRESS=unix:path=/var/run/dbus/system_bus_socket

ENTRYPOINT ["python", "bms_to_mqtt_simple.py"]