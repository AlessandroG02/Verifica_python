#!/bin/bash

# ========================================
# Script di Setup per GNU/Linux
# Sistema di Gestione Eventi per Nave da Crociera
# Autore: Ganzit Alessandro
# ========================================

echo "=========================================="
echo "Setup Sistema Gestione Eventi Nave"
echo "=========================================="
echo ""

# Verifica Python3
echo "[1/6] Verifica Python 3..."
if ! command -v python3 &> /dev/null; then
    echo "ERRORE: Python 3 non trovato. Installare con:"
    echo "  sudo apt install python3 python3-pip python3-venv"
    exit 1
fi
echo "✓ Python 3 trovato: $(python3 --version)"
echo ""

# Verifica MySQL
echo "[2/6] Verifica MySQL Server..."
if ! command -v mysql &> /dev/null; then
    echo "ERRORE: MySQL non trovato. Installare con:"
    echo "  sudo apt install mysql-server"
    exit 1
fi
echo "✓ MySQL trovato"
echo ""

# Creazione ambiente virtuale
echo "[3/6] Creazione ambiente virtuale..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Ambiente virtuale creato"
else
    echo "✓ Ambiente virtuale già esistente"
fi
echo ""

# Attivazione ambiente virtuale
echo "[4/6] Attivazione ambiente virtuale..."
source venv/bin/activate
echo "✓ Ambiente virtuale attivato"
echo ""

# Installazione dipendenze
echo "[5/6] Installazione dipendenze Python..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Dipendenze installate"
echo ""

# Configurazione database
echo "[6/6] Configurazione database..."
echo ""
echo "IMPORTANTE: Configurazione MySQL richiesta"
echo ""
echo "1. Accedi a MySQL come root:"
echo "   sudo mysql -u root -p"
echo ""
echo "2. Esegui i seguenti comandi SQL:"
echo "   CREATE DATABASE eventi_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
echo "   CREATE USER 'eventi_user'@'localhost' IDENTIFIED BY 'eventi_password';"
echo "   GRANT ALL PRIVILEGES ON eventi_db.* TO 'eventi_user'@'localhost';"
echo "   FLUSH PRIVILEGES;"
echo "   EXIT;"
echo ""
echo "3. Popola il database con i dati di esempio:"
echo "   mysql -u eventi_user -p eventi_db < database/eventi_db.sql"
echo ""
echo "4. Configura le credenziali in settings.py oppure usa variabili d'ambiente:"
echo "   export MYSQL_USER='eventi_user'"
echo "   export MYSQL_PASSWORD='eventi_password'"
echo "   export MYSQL_DATABASE='eventi_db'"
echo ""

echo "=========================================="
echo "Setup completato!"
echo "=========================================="
echo ""
echo "Per avviare l'applicazione:"
echo "  1. Attiva l'ambiente virtuale: source venv/bin/activate"
echo "  2. Inizializza le tabelle: python3 models.py"
echo "  3. Avvia il server: python3 app.py"
echo "  4. Apri il browser su: http://localhost:5000"
echo ""
echo "Credenziali di test:"
echo "  Personale -> Email: admin@nave.com | Password: admin123"
echo "  Passeggero -> Email: mario.rossi@email.com | Password: pass123"
echo ""
