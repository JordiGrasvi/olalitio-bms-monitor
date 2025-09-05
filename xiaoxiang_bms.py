#!/usr/bin/env python3
"""
Xiaoxiang BMS Bluetooth Reader
Llegeix dades del BMS Olailio via Bluetooth BLE
"""

import asyncio
import struct
from bleak import BleakClient, BleakScanner
from typing import Optional, Dict, Any
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class XiaoxiangBMS:
    """Classe per comunicar amb el BMS Xiaoxiang via Bluetooth"""
    
    # UUIDs típics per BMS Xiaoxiang (poden variar segons el model)
    UART_SERVICE_UUID = "0000ff00-0000-1000-8000-00805f9b34fb"
    UART_TX_CHAR_UUID = "0000ff02-0000-1000-8000-00805f9b34fb"  # Per enviar dades
    UART_RX_CHAR_UUID = "0000ff01-0000-1000-8000-00805f9b34fb"  # Per rebre dades
    
    # Comandes del protocol Xiaoxiang
    CMD_BASIC_INFO = bytes([0xDD, 0xA5, 0x03, 0x00, 0xFF, 0xFD, 0x77])
    CMD_CELL_VOLTAGES = bytes([0xDD, 0xA5, 0x04, 0x00, 0xFF, 0xFC, 0x77])
    CMD_HARDWARE_VERSION = bytes([0xDD, 0xA5, 0x05, 0x00, 0xFF, 0xFB, 0x77])
    
    def __init__(self, mac_address: str):
        self.mac_address = mac_address
        self.client: Optional[BleakClient] = None
        self.data_buffer = bytearray()
        
    async def scan_devices(self) -> Dict[str, str]:
        """Escaneja dispositius Bluetooth BLE disponibles"""
        logger.info("Escanejant dispositius BLE...")
        devices = await BleakScanner.discover(timeout=10.0)
        
        found_devices = {}
        for device in devices:
            if device.name:
                found_devices[device.address] = device.name
                logger.info(f"Trobat: {device.address} - {device.name}")
        
        return found_devices
    
    async def connect(self) -> bool:
        """Connecta al BMS amb reintents escalats i retard inicial per estabilitzar l'stack BLE"""
        backoffs = [0.5, 1.0, 2.0, 4.0]
        for attempt, wait in enumerate(backoffs, start=1):
            try:
                if attempt == 1:
                    # Petita espera inicial perquè el contenidor recent arrencat estableixi DBus i bluez
                    await asyncio.sleep(0.5)
                logger.info(f"Connectant a {self.mac_address} (intent {attempt}/{len(backoffs)})...")
                self.client = BleakClient(self.mac_address, timeout=20.0)
                await self.client.connect()
                if self.client.is_connected:
                    logger.info("Connectat correctament!")
                    # Llistar serveis (pot ajudar a diagnosticar diferències d'entorn)
                    try:
                        services = self.client.services
                        for service in services:
                            logger.debug(f"Servei: {service.uuid}")
                            for char in service.characteristics:
                                logger.debug(f"  Característica: {char.uuid} - {char.properties}")
                    except Exception as se:
                        logger.debug(f"No s'han pogut enumerar serveis: {se}")
                    return True
                else:
                    logger.error("No s'ha pogut connectar (estat no connectat)")
            except Exception as e:
                logger.error(f"Error connectant (intent {attempt}): {e}")
            await asyncio.sleep(wait)
        return False
    
    async def disconnect(self):
        """Desconnecta del BMS"""
        if self.client and self.client.is_connected:
            await self.client.disconnect()
            logger.info("Desconnectat")
    
    def _notification_handler(self, sender, data):
        """Gestiona les notificacions rebudes del BMS"""
        logger.info(f"Dades rebudes de {sender}: {data.hex()}")
        self.data_buffer.extend(data)
    
    async def send_command(self, command: bytes) -> bytes:
        """Envia una comanda al BMS i espera la resposta"""
        if not self.client or not self.client.is_connected:
            raise Exception("No connectat al BMS")
        
        try:
            # Neteja el buffer
            self.data_buffer.clear()
            
            # Subscriu a notificacions
            await self.client.start_notify(self.UART_RX_CHAR_UUID, self._notification_handler)
            
            # Envia la comanda
            await self.client.write_gatt_char(self.UART_TX_CHAR_UUID, command)
            logger.info(f"Comanda enviada: {command.hex()}")
            
            # Espera la resposta
            await asyncio.sleep(1)
            
            # Para les notificacions
            await self.client.stop_notify(self.UART_RX_CHAR_UUID)
            
            return bytes(self.data_buffer)
            
        except Exception as e:
            logger.error(f"Error enviant comanda: {e}")
            return b""
    
    def parse_basic_info(self, data: bytes) -> Dict[str, Any]:
        """Parseja la informació bàsica del BMS"""
        if len(data) < 20:
            logger.warning("Dades insuficients per parsejar informació bàsica")
            return {}
        
        try:
            # Mostra les dades crues per debug
            logger.info(f"Dades crues rebudes ({len(data)} bytes): {data.hex()}")
            
            # El format pot variar segons el model, aquest és un exemple típic
            voltage = struct.unpack('>H', data[4:6])[0] / 100.0  # Voltatge total en V
            current = struct.unpack('>h', data[6:8])[0] / 100.0  # Corrent en A
            remaining_capacity = struct.unpack('>H', data[8:10])[0] / 100.0  # Capacitat restant en Ah
            nominal_capacity = struct.unpack('>H', data[10:12])[0] / 100.0  # Capacitat nominal en Ah
            cycles = struct.unpack('>H', data[12:14])[0]  # Cicles
            production_date = struct.unpack('>H', data[14:16])[0] if len(data) > 15 else 0  # Data de producció
            balance_status = struct.unpack('>H', data[16:18])[0] if len(data) > 17 else 0  # Estat d'equilibri
            protection_status = struct.unpack('>H', data[18:20])[0] if len(data) > 19 else 0  # Estat de protecció
            
            # Temperatures - basant-nos en l'anàlisi anterior
            temp1, temp2 = None, None
            
            # Temperatura 1: posició 27-29, format Kelvin*10 -> Celsius
            if len(data) >= 29:
                temp1_raw = struct.unpack('>H', data[27:29])[0]
                temp1 = temp1_raw / 10.0 - 273.15
                logger.info(f"Temperatura 1: {temp1:.1f}°C (raw: {temp1_raw})")
            
            # Temperatura 2: posició 23-25, format diferent
            if len(data) >= 25:
                temp2_raw = struct.unpack('>H', data[23:25])[0]
                # Provem diferents formats per la temperatura 2
                temp2_options = [
                    temp2_raw / 100.0,  # Divisió per 100
                    temp2_raw / 10.0 - 273.15,  # Kelvin a Celsius
                    (temp2_raw - 2731) / 10.0 if temp2_raw > 2731 else None  # Offset
                ]
                
                # Seleccionem el valor més raonable
                for temp_val in temp2_options:
                    if temp_val is not None and 0 <= temp_val <= 80:
                        temp2 = temp_val
                        break
                
                if temp2 is None and temp2_raw > 0:
                    temp2 = temp2_raw / 100.0  # Fallback
                
                logger.info(f"Temperatura 2: {temp2:.1f}°C (raw: {temp2_raw})")
            
            return {
                'voltage': voltage,
                'current': current,
                'remaining_capacity': remaining_capacity,
                'nominal_capacity': nominal_capacity,
                'cycles': cycles,
                'production_date': production_date,
                'balance_status': balance_status,
                'protection_status': protection_status,
                'temperature_1': temp1,
                'temperature_2': temp2,
                'soc_percentage': (remaining_capacity / nominal_capacity * 100) if nominal_capacity > 0 else 0
            }
            
        except Exception as e:
            logger.error(f"Error parseant dades bàsiques: {e}")
            return {}
    
    async def get_basic_info(self) -> Dict[str, Any]:
        """Obté la informació bàsica del BMS"""
        data = await self.send_command(self.CMD_BASIC_INFO)
        return self.parse_basic_info(data)
    
    async def get_cell_voltages(self) -> list:
        """Obté els voltatges de les cel·les individuals"""
        data = await self.send_command(self.CMD_CELL_VOLTAGES)
        
        if len(data) < 6:
            return []
        
        try:
            # El nombre de cel·les pot variar
            num_cells = (len(data) - 7) // 2  # Assumint 2 bytes per cel·la
            voltages = []
            
            for i in range(num_cells):
                offset = 4 + (i * 2)
                if offset + 1 < len(data):
                    voltage = struct.unpack('>H', data[offset:offset+2])[0] / 1000.0
                    voltages.append(voltage)
            
            return voltages
            
        except Exception as e:
            logger.error(f"Error parseant voltatges de cel·les: {e}")
            return []


