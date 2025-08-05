#!/usr/bin/env python3
"""
Publisher MQTT simple utilitzant només paho-mqtt (sense asyncio-mqtt)
Per utilitzar en Docker quan hi ha problemes de dependències
"""

import json
import logging
import paho.mqtt.client as mqtt
import time

logger = logging.getLogger(__name__)

class SimpleMQTTPublisher:
    """Publisher MQTT simple"""
    
    def __init__(self, broker_host, broker_port=1883, username=None, password=None, base_topic="olalitio"):
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.username = username
        self.password = password
        self.base_topic = base_topic
        self.client = None
        self.connected = False
        self.last_connection_check = 0
        self.connection_check_interval = 120  # Verificar connexió cada 2 minuts
    
    def connect(self):
        """Connecta al broker MQTT"""
        try:
            self.client = mqtt.Client()
            
            # Configurar callbacks
            self.client.on_connect = self._on_connect
            self.client.on_disconnect = self._on_disconnect
            
            # Autenticació si cal
            if self.username and self.password:
                self.client.username_pw_set(self.username, self.password)
            
            logger.info(f"Connectant al broker MQTT {self.broker_host}:{self.broker_port}...")
            self.client.connect(self.broker_host, self.broker_port, 60)
            
            # Esperar connexió
            timeout = 10
            start_time = time.time()
            while not self.connected and (time.time() - start_time) < timeout:
                self.client.loop(timeout=0.1)
                time.sleep(0.1)
            
            if not self.connected:
                raise Exception("Timeout connectant al broker MQTT")
            
            logger.info(f"Connectat al broker MQTT {self.broker_host}:{self.broker_port}")
            return True
            
        except Exception as e:
            logger.error(f"Error connectant al broker MQTT: {e}")
            return False
    
    def _on_connect(self, client, userdata, flags, rc):
        """Callback de connexió"""
        if rc == 0:
            self.connected = True
        else:
            logger.error(f"Error de connexió MQTT: {rc}")
    
    def _on_disconnect(self, client, userdata, rc):
        """Callback de desconnexió"""
        self.connected = False
        if rc != 0:
            logger.warning(f"Desconnexió inesperada del broker MQTT (codi: {rc})")
        else:
            logger.info("Desconnectat del broker MQTT")
    
    def is_connected(self):
        """Verifica si està connectat al broker"""
        if not self.client:
            return False
        
        # Verificar connexió periòdicament
        current_time = time.time()
        if current_time - self.last_connection_check > self.connection_check_interval:
            self.last_connection_check = current_time
            
            # Intentar ping al broker
            try:
                if self.connected:
                    # Publicar un missatge de test per verificar connexió
                    test_topic = f"{self.base_topic}/heartbeat"
                    result = self.client.publish(test_topic, str(int(current_time)), qos=0)
                    if result.rc != mqtt.MQTT_ERR_SUCCESS:
                        logger.warning("Connexió MQTT sembla inestable")
                        self.connected = False
                        return False
                    else:
                        logger.debug("Heartbeat MQTT enviat correctament")
            except Exception as e:
                logger.warning(f"Error verificant connexió MQTT: {e}")
                self.connected = False
                return False
        
        return self.connected
    
    def ensure_connection(self):
        """Assegura que hi ha connexió, reconnecta si cal"""
        if not self.is_connected():
            logger.info("Reconnectant al broker MQTT...")
            return self.connect()
        return True
    
    def validate_sensor_data(self, sensor_name, value):
        """Valida les dades dels sensors abans de publicar"""
        if sensor_name == "temperature":
            # Filtrar temperatures superiors a 149°C
            if value > 149:
                logger.warning(f"🌡️ Temperatura superior a 149°C detectada: {value}°C - No es publicarà")
                return False
        
        return True
    
    def publish_bms_data(self, bms_data):
        """Publica dades del BMS"""
        # Assegurar connexió abans de publicar
        if not self.ensure_connection():
            logger.error("No s'ha pogut establir connexió amb el broker MQTT")
            return False
        
        try:
            # Utilitzar el base_topic configurat
            info_topic = f"{self.base_topic}/info"
            logger.info(f"Base topic configurat: {self.base_topic}")
            
            # Publicar cada sensor individualment segons els topics definits
            sensors = {
                "voltage": bms_data.get("voltage", 0),
                "current": bms_data.get("current", 0),
                "soc": bms_data.get("soc", 0),
                "temperature": bms_data.get("temperature", 0),
                "capacity": bms_data.get("capacity", 0),
                "state": bms_data.get("status", "Unknown"),
                "cycle_count": bms_data.get("cycle_count", 0)
            }
            
            for sensor_name, value in sensors.items():
                # Validar dades abans de publicar
                if not self.validate_sensor_data(sensor_name, value):
                    continue  # Saltar aquest sensor si les dades són errònies
                
                topic = f"{info_topic}/{sensor_name}"
                payload = str(value)
                
                logger.info(f"Publicant: {topic} = {payload}")
                result = self.client.publish(topic, payload, qos=1, retain=True)
                if result.rc != mqtt.MQTT_ERR_SUCCESS:
                    logger.error(f"❌ Error publicant {sensor_name}: {result.rc}")
                    return False
                else:
                    logger.info(f"✅ Publicat correctament: {topic}")
                    # Esperar confirmació
                    result.wait_for_publish(timeout=5)
                    
            
            # Publicar cel·les si existeixen
            if "cells" in bms_data and bms_data["cells"]:
                for i, cell_voltage in enumerate(bms_data["cells"]):
                    topic = f"{info_topic}/cell_{i+1}"
                    payload = str(cell_voltage)
                    logger.info(f"Publicant cel·la: {topic} = {payload}")
                    result = self.client.publish(topic, payload, qos=1, retain=True)
                    if result.rc != mqtt.MQTT_ERR_SUCCESS:
                        logger.error(f"❌ Error publicant cel·la {i+1}: {result.rc}")
                    else:
                        logger.info(f"✅ Cel·la {i+1} publicada correctament")
            
            # Publicar estat de disponibilitat
            availability_topic = f"{self.base_topic}/availability"
            logger.info(f"Publicant disponibilitat: {availability_topic} = online")
            self.client.publish(availability_topic, "online", qos=1, retain=True)
            
            logger.info(f"Totes les dades publicades correctament. SOC: {bms_data.get('soc', 0)}%, Estat: {bms_data.get('status', 'Unknown')}")
            return True
            
        except Exception as e:
            logger.error(f"Error publicant dades: {e}")
            return False
    
    def disconnect(self):
        """Desconnecta del broker"""
        if self.client and self.connected:
            # Publicar estat offline
            base_topic = "homeassistant/sensor/bms"
            availability_topic = f"{base_topic}/availability"
            self.client.publish(availability_topic, "offline", qos=1, retain=True)
            
            self.client.disconnect()
            self.client.loop_stop()
            logger.info("Desconnectat del broker MQTT")