# 🔋 Olalitio BMS Monitor

Monitor per a sistemes de gestió de bateries (BMS) Xiaoxiang que publica dades a MQTT per integració amb Home Assistant.

## 🚀 Característiques

- 📡 **Connexió Bluetooth** amb BMS Xiaoxiang
- 📊 **Publicació MQTT** de totes les dades del BMS
- 🏠 **Integració Home Assistant** automàtica
- 🐳 **Docker** ready amb imatges pre-construïdes
- 🌡️ **Filtratge de dades** errònies (temperatures > 149°C)
- 🔄 **Reconnexió automàtica** en cas de pèrdua de connexió
- 📝 **Logs detallats** amb timestamps i emojis

## 📊 Dades monitoritzades

- **Voltatge total** de la bateria
- **Corrent** de càrrega/descàrrega
- **SOC** (State of Charge) - percentatge de càrrega
- **Temperatura** del BMS
- **Capacitat** de la bateria
- **Estat** (Idle, Charging, Discharging)
- **Cicles** de càrrega
- **Voltatges individuals** de cada cel·la

## 🐳 Ús amb Docker (Recomanat)

### 1. Configuració ràpida

```bash
# Descarregar la imatge (GHCR)
docker pull ghcr.io/jordigrasvi/olalitio-bms-monitor:latest

# Executar amb docker compose
docker compose up -d
```

### 2. Variables d'entorn

Crea un fitxer `.env` basat en `.env.example`:

```bash
# Configuració del BMS Olalitio
BMS_MAC_ADDRESS=XX:XX:XX:XX:XX:XX
MQTT_BROKER_HOST=192.168.1.100
MQTT_BROKER_PORT=1883
MQTT_USERNAME=
MQTT_PASSWORD=
MQTT_BASE_TOPIC=olalitio
MONITORING_INTERVAL=30
LOG_LEVEL=INFO
```

### 3. Docker Compose

```yaml
services:
  bms-monitor:
  image: ghcr.io/jordigrasvi/olalitio-bms-monitor:latest
    container_name: olalitio-bms-monitor
    restart: unless-stopped
    
    # Accés a Bluetooth del host
    privileged: true
    network_mode: host
    
    # Variables d'entorn
    environment:
      - BMS_MAC_ADDRESS=${BMS_MAC_ADDRESS}
      - MQTT_BROKER_HOST=${MQTT_BROKER_HOST}
      - MQTT_BROKER_PORT=${MQTT_BROKER_PORT}
      - MQTT_USERNAME=${MQTT_USERNAME}
      - MQTT_PASSWORD=${MQTT_PASSWORD}
      - MQTT_BASE_TOPIC=${MQTT_BASE_TOPIC}
      - MONITORING_INTERVAL=${MONITORING_INTERVAL}
      - LOG_LEVEL=${LOG_LEVEL}
    
    # Volums per logs i Bluetooth
    volumes:
      - ./logs:/app/logs
      - /var/run/dbus:/var/run/dbus:ro
      - /sys/class/bluetooth:/sys/class/bluetooth:ro
    
    # Dispositius Bluetooth
    devices:
      - /dev/bus/usb:/dev/bus/usb
      - /dev/rfkill:/dev/rfkill
      - /dev/vhci:/dev/vhci
    
    # Capacitats necessàries per Bluetooth
    cap_add:
      - NET_ADMIN
      - SYS_ADMIN
      - NET_RAW
      - SYS_RAWIO
```

## 🔧 Instal·lació manual

### 1. Requisits

- Python 3.8+
- Bluetooth activat
- Accés root per Bluetooth

### 2. Instal·lació

```bash
# Clonar repositori
git clone https://github.com/username/olalitio-bms-monitor.git
cd olalitio-bms-monitor

# Crear entorn virtual
python3 -m venv venv
source venv/bin/activate

# Instal·lar dependències
pip install -r requirements.txt

# Configurar variables d'entorn
cp .env.example .env
# Editar .env amb les teves dades

# Executar
python bms_to_mqtt_simple.py
```

## 📡 Topics MQTT

Les dades es publiquen als següents topics:

```
{MQTT_BASE_TOPIC}/info/voltage          # Voltatge total (V)
{MQTT_BASE_TOPIC}/info/current          # Corrent (A)
{MQTT_BASE_TOPIC}/info/soc              # SOC (%)
{MQTT_BASE_TOPIC}/info/temperature      # Temperatura (°C)
{MQTT_BASE_TOPIC}/info/capacity         # Capacitat (Ah)
{MQTT_BASE_TOPIC}/info/state            # Estat (Idle/Charging/Discharging)
{MQTT_BASE_TOPIC}/info/cycle_count      # Cicles de càrrega
{MQTT_BASE_TOPIC}/info/cell_1           # Voltatge cel·la 1 (V)
{MQTT_BASE_TOPIC}/info/cell_2           # Voltatge cel·la 2 (V)
{MQTT_BASE_TOPIC}/info/cell_3           # Voltatge cel·la 3 (V)
{MQTT_BASE_TOPIC}/info/cell_4           # Voltatge cel·la 4 (V)
{MQTT_BASE_TOPIC}/availability          # online/offline
```

## 🏠 Integració Home Assistant

El monitor és compatible amb l'auto-discovery de Home Assistant. Les entitats apareixeran automàticament a:

- **Sensors:** Voltatge, corrent, SOC, temperatura, etc.
- **Dispositiu:** "Olalitio BMS Monitor"
- **Àrea:** Configurable

## 🛡️ Filtratge de dades

El sistema filtra automàticament:

- **Temperatures > 149°C:** No es publiquen (error del sensor)
- **Reconnexió automàtica:** En cas de pèrdua de connexió Bluetooth o MQTT

## 📝 Logs

Els logs inclouen:

```
2025-07-31 11:30:40 - mqtt_publisher_simple - INFO - 🌡️ Temperatura superior a 149°C detectada: 250.9°C - No es publicarà
2025-07-31 11:30:40 - mqtt_publisher_simple - INFO - ✅ Publicat correctament: olalitio/info/temperature
```

## 🔍 Troubleshooting

### Problemes de connexió Bluetooth

```bash
# Verificar Bluetooth
sudo systemctl status bluetooth
sudo hciconfig hci0 up

# Escanejar dispositius
sudo hcitool lescan
```

### Problemes MQTT

```bash
# Verificar connexió MQTT
mosquitto_pub -h BROKER_IP -t test -m "hello"
```

### Logs del contenidor

```bash
# Veure logs en temps real
docker logs -f olalitio-bms-monitor

# Veure últims logs
docker logs --tail 50 olalitio-bms-monitor
```

## 🤝 Contribucions

Les contribucions són benvingudes! Si us plau:

1. Fork del repositori
2. Crea una branca per la teva feature
3. Commit dels canvis
4. Push a la branca
5. Obre un Pull Request

## 📄 Llicència

Aquest projecte està sota llicència MIT. Veure `LICENSE` per més detalls.

## 🙏 Agraïments

- Comunitat Home Assistant
- Desenvolupadors de les llibreries Bluetooth Python
- Comunitat Docker

---

**Fet amb ❤️ per la comunitat de domòtica**