async def main():
    """Funció principal"""
    # MAC del teu BMS - CANVIA AQUESTA ADREÇA PER LA DEL TEU BMS
    BMS_MAC = "XX:XX:XX:XX:XX:XX"
    
    bms = XiaoxiangBMS(BMS_MAC)
    
    try:
        # Primer escaneja per veure si el dispositiu està disponible
        print("=== Escanejant dispositius BLE ===")
        devices = await bms.scan_devices()
        
        if BMS_MAC not in devices:
            print(f"⚠️  BMS {BMS_MAC} no trobat. Dispositius disponibles:")
            for mac, name in devices.items():
                print(f"  {mac} - {name}")
            return
        
        print(f"✅ BMS trobat: {devices[BMS_MAC]}")
        
        # Connecta al BMS
        if await bms.connect():
            print("\n=== Llegint informació bàsica ===")
            basic_info = await bms.get_basic_info()
            
            if basic_info:
                print(f"Voltatge total: {basic_info.get('voltage', 'N/A')} V")
                print(f"Corrent: {basic_info.get('current', 'N/A')} A")
                print(f"Capacitat restant: {basic_info.get('remaining_capacity', 'N/A')} Ah")
                print(f"Capacitat nominal: {basic_info.get('nominal_capacity', 'N/A')} Ah")
                print(f"SOC: {basic_info.get('soc_percentage', 'N/A'):.1f}%")
                print(f"Cicles: {basic_info.get('cycles', 'N/A')}")
                print(f"Temperatura 1: {basic_info.get('temperature_1', 'N/A'):.1f}°C")
                print(f"Temperatura 2: {basic_info.get('temperature_2', 'N/A'):.1f}°C")
            else:
                print("❌ No s'han pogut llegir les dades bàsiques")
            
            print("\n=== Llegint voltatges de cel·les ===")
            cell_voltages = await bms.get_cell_voltages()
            
            if cell_voltages:
                for i, voltage in enumerate(cell_voltages, 1):
                    print(f"Cel·la {i}: {voltage:.3f} V")
            else:
                print("❌ No s'han pogut llegir els voltatges de cel·les")
        
        else:
            print("❌ No s'ha pogut connectar al BMS")
    
    except KeyboardInterrupt:
        print("\n⏹️  Interromput per l'usuari")
    
    except Exception as e:
        print(f"❌ Error: {e}")
    
    finally:
        await bms.disconnect()


if __name__ == "__main__":
    asyncio.run(main())