# Werkstatt Ticketsystem

## Architekturentscheidung

Fuer die MVP-Loesung habe ich einen bewusst robusten und lokal gut betreibbaren Stack gewaehlt:

- **Frontend:** React + TypeScript + Vite, ausgeliefert als statische Anwendung in einem eigenen Nginx-Container
- **Backend/API:** FastAPI + SQLAlchemy + Alembic + JWT
- **Datenbank:** PostgreSQL 16
- **Orchestrierung:** Docker Compose

**Begruendung:**

- FastAPI liefert schnell eine klare, typisierte API mit guter Testbarkeit.
- SQLAlchemy + Alembic sind stabil, PostgreSQL-tauglich und fuer Erweiterungen geeignet.
- React + TypeScript bieten eine gut wartbare Frontend-Basis.
- Nginx im Frontend-Container uebernimmt zugleich die Auslieferung der UI und das Proxying auf `/api`.
- Durch die Trennung in mehrere Container bleibt das System lokal und spaeter auch serverseitig sauber deploybar.

## Projektstruktur

```text
.
|-- .env.example
|-- docker-compose.yml
|-- docker-compose.server.yml
|-- README.md
|-- deploy/
|   `-- nginx/
|       `-- reverse-proxy-http.conf
|-- backend
|   |-- Dockerfile
|   |-- entrypoint.sh
|   |-- requirements.txt
|   |-- alembic.ini
|   |-- alembic/
|   |-- app/
|   |   |-- api/
|   |   |-- core/
|   |   |-- db/
|   |   |-- models/
|   |   |-- schemas/
|   |   |-- services/
|   |   |-- main.py
|   |   `-- seed.py
|   `-- tests/
`-- frontend
    |-- Dockerfile
    |-- nginx.conf
    |-- package.json
    |-- index.html
    `-- src/
        |-- api/
        |-- components/
        |-- context/
        |-- hooks/
        |-- pages/
        |-- types/
        |-- App.tsx
        |-- main.tsx
        `-- styles.css
```

## Funktionen

- Rollenbasierte Sicht und Autorisierung fuer:
  - Meister
  - Werkstattleiter
  - Mitarbeitende
  - Bereichsleiter
- Ticket-Erstellung, Bearbeitung, Priorisierung, Zuweisung und Statuswechsel
- Kommentarverlauf und Rueckfragen im Ticket
- Zeiterfassung pro Ticket
- Ticket-Historie fuer Status- und Fachaenderungen
- Reporting fuer offene/erledigte Tickets, Bearbeitungszeiten und Auslastung
- Docker-Setup mit PostgreSQL, Backend und Frontend
- Nginx-basierte Server-Variante fuer HTTP im lokalen Netz
- Alembic-Migrationen und Seed-Daten
- Automatisierte Backend-Tests

## Statuslogik

Definierte Statuswerte:

- `neu`
- `in_klaerung`
- `zugewiesen`
- `in_bearbeitung`
- `erledigt`

Sinnvolle Uebergaenge:

- `neu -> in_klaerung`
- `neu -> zugewiesen`
- `in_klaerung -> zugewiesen`
- `in_klaerung -> erledigt`
- `zugewiesen -> in_bearbeitung`
- `zugewiesen -> in_klaerung`
- `zugewiesen -> erledigt`
- `in_bearbeitung -> in_klaerung`
- `in_bearbeitung -> erledigt`

Zusaetzliche Rollenregeln:

- Werkstattleiter darf alle fachlich erlaubten Uebergaenge in seinem Bereich ausfuehren.
- Bereichsleiter darf sichtbare offene Tickets nur nach `in_klaerung` setzen.
- Mitarbeitende duerfen nur eigene zugewiesene Tickets von `zugewiesen` nach `in_bearbeitung` oder `erledigt` sowie von `in_bearbeitung` nach `erledigt` setzen.
- Meister darf kommentieren, aber keine Priorisierung oder Zuweisung vornehmen.

## Startanleitung

1. `.env` anlegen:

```bash
cp .env.example .env
```

Falls `cp` lokal nicht verfuegbar ist, `.env.example` einfach als `.env` kopieren.

2. Container bauen und starten:

```bash
docker compose up --build
```

3. Anwendung im Browser oeffnen:

- Frontend: `http://localhost:3000`
- Backend/OpenAPI: `http://localhost:8000/docs`

