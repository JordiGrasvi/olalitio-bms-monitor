# 📋 Instruccions per pujar a GitHub

## 🚀 Passos per crear el repositori a GitHub:

### 1. Crear repositori a GitHub.com
1. Ves a https://github.com/new
2. **Repository name:** `olalitio-bms-monitor`
3. **Description:** `🔋 Monitor per a sistemes de gestió de bateries Olalitio amb integració MQTT i Home Assistant`
4. **Visibility:** Public (o Private si prefereixes)
5. **NO** marquis "Add a README file" (ja en tenim un)
6. **NO** marquis "Add .gitignore" (ja en tenim un)
7. **NO** marquis "Choose a license" (ja en tenim un)
8. Clica **"Create repository"**

### 2. Connectar el repositori local amb GitHub

Executa aquestes comandes al terminal:

```bash
cd /home/pi/olalitio-bms-monitor-github

# Afegir el remote de GitHub (substitueix JordiGrasvi pel teu username si és diferent)
git remote add origin https://github.com/JordiGrasvi/olalitio-bms-monitor.git

# Pujar el codi a GitHub
git branch -M main
git push -u origin main
```

### 3. Verificar que s'ha pujat correctament

Ves a https://github.com/JordiGrasvi/olalitio-bms-monitor i veuràs:

- ✅ Tots els fitxers del projecte
- ✅ README.md amb la documentació completa
- ✅ Llicència MIT
- ✅ .gitignore configurat
- ✅ Docker files i docker-compose.yml

## 🏷️ Crear un Release (Opcional)

Per crear una versió oficial:

1. Ves al teu repositori a GitHub
2. Clica "Releases" → "Create a new release"
3. **Tag version:** `v1.0.0`
4. **Release title:** `🔋 Olalitio BMS Monitor v1.0.0`
5. **Description:**
```
🎉 Primera versió estable del monitor BMS Olalitio!

✨ **Característiques:**
- Connexió Bluetooth amb BMS Olalitio
- Publicació MQTT amb integració Home Assistant
- Filtratge de temperatures errònies (>149°C)
- Suport Docker amb imatge pre-construïda
- Reconnexió automàtica i logs detallats
- Monitorització de voltatges individuals de cel·les

🐳 **Imatge Docker:** `olalitio/bms-monitor:final-v4`

📦 **Instal·lació ràpida:**
```bash
git clone https://github.com/JordiGrasvi/olalitio-bms-monitor.git
cd olalitio-bms-monitor
cp .env.example .env
# Editar .env amb les teves dades
docker-compose up -d
```
```

6. Clica **"Publish release"**

## 🔗 URLs finals

- **Repositori:** https://github.com/JordiGrasvi/olalitio-bms-monitor
- **Releases:** https://github.com/JordiGrasvi/olalitio-bms-monitor/releases
- **Issues:** https://github.com/JordiGrasvi/olalitio-bms-monitor/issues

---

**🎯 Repositori llest per compartir amb la comunitat!**