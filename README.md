# EK Academy Planer

Eine maßgeschneiderte Web-Anwendung zur Verwaltung von Schulkooperationen, Mitarbeiterplanung und Materialien für die EK Academy.

## 🎯 Überblick

Der EK Academy Planer ist eine vollständige Lösung für die Organisation und Verwaltung von:
- **Schulkooperationen** mit verschiedenen Grundschulen und OGS
- **Mitarbeiterplanung** und Einsatzkoordination
- **Angebotsverwaltung** (Bewegte Pause, Lernband, Schul-AGs)
- **Materialien und Medien** für jeden Einsatz (Videos, Bilder, Dokumente)

## ✨ Hauptfunktionen

### Für Geschäftsführung (Admin)
- **Dashboard** mit Überblick über alle Aktivitäten
- **Schulverwaltung** - Verwaltung aller Kooperationsschulen
- **Mitarbeiterverwaltung** - Benutzerkonten und Qualifikationen
- **Angebotsverwaltung** - Programme und Aktivitäten
- **Einsatzplanung** - Zuordnung von Mitarbeitern zu Schulen und Zeiten
- **Datei-Upload** - Materialien für spezifische Einsätze

### Für Mitarbeiter
- **Persönlicher Kalender** mit eigenen Einsätzen
- **Einsatzdetails** mit allen relevanten Informationen
- **Materialzugriff** - Videos, Bilder und Dokumente pro Einsatz
- **Mobile-optimierte Ansicht** für unterwegs

## 🏫 Vorkonfigurierte Schulen

Das System ist bereits mit folgenden Kooperationsschulen konfiguriert:

**Köln:**
- GGS Am Stadion
- GGS Alzeyer Straße  
- KGS Lustheider Straße

**Rösrath:**
- GGS Hohe Straße
- GGS Forsbach
- GGS Sülztal
- GGS Rösrath
- OGS Hoffnungsthal
- OGS Forsbach
- OGS Sülztal
- OGS Rösrath

## 🎨 Design

Die Anwendung folgt dem professionellen EK Academy Design mit:
- **Orange Akzentfarbe** (#ff6b35) für Buttons und Highlights
- **Sauberes, minimalistisches Layout**
- **Responsive Design** für alle Geräte
- **Intuitive Benutzerführung**

## 🚀 Installation und Start

### Voraussetzungen
- Python 3.11+
- pip (Python Package Manager)

### Lokale Installation

1. **Repository klonen oder herunterladen**
   ```bash
   # Falls über Git verfügbar
   git clone <repository-url>
   cd ek_academy_planer
   ```

2. **Virtuelle Umgebung aktivieren**
   ```bash
   source venv/bin/activate
   ```

3. **Abhängigkeiten installieren**
   ```bash
   pip install -r requirements.txt
   ```

4. **Anwendung starten**
   ```bash
   python src/main.py
   ```

5. **Browser öffnen**
   - Öffnen Sie http://localhost:5000
   - Loggen Sie sich mit den Standard-Zugangsdaten ein

## 🔐 Standard-Zugangsdaten

**Administrator:**
- E-Mail: `admin@ek-academy.de`
- Passwort: `admin123`

> ⚠️ **Wichtig:** Ändern Sie das Standard-Passwort nach dem ersten Login!

## 📊 Datenbank

Das System verwendet SQLite als Datenbank mit folgenden Haupttabellen:
- `staff` - Mitarbeiter und Benutzerkonten
- `school` - Kooperationsschulen
- `offer` - Angebote und Programme
- `assignment` - Einsätze und Zuordnungen

Die Datenbank wird automatisch beim ersten Start initialisiert.

## 📁 Projektstruktur

```
ek_academy_planer/
├── src/
│   ├── models/          # Datenbankmodelle
│   │   ├── user.py
│   │   ├── staff.py
│   │   ├── school.py
│   │   ├── offer.py
│   │   └── assignment.py
│   ├── routes/          # API-Endpunkte
│   │   ├── auth.py      # Authentifizierung
│   │   ├── staff.py     # Mitarbeiterverwaltung
│   │   ├── school.py    # Schulverwaltung
│   │   ├── offer.py     # Angebotsverwaltung
│   │   └── assignment.py # Einsatzplanung
│   ├── static/          # Frontend-Dateien
│   │   └── index.html   # Hauptanwendung
│   ├── database/        # SQLite-Datenbank
│   ├── main.py          # Hauptanwendung
│   └── init_data.py     # Dateninitialisierung
├── uploads/             # Hochgeladene Dateien
├── requirements.txt     # Python-Abhängigkeiten
└── README.md           # Diese Datei
```

## 🔧 API-Endpunkte

### Authentifizierung
- `POST /api/auth/login` - Anmeldung
- `POST /api/auth/logout` - Abmeldung
- `POST /api/auth/register` - Registrierung
- `GET /api/auth/check-auth` - Authentifizierung prüfen

### Stammdaten
- `GET/POST /api/schools` - Schulen verwalten
- `GET/POST /api/staff` - Mitarbeiter verwalten
- `GET/POST /api/offers` - Angebote verwalten

### Einsätze
- `GET/POST /api/assignments` - Einsätze verwalten
- `GET /api/my-assignments` - Persönliche Einsätze
- `POST /api/assignments/<id>/upload` - Dateien hochladen
- `GET /api/dashboard` - Dashboard-Daten

## 📱 Unterstützte Dateiformate

Das System unterstützt folgende Dateiformate für Materialien:
- **Bilder:** PNG, JPG, JPEG, GIF
- **Videos:** MP4, AVI, MOV
- **Audio:** MP3, WAV
- **Dokumente:** PDF, DOC, DOCX, TXT

## 🔒 Sicherheit

- **Passwort-Hashing** mit Werkzeug
- **Session-Management** mit Flask-Login
- **Rollenbasierte Zugriffskontrolle** (Admin/Mitarbeiter)
- **Sichere Datei-Uploads** mit Validierung

## 🚀 Deployment

Die Anwendung kann einfach auf verschiedenen Plattformen deployed werden:

### Lokaler Server
```bash
python src/main.py
```

### Cloud-Deployment
Die Anwendung ist bereit für Deployment auf:
- Heroku
- Railway
- DigitalOcean App Platform
- AWS Elastic Beanstalk

## 🛠️ Entwicklung

### Neue Funktionen hinzufügen

1. **Datenmodell erweitern** in `src/models/`
2. **API-Routen hinzufügen** in `src/routes/`
3. **Frontend aktualisieren** in `src/static/index.html`

### Datenbank zurücksetzen
```bash
rm src/database/app.db
python src/main.py  # Erstellt neue Datenbank
```

## 📞 Support

Bei Fragen oder Problemen:
1. Überprüfen Sie die Konsolen-Logs
2. Stellen Sie sicher, dass alle Abhängigkeiten installiert sind
3. Prüfen Sie die Netzwerkverbindung

## 🎯 Nächste Schritte

Nach der Installation können Sie:
1. **Mitarbeiter hinzufügen** über die Admin-Oberfläche
2. **Erste Einsätze planen** und Materialien hochladen
3. **Das System an Ihre Bedürfnisse anpassen**

---

**EK Academy Planer** - Entwicklung, die bleibt. Sport. Soziales.
