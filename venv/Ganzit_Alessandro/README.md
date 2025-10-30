# Sistema di Gestione Eventi per Nave da Crociera

**Autore:** Ganzit Alessandro
**Data:** 07/10/2024
**Sistema Operativo:** GNU/Linux (testato su Ubuntu 20.04+)

## Descrizione

Applicazione web Flask per la gestione di eventi e prenotazioni a bordo di una nave da crociera.

## Requisiti di Sistema

- **Sistema Operativo:** GNU/Linux (Ubuntu, Debian, Fedora, ecc.)
- **Python:** 3.11 o superiore
- **MySQL Server:** 8.0 o superiore
- **Browser:** Firefox, Chrome, Edge (versioni recenti)

## Installazione GNU/Linux

### Metodo 1: Setup Automatico (Consigliato)

```bash
# 1. Rendi eseguibile lo script di setup
chmod +x setup.sh

# 2. Esegui lo script
./setup.sh

# 3. Segui le istruzioni per configurare MySQL
```

### Metodo 2: Setup Manuale

#### 1. Installare Dipendenze Sistema

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv mysql-server
```

**Fedora/RHEL:**
```bash
sudo dnf install python3 python3-pip mysql-server
```

#### 2. Configurare MySQL

```bash
# Avviare MySQL
sudo systemctl start mysql
sudo systemctl enable mysql

# Accedere a MySQL
sudo mysql -u root -p
```

```sql
-- Creare database e utente
CREATE DATABASE eventi_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'eventi_user'@'localhost' IDENTIFIED BY 'eventi_password';
GRANT ALL PRIVILEGES ON eventi_db.* TO 'eventi_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

#### 3. Configurare Applicazione

```bash
# Creare ambiente virtuale
python3 -m venv venv

# Attivare ambiente virtuale
source venv/bin/activate

# Installare dipendenze Python
pip install --upgrade pip
pip install -r requirements.txt
```

#### 4. Configurare Credenziali Database

**Opzione A - Variabili d'ambiente (consigliato):**
```bash
export MYSQL_USER='eventi_user'
export MYSQL_PASSWORD='eventi_password'
export MYSQL_DATABASE='eventi_db'
```

**Opzione B - Modificare settings.py:**
```python
MYSQL_USER = 'eventi_user'
MYSQL_PASSWORD = 'eventi_password'
MYSQL_DATABASE = 'eventi_db'
```

#### 5. Inizializzare Database

```bash
# Creare le tabelle
python3 models.py

# Popolare con dati di esempio
mysql -u eventi_user -p eventi_db < init_database.sql
```

#### 6. Avviare Applicazione

```bash
# Assicurarsi che l'ambiente virtuale sia attivo
source venv/bin/activate

# Avviare il server Flask
python3 app.py
```

Aprire il browser su: **http://localhost:5000**

## Avvio Rapido (dopo installazione)

```bash
# 1. Attivare ambiente virtuale
source venv/bin/activate

# 2. Avviare applicazione
python3 app.py
```

## Credenziali di Test

**Personale:**
- Email: `admin@nave.com`
- Password: `admin123`

**Passeggero:**
- Email: `mario.rossi@email.com`
- Password: `pass123`

## Documentazione

Consultare il file **DOCUMENTAZIONE_TECNICA.pdf** per:
- Architettura completa del sistema
- Descrizione database e modelli
- Algoritmi implementati
- Guida utente dettagliata
- API REST endpoints

## Struttura Progetto

```
Ganzit_Alessandro/
├── app.py                  # Applicazione Flask principale
├── models.py               # Modelli database (ORM)
├── settings.py             # Configurazione database
├── requirements.txt        # Dipendenze Python
├── templates/              # Template HTML
├── static/                 # Risorse statiche
├── DOCUMENTAZIONE_TECNICA.pdf
└── README.md
```

## Tecnologie Utilizzate

- **Backend:** Flask, SQLAlchemy, PyMySQL
- **Database:** MySQL
- **Frontend:** HTML5, CSS3, Bootstrap 5, JavaScript


