#!/usr/bin/env python3
"""
Monitor BMS Xiaoxiang amb publicació MQTT - Versió simple per Docker
Utilitza només paho-mqtt sense asyncio-mqtt
"""

import asyncio
import logging
import os
import sys
import argparse
import time
from xiaoxiang_bms import XiaoxiangBMS
from mqtt_publisher_simple import SimpleMQTTPublisher

# Configurar logging amb timestamps forçats
import sys
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    stream=sys.stdout,
    force=True
)
logger = logging.getLogger(__name__)

class BMSToMQTTSimple:
    """Monitor BMS amb publicació MQTT simple"""
    
    def __init__(self, bms_mac, mqtt_host, mqtt_port=1883, mqtt_user=None, mqtt_pass=None, base_topic="olalitio"):
        self.bms = XiaoxiangBMS(bms_mac)
        self.mqtt_publisher = SimpleMQTTPublisher(
            broker_host=mqtt_host,
            broker_port=mqtt_port,
            username=mqtt_user,
            password=mqtt_pass,
            base_topic=base_topic
        )
        self.running = False
    
    async def read_and_publish_once(self):
        """Llegeix dades del BMS i les publica una vegada"""
        try:
            # Connectar MQTT
            if not self.mqtt_publisher.connect():
                logger.error("No s'ha pogut connectar al broker MQTT")
                return False
            
            # Llegir dades del BMS
            logger.info("Llegint dades del BMS...")
            
            # Connectar al BMS
            if not await self.bms.connect():
                logger.error("No s'ha pogut connectar al BMS")
                return False
            
            try:
                # Llegir informació bàsica
                basic_info = await self.bms.get_basic_info()
                if not basic_info:
                    logger.error("No s'han pogut llegir dades bàsiques del BMS")
                    return False
                
                # Llegir voltatges de cel·les
                cell_voltages = await self.bms.get_cell_voltages()
                
                # Crear estructura de dades
                bms_data = {
                    "voltage": basic_info.get("voltage", 0),
                    "current": basic_info.get("current", 0),
                    "soc": basic_info.get("soc_percentage", 0),
                    "temperature": basic_info.get("temperature_1", 0),
                    "capacity": basic_info.get("nominal_capacity", 0),
                    "cycle_count": basic_info.get("cycles", 0),
                    "power": basic_info.get("voltage", 0) * basic_info.get("current", 0),
                    "status": "Charging" if basic_info.get("current", 0) > 0 else "Discharging" if basic_info.get("current", 0) < 0 else "Idle",
                    "cells": cell_voltages
                }
                
            finally:
                await self.bms.disconnect()
            
            if not bms_data:
                logger.error("No s'han pogut llegir dades del BMS")
                return False
            
            # Publicar a MQTT
            success = self.mqtt_publisher.publish_bms_data(bms_data)
            
            if success:
                logger.info(f"Dades publicades: SOC {bms_data.get('soc', 0)}%, "
                          f"V {bms_data.get('voltage', 0):.2f}V, "
                          f"I {bms_data.get('current', 0):.2f}A, "
                          f"T {bms_data.get('temperature', 0):.1f}°C")
            
            return success
            
        except Exception as e:
            logger.error(f"Error en lectura/publicació: {e}")
            return False
    
    async def monitor_continuous(self, interval=30):
        """Monitorització contínua"""
        logger.info(f"Iniciant monitorització contínua cada {interval} segons...")
        self.running = True
        
        # Connectar MQTT una vegada
        if not self.mqtt_publisher.connect():
            logger.error("No s'ha pogut connectar al broker MQTT")
            return
        
        try:
            while self.running:
                try:
                    # Connectar al BMS
                    if not await self.bms.connect():
                        logger.error(f"❌ No s'ha pogut connectar al BMS - Reintentant en {interval}s...")
                        await asyncio.sleep(interval)
                        continue
                    
                    try:
                        # Llegir informació bàsica
                        basic_info = await self.bms.get_basic_info()
                        if not basic_info:
                            logger.error("❌ No s'han pogut llegir dades bàsiques del BMS")
                            await asyncio.sleep(interval)
                            continue
                        
                        # Llegir voltatges de cel·les
                        cell_voltages = await self.bms.get_cell_voltages()
                        
                        # Crear estructura de dades
                        bms_data = {
                            "voltage": basic_info.get("voltage", 0),
                            "current": basic_info.get("current", 0),
                            "soc": basic_info.get("soc_percentage", 0),
                            "temperature": basic_info.get("temperature_1", 0),
                            "capacity": basic_info.get("nominal_capacity", 0),
                            "cycle_count": basic_info.get("cycles", 0),
                            "power": basic_info.get("voltage", 0) * basic_info.get("current", 0),
                            "status": "Charging" if basic_info.get("current", 0) > 0 else "Discharging" if basic_info.get("current", 0) < 0 else "Idle",
                            "cells": cell_voltages
                        }
                        
                    finally:
                        await self.bms.disconnect()
                    
                    if bms_data:
                        # Publicar a MQTT
                        success = self.mqtt_publisher.publish_bms_data(bms_data)
                        
                        if success:
                            logger.info(f"✅ Dades publicades: SOC {bms_data.get('soc', 0)}%, "
                                      f"V {bms_data.get('voltage', 0):.2f}V, "
                                      f"I {bms_data.get('current', 0):.2f}A, "
                                      f"T {bms_data.get('temperature', 0):.1f}°C, "
                                      f"Cicles: {bms_data.get('cycle_count', 0)}")
                        else:
                            logger.error("❌ Error publicant dades a MQTT - Verificant connexió...")
                    else:
                        logger.error("No s'han pogut llegir dades del BMS")
                    
                except Exception as e:
                    logger.error(f"Error en cicle de monitorització: {e}")
                
                # Esperar interval
                if self.running:
                    await asyncio.sleep(interval)
                    
        except KeyboardInterrupt:
            logger.info("Interromput per l'usuari")
        finally:
            self.running = False
            self.mqtt_publisher.disconnect()
    
    def stop(self):
        """Atura la monitorització"""
        self.running = False