## Lokales Hosting auf einem Server im LAN

Dieser Abschnitt ist fuer den Fall gedacht, dass das System testweise auf einem eigenen Server oder Mini-PC im lokalen Netz laufen soll und Mitarbeitende es ueber einen DNS-Namen im internen Netz aufrufen.

### Zielbild

- Der Server hat eine feste lokale IP, zum Beispiel `192.168.1.50`
- Das Ticketsystem laeuft in Docker-Containern auf diesem Server
- Ein separater `nginx`-Container ist der einzige nach aussen sichtbare Einstiegspunkt
- Mitarbeitende rufen die Anwendung im Browser ueber einen internen DNS-Namen auf, zum Beispiel:
  - `http://tickets.firma.local`
  - `http://tickets.intern`

### Architektur fuer den Serverbetrieb

- `reverse-proxy`: Nginx auf Port `80`
- `frontend`: React-Build als statische Anwendung
- `backend`: FastAPI
- `db`: PostgreSQL

Nur `reverse-proxy` ist vom Netz aus erreichbar. `frontend`, `backend` und `db` bleiben im internen Docker-Netz.

### Verwendete Dateien

- Lokales PC-Compose: [docker-compose.yml](/d:/BrunnenMeisterSystem/docker-compose.yml)
- Server-Compose fuer LAN-Betrieb: [docker-compose.server.yml](/d:/BrunnenMeisterSystem/docker-compose.server.yml)
- Nginx-Server-Proxy: [deploy/nginx/reverse-proxy-http.conf](/d:/BrunnenMeisterSystem/deploy/nginx/reverse-proxy-http.conf)

### Vorbereitung des Servers

Empfohlenes Betriebssystem:

- Ubuntu Server 24.04 LTS
- oder Debian 12

Der Server sollte:

- eine feste lokale IP haben
- im LAN erreichbar sein
- Docker und Docker Compose installiert haben
- genug Speicher fuer PostgreSQL und Docker-Images haben

### Beispiel: feste IP

Beispielwerte:

- Server-IP: `192.168.1.50`
- DNS-Name: `tickets.firma.local`

### DNS im lokalen Netz

Im internen DNS einen A-Record anlegen:

```text
tickets.firma.local -> 192.168.1.50
```

Das kann je nach Umgebung erfolgen ueber:

- Windows DNS Server
- Router / Firewall / UTM mit DNS-Funktion
- Pi-hole oder anderen internen DNS

Wichtig:

- Der DNS-Name muss intern auf die LAN-IP des Servers zeigen
- Mitarbeitende muessen denselben DNS-Server benutzen

### Projekt auf den Server kopieren

Zum Beispiel:

```bash
scp -r BrunnenMeisterSystem user@192.168.1.50:/opt/
```

Oder per Git-Clone direkt auf dem Server:

```bash
cd /opt
git clone <dein-repo-url> BrunnenMeisterSystem
cd BrunnenMeisterSystem
```

### Umgebungsdatei vorbereiten

1. `.env.example` nach `.env` kopieren
2. Werte fuer den Server pruefen
3. Vor allem `SECRET_KEY` fuer den echten Testbetrieb aendern

Beispiel:

```bash
cp .env.example .env
```

Wichtige Werte:

- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `SECRET_KEY`
- `SERVER_HTTP_PORT`

Fuer Standard-HTTP im LAN kann `SERVER_HTTP_PORT=80` bleiben.

### Serverbetrieb starten

Auf dem Server im Projektordner:

```bash
docker compose -f docker-compose.server.yml up -d --build
```

Das bewirkt:

- `db`, `backend` und `frontend` werden intern gestartet
- `reverse-proxy` wird ebenfalls gestartet
- nur `nginx` wird auf dem Server nach aussen freigegeben

### Anwendung testen

Direkt auf dem Server:

```bash
docker compose -f docker-compose.server.yml ps
```

Von einem anderen PC im selben Netz:

```text
http://tickets.firma.local
```

Falls DNS noch nicht eingerichtet ist, zuerst testweise:

```text
http://192.168.1.50
```

### Firewall

Auf dem Server muss eingehend mindestens Port `80` erlaubt sein.

Beispiel mit `ufw`:

```bash
sudo ufw allow 80/tcp
sudo ufw enable
sudo ufw status
```