async def main():
    """Funció principal"""
    parser = argparse.ArgumentParser(description='Monitor BMS Xiaoxiang -> MQTT (Simple)')
    parser.add_argument('--once', action='store_true', help='Executa només una lectura')
    args = parser.parse_args()
    
    # Configuració des de variables d'entorn
    BMS_MAC_ADDRESS = os.getenv("BMS_MAC_ADDRESS", "")
    MQTT_BROKER_HOST = os.getenv("MQTT_BROKER_HOST", "")
    MQTT_BROKER_PORT = int(os.getenv("MQTT_BROKER_PORT", "1883"))
    MQTT_USERNAME = os.getenv("MQTT_USERNAME", "") or None
    MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "") or None
    MQTT_BASE_TOPIC = os.getenv("MQTT_BASE_TOPIC", "olalitio")
    MONITORING_INTERVAL = int(os.getenv("MONITORING_INTERVAL", "30"))
    
    # Configurar logging
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    logging.getLogger().setLevel(getattr(logging, log_level, logging.INFO))
    
    # Validar configuració
    if not BMS_MAC_ADDRESS:
        logger.error("❌ BMS_MAC_ADDRESS no definida")
        return
    if not MQTT_BROKER_HOST:
        logger.error("❌ MQTT_BROKER_HOST no definida")
        return
    
    logger.info(f"🔧 Configuració:")
    logger.info(f"  📱 BMS MAC: {BMS_MAC_ADDRESS}")
    logger.info(f"  🌐 MQTT Broker: {MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}")
    logger.info(f"  🔐 MQTT Auth: {'Sí' if MQTT_USERNAME else 'No'}")
    logger.info(f"  📊 Base Topic: {MQTT_BASE_TOPIC}")
    logger.info(f"  ⏱️  Interval: {MONITORING_INTERVAL}s")
    logger.info(f"  📝 Log Level: {log_level}")
    
    # Crear instància
    bms_mqtt = BMSToMQTTSimple(
        bms_mac=BMS_MAC_ADDRESS,
        mqtt_host=MQTT_BROKER_HOST,
        mqtt_port=MQTT_BROKER_PORT,
        mqtt_user=MQTT_USERNAME,
        mqtt_pass=MQTT_PASSWORD,
        base_topic=MQTT_BASE_TOPIC
    )
    
    try:
        if args.once:
            logger.info("Executant lectura única del BMS -> MQTT")
            success = await bms_mqtt.read_and_publish_once()
            if success:
                print("✅ Dades publicades correctament")
            else:
                print("❌ Error publicant dades")
                sys.exit(1)
        else:
            # Monitorització contínua
            await bms_mqtt.monitor_continuous(MONITORING_INTERVAL)
    
    except KeyboardInterrupt:
        logger.info("Interromput per l'usuari")
        bms_mqtt.stop()
    except Exception as e:
        logger.error(f"Error inesperat: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())