Port `5432` fuer PostgreSQL sollte **nicht** von aussen freigegeben werden.

### Logs und Fehleranalyse

Alle Container:

```bash
docker compose -f docker-compose.server.yml logs -f
```

Nur Nginx:

```bash
docker compose -f docker-compose.server.yml logs -f reverse-proxy
```

Nur Backend:

```bash
docker compose -f docker-compose.server.yml logs -f backend
```

### Neustart und Updates

Nach Code-Aenderungen:

```bash
docker compose -f docker-compose.server.yml up -d --build
```

Container stoppen:

```bash
docker compose -f docker-compose.server.yml down
```

### Datenhaltung

Die PostgreSQL-Daten liegen im Docker-Volume:

```text
postgres_data
```

Das Volume bleibt beim normalen `down` erhalten.

### Praktische Empfehlung fuer den Testbetrieb

- Starte zuerst ueber `http://IP-Adresse`
- Danach internen DNS-Eintrag setzen
- Dann ueber `http://tickets.firma.local` testen
- Erst wenn alles stabil laeuft, spaeter auf HTTPS erweitern

## Seed-Benutzer

Passwort fuer alle Seed-Benutzer:

```text
Werkstatt123!
```

Schlosserei:

- `meister_schloss`
- `leiter_schloss`
- `mitarbeiter_schloss`
- `bereich_schloss`

Elektrowerkstatt:

- `meister_elektro`
- `leiter_elektro`
- `mitarbeiter_elektro`
- `bereich_elektro`

## Wichtige API-Endpunkte

- `POST /api/auth/login`
- `GET /api/auth/me`
- `GET /api/users`
- `GET /api/tickets`
- `POST /api/tickets`
- `GET /api/tickets/{ticket_id}`
- `PATCH /api/tickets/{ticket_id}`
- `PATCH /api/tickets/{ticket_id}/priority`
- `PATCH /api/tickets/{ticket_id}/assign`
- `PATCH /api/tickets/{ticket_id}/status`
- `POST /api/tickets/{ticket_id}/comments`
- `POST /api/tickets/{ticket_id}/worklogs`
- `GET /api/reports/summary`

## Tests

Die Backend-Tests decken ab:

- Login/Auth
- Rollenrechte
- Ticket-Erstellung
- Zuweisung
- Statuswechsel
- Kommentare
- Zeiterfassung
- Sichtbarkeitsregeln
- einfacher Workflow bis zum Abschluss

Geplanter Befehl innerhalb des Backend-Containers oder lokal mit installierten Abhaengigkeiten:

```bash
pytest
```

## Annahmen

- Benutzer gehoeren genau einer Abteilung an.
- Tickets duerfen von Meistern nur im eigenen Bereich angelegt werden.
- Zuweisungen erfolgen nur an aktive Mitarbeitende des gleichen Bereichs.
- Bereichsleiter hat bewusst keine operative Zuweisungsfunktion.
- Die Notification-Architektur ist ueber Domain-Event-Hooks vorbereitet, aber noch nicht an E-Mail, Push oder Messaging-Systeme angebunden.
- Benutzerverwaltung ist in diesem MVP ueber Seed-Daten geloest; ein separates Admin-UI ist als naechster Schritt sinnvoll.

## Relevante Dateien

- Backend-Einstieg: [backend/app/main.py](/d:/BrunnenMeisterSystem/backend/app/main.py)
- Ticket-API: [backend/app/api/routes/tickets.py](/d:/BrunnenMeisterSystem/backend/app/api/routes/tickets.py)
- Datenmodell: [backend/app/models](/d:/BrunnenMeisterSystem/backend/app/models)
- Migration: [backend/alembic/versions/0001_initial_schema.py](/d:/BrunnenMeisterSystem/backend/alembic/versions/0001_initial_schema.py)
- Seed-Daten: [backend/app/seed.py](/d:/BrunnenMeisterSystem/backend/app/seed.py)
- Frontend-Routing: [frontend/src/App.tsx](/d:/BrunnenMeisterSystem/frontend/src/App.tsx)
- Ticket-Detailseite: [frontend/src/pages/TicketDetailPage.tsx](/d:/BrunnenMeisterSystem/frontend/src/pages/TicketDetailPage.tsx)
- Compose-Setup: [docker-compose.yml](/d:/BrunnenMeisterSystem/docker-compose.yml)
