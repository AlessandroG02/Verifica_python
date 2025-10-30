'''
    Autore: Ganzit Alessandro
    Data: 07/10/2024
    Titolo: Verifica finale Python - Sistema gestione eventi nave da crociera

    Descrizione applicazione:
    Questa web application gestisce il sistema di prenotazione eventi per una nave da crociera.
    Permette ai passeggeri di visualizzare e prenotare eventi, mentre il personale di bordo
    può gestire locali, eventi e utenti attraverso una dashboard amministrativa.
'''

# ========================================
# SEZIONE IMPORT MODULI
# ========================================
# Flask: framework web per creare l'applicazione
from flask import Flask, render_template, jsonify, request, redirect, url_for, flash, session
# Models: importo i modelli del database (tabelle) e la configurazione DB
from models import db, init_db, Evento, Replica, Utente, Prenotazione, Locale
# Settings: importo le credenziali del database MySQL dal file di configurazione
from settings import MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE
# Funtools: per creare decoratori personalizzati
from functools import wraps
# SQLAlchemy: funzioni per query avanzate (conteggi, filtri OR)
from sqlalchemy import func, or_
# PyMySQL: driver per connessione a MySQL
import pymysql

# ========================================
# CONFIGURAZIONE DATABASE
# ========================================
# Installo PyMySQL come driver MySQLdb per SQLAlchemy
pymysql.install_as_MySQLdb()

# ========================================
# INIZIALIZZAZIONE APPLICAZIONE FLASK
# ========================================
# Creo l'istanza dell'applicazione Flask
app = Flask(__name__)

# Configurazione connessione database MySQL
# Formato: mysql://username:password@host:porta/nome_database
app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}'

# Disabilito il tracking delle modifiche per migliorare le performance
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Chiave segreta per gestire le sessioni utente in modo sicuro
app.config['SECRET_KEY'] = 'mysecretkey'

# Inizializzo il database con l'app Flask (crea le tabelle se non esistono)
init_db(app)

# ========================================
# DECORATORI PER CONTROLLO ACCESSO
# ========================================
# I decoratori sono funzioni che "avvolgono" altre funzioni per aggiungere funzionalità.
# In questo caso li uso per proteggere le pagine e verificare chi può accedervi.

def login_required(f):
    '''
    Funzione: login_required
    Decoratore per verificare che l'utente sia autenticato

    Cosa fa: Controlla se l'utente ha effettuato il login prima di accedere a una pagina.
             Se non è loggato, lo reindirizza alla pagina di login.

    Parametri formali:
        function f -> funzione da decorare (la pagina da proteggere)

    Valore di ritorno:
        function -> funzione decorata con controllo autenticazione

    Esempio d'uso:
        @login_required
        def pagina_privata():
            return "Contenuto visibile solo dopo login"
    '''
    @wraps(f)  # Preserva il nome e la documentazione della funzione originale
    def decorated_function(*args, **kwargs):
        # Controllo se 'user_id' è presente nella sessione (significa che l'utente è loggato)
        if 'user_id' not in session:
            # Se non è loggato, mostro un messaggio e reindirizzo al login
            flash('Per favore, effettua il login per accedere a questa pagina.', 'warning')
            return redirect(url_for('login', next=request.url))
        # Se è loggato, eseguo la funzione originale
        return f(*args, **kwargs)
    return decorated_function

def personale_required(f):
    '''
    Funzione: personale_required
    Decoratore per verificare che l'utente sia del personale di bordo

    Cosa fa: Controlla che l'utente sia loggato E che sia un membro del personale.
             Solo il personale può accedere alla dashboard amministrativa.

    Parametri formali:
        function f -> funzione da decorare (pagina riservata al personale)

    Valore di ritorno:
        function -> funzione decorata con controllo ruolo personale

    Esempio d'uso:
        @personale_required
        def dashboard():
            return "Pagina admin visibile solo al personale"
    '''
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Prima verifico se l'utente è loggato
        if 'user_id' not in session:
            return redirect(url_for('login'))

        # Recupero i dati dell'utente dal database usando l'ID salvato nella sessione
        user = Utente.query.get(session['user_id'])

        # Controllo se l'utente esiste e se ha il ruolo 'personale'
        if not user or not user.is_personale():
            flash('Accesso negato. Area riservata al personale.', 'danger')
            return redirect(url_for('index'))

        # Se tutti i controlli passano, eseguo la funzione
        return f(*args, **kwargs)
    return decorated_function

# ========================================
# FUNZIONI DI UTILITÀ
# ========================================
# Queste funzioni vengono riutilizzate in più parti del codice per evitare duplicazioni

def calcola_posti_disponibili(replica_id: int, posti_totali: int) -> int:
    '''
    Funzione: calcola_posti_disponibili
    Calcola quanti posti sono ancora disponibili per una replica di un evento

    Cosa fa: Sottrae i posti già prenotati (con stato 'confermata') dal totale
             dei posti del locale. Questo mi serve per sapere se posso ancora
             accettare prenotazioni.

    Parametri formali:
        int replica_id -> ID della replica da verificare
        int posti_totali -> numero totale di posti del locale dove si tiene l'evento

    Valore di ritorno:
        int -> numero di posti ancora disponibili

    Esempio: Se il locale ha 100 posti e ci sono 30 prenotazioni confermate,
             restituisce 70 posti disponibili
    '''
    # Query al database: sommo tutte le quantità delle prenotazioni confermate per questa replica
    posti_prenotati = db.session.query(func.sum(Prenotazione.quantita)).filter_by(
        replica_id=replica_id, stato='confermata'
    ).scalar() or 0  # Se non ci sono prenotazioni, scalar() restituisce None, quindi uso 0

    # Calcolo i posti disponibili sottraendo i prenotati dal totale
    return posti_totali - posti_prenotati

def get_replica_data(replica, posti_totali: int) -> dict:
    '''
    Funzione: get_replica_data
    Costruisce un dizionario con tutte le informazioni di una replica

    Cosa fa: Trasforma un oggetto Replica in un dizionario contenente le info
             principali, incluso il numero di posti disponibili. Questo formato
             è più facile da usare nei template HTML e nelle API JSON.

    Parametri formali:
        Replica replica -> oggetto replica preso dal database
        int posti_totali -> numero totale di posti del locale

    Valore di ritorno:
        dict -> dizionario con chiavi: id, data_ora, annullato, posti_disponibili

    Esempio output:
        {
            'id': 5,
            'data_ora': '2024-10-15 20:00:00',
            'annullato': False,
            'posti_disponibili': 70
        }
    '''
    return {
        'id': replica.id,
        'data_ora': replica.data_ora,
        'annullato': replica.annullato,
        'posti_disponibili': calcola_posti_disponibili(replica.id, posti_totali)
    }

# ========================================
# PROGRAMMA PRINCIPALE - ROUTES WEB
# ========================================
'''
    Sistema di gestione eventi per nave da crociera con:
    - Autenticazione utenti (passeggeri e personale)
    - Gestione prenotazioni eventi per passeggeri
    - Dashboard amministrativa per personale di bordo
    - Gestione locali e utenti

    Le routes sono gli "endpoint" dell'applicazione, cioè gli URL che l'utente
    può visitare. Ogni route è associata a una funzione che gestisce la richiesta.
'''

# ========================================
# ROUTES PUBBLICHE
# ========================================
# Queste pagine sono accessibili a tutti, senza bisogno di login

@app.route('/')
def index():
    '''
    Route: / (homepage)
    Pagina principale dove vengono mostrati tutti gli eventi disponibili

    Cosa fa: Visualizza la lista di tutti gli eventi della nave con le rispettive
             repliche (orari) e posti disponibili. È la prima pagina che vedono
             i passeggeri quando aprono l'app.

    Valore di ritorno:
        template -> pagina HTML index.html con lista eventi
    '''
    # 1. RECUPERO DATI: Prendo tutti gli eventi dal database
    eventi = Evento.query.all()

    # 2. ELABORAZIONE: Trasformo gli eventi in un formato facile da usare nel template HTML
    eventi_data = []
    for evento in eventi:
        # Per ogni replica dell'evento, calcolo i posti disponibili
        repliche_data = [get_replica_data(replica, evento.rel_locale.posti) for replica in evento.rel_repliche]

        # Creo un dizionario con tutte le info dell'evento
        eventi_data.append({
            'id': evento.id,
            'nome_evento': evento.nome_evento,
            'locale': evento.rel_locale.nome_locale,  # rel_locale è la relazione con la tabella Locale
            'repliche': repliche_data,
            'img': evento.img
        })

    # 3. OUTPUT: Passo i dati al template HTML che li visualizzerà
    return render_template('index.html', eventi=eventi_data)

# ========================================
# ROUTES AUTENTICAZIONE
# ========================================
# Queste routes gestiscono login e logout degli utenti

@app.route('/login', methods=['GET', 'POST'])
def login():
    '''
    Route: /login
    Gestisce il processo di autenticazione degli utenti

    Cosa fa:
        - GET: mostra il form di login
        - POST: riceve email e password, verifica le credenziali e fa il login

    Metodi HTTP:
        GET -> mostra la pagina di login
        POST -> elabora i dati del form (email e password)

    Valore di ritorno:
        template/redirect -> form login oppure redirect alla dashboard/home
    '''
    # Se l'utente invia il form (metodo POST)
    if request.method == 'POST':
        # 1. INPUT: Prendo email e password dal form
        email = request.form.get('email')
        password = request.form.get('password')

        # 2. ELABORAZIONE: Cerco nel database un utente con quella email che sia attivo
        user = Utente.query.filter_by(email=email, attivo=True).first()

        # 3. VERIFICA CREDENZIALI: Controllo se l'utente esiste e la password è corretta
        if user and user.password == password:
            # LOGIN RIUSCITO: Salvo le informazioni dell'utente nella sessione
            # La sessione è un "contenitore" che mantiene i dati durante la navigazione
            session['user_id'] = user.id
            session['user_name'] = f"{user.nome} {user.cognome}"
            session['user_role'] = user.ruolo
            flash(f'Benvenuto, {session["user_name"]}!', 'success')

            # 4. OUTPUT: Reindirizzo l'utente in base al suo ruolo
            if user.is_personale():
                # Se è personale, va alla dashboard amministrativa
                return redirect(url_for('dashboard_personale'))
            else:
                # Se è un passeggero, va alla homepage
                return redirect(url_for('index'))
        else:
            # LOGIN FALLITO: Mostro un messaggio di errore
            flash('Login fallito. Controlla email e password.', 'danger')

    # Se è GET (prima visita alla pagina), mostro il form di login
    return render_template('login.html')

@app.route('/logout')
@login_required  # Solo utenti loggati possono fare logout
def logout():
    '''
    Route: /logout
    Effettua il logout dell'utente

    Cosa fa: Cancella tutti i dati della sessione (user_id, user_name, user_role)
             in modo che l'utente non sia più autenticato.

    Valore di ritorno:
        redirect -> reindirizza alla homepage
    '''
    # Cancello tutti i dati della sessione (logout)
    session.clear()
    flash('Logout effettuato con successo.', 'success')

    # Reindirizzo alla homepage
    return redirect(url_for('index'))

# ========================================
# ROUTES E API PER PASSEGGERI
# ========================================
# Queste routes permettono ai passeggeri di gestire le loro prenotazioni

@app.route('/api/repliche/<int:evento_id>')
def get_repliche(evento_id):
    '''
    API: /api/repliche/<evento_id>
    Restituisce in formato JSON tutte le repliche di un evento

    Cosa fa: Quando un passeggero vuole prenotare un evento, questa API fornisce
             tutte le date/orari disponibili con i posti liberi per ogni replica.

    Parametri:
        evento_id -> ID dell'evento di cui voglio vedere le repliche

    Valore di ritorno:
        JSON con nome evento, locale, luogo e lista repliche con posti disponibili
    '''
    # Cerco l'evento nel database, se non esiste restituisco errore 404
    evento = Evento.query.get_or_404(evento_id)

    # Preparo la lista delle repliche con i posti disponibili
    repliche = []
    for replica in evento.rel_repliche:
        replica_data = get_replica_data(replica, evento.rel_locale.posti)
        # Formatto la data in modo leggibile: 15-10-2024 20:00
        replica_data['data_ora'] = replica.data_ora.strftime('%d-%m-%Y %H:%M')
        repliche.append(replica_data)

    # Restituisco i dati in formato JSON (usato dal JavaScript nel frontend)
    return jsonify({
        'nome_evento': evento.nome_evento,
        'locale': evento.rel_locale.nome_locale,
        'luogo': evento.rel_locale.luogo,
        'repliche': repliche
    })

@app.route('/repliche/<int:evento_id>')
@login_required  # Serve il login per prenotare
def repliche(evento_id):
    '''
    Route: /repliche/<evento_id>
    Pagina dove il passeggero può vedere le repliche di un evento e prenotare

    Cosa fa: Mostra la pagina HTML con il modulo di prenotazione per un evento specifico.
             Solo i passeggeri possono accedere (il personale non può prenotare).

    Parametri:
        evento_id -> ID dell'evento da visualizzare

    Valore di ritorno:
        template -> pagina HTML repliche.html con form prenotazione
    '''
    # Controllo che l'utente sia un passeggero (non personale)
    user = Utente.query.get(session['user_id'])
    if not user.is_passeggero():
        flash('Accesso negato. Funzione riservata ai passeggeri.', 'danger')
        return redirect(url_for('index'))

    # Mostro la pagina delle repliche, passando l'ID dell'evento
    return render_template('repliche.html', evento_id=evento_id)

@app.route('/api/prenotazioni', methods=['GET', 'POST'])
@login_required  # Richiede login
def api_prenotazioni():
    '''
    API: /api/prenotazioni
    API completa per gestire le prenotazioni dei passeggeri (CRUD completo)

    Cosa fa: Questa è l'API principale per le prenotazioni. Gestisce:
             - GET: visualizzare tutte le prenotazioni dell'utente
             - POST con action='create': creare una nuova prenotazione
             - POST con action='update': modificare una prenotazione esistente
             - POST con action='delete': cancellare una prenotazione

    Metodi HTTP:
        GET -> restituisce tutte le prenotazioni dell'utente loggato
        POST -> crea/modifica/cancella prenotazioni (in base al campo 'action')

    Valore di ritorno:
        JSON con dati prenotazioni o messaggio di successo/errore
    '''
    # CONTROLLO SICUREZZA: Verifico che l'utente sia un passeggero
    user = Utente.query.get(session['user_id'])
    if not user.is_passeggero():
        return jsonify({'error': 'Accesso negato'}), 403

    # ===== METODO GET: VISUALIZZA PRENOTAZIONI =====
    if request.method == 'GET':
        '''
        GET: Restituisce tutte le prenotazioni dell'utente loggato
        '''
        # Cerco tutte le prenotazioni dell'utente nel database
        prenotazioni = Prenotazione.query.filter_by(utente_id=session['user_id']).all()

        # Trasformo gli oggetti Prenotazione in dizionari per inviarli come JSON
        prenotazioni_data = []
        for p in prenotazioni:
            prenotazioni_data.append({
                'id': p.id,
                'evento': p.rel_replica.rel_evento.nome_evento,  # Nome dell'evento prenotato
                'locale': p.rel_replica.rel_evento.rel_locale.nome_locale,  # Dove si tiene
                'data_ora': p.rel_replica.data_ora.strftime('%d-%m-%Y %H:%M'),  # Data formattata
                'quantita': p.quantita,  # Numero di posti prenotati
                'stato': p.stato,  # confermata/annullata
                'annullato': p.rel_replica.annullato,  # Se la replica è stata cancellata
                'replica_id': p.replica_id
            })
        return jsonify(prenotazioni_data)

    # ===== METODO POST: CREA/MODIFICA/CANCELLA PRENOTAZIONI =====
    elif request.method == 'POST':
        # Ricevo i dati in formato JSON dal frontend
        data = request.json
        action = data.get('action')  # 'create', 'update' o 'delete'

        # ----- AZIONE: CREATE (Crea nuova prenotazione) -----
        if action == 'create':
            '''
            CREATE: Crea una nuova prenotazione per un evento
            Dati richiesti: replica_id, quantita (opzionale, default=1)
            '''
            replica_id = data.get('replica_id')  # ID della replica dell'evento
            quantita = data.get('quantita', 1)   # Numero di posti (default 1)

            # VALIDAZIONE 1: Controllo che la quantità sia un numero positivo
            if not isinstance(quantita, int) or quantita < 1:
                return jsonify({'error': 'Quantità non valida'}), 400

            # VALIDAZIONE 2: Controllo che l'utente non abbia già prenotato questa replica
            existing = Prenotazione.query.filter_by(
                utente_id=session['user_id'],
                replica_id=replica_id,
                stato='confermata'
            ).first()
            if existing:
                return jsonify({'error': 'Hai già una prenotazione per questa replica.'}), 400

            # VALIDAZIONE 3: Controllo che la replica non sia stata annullata
            replica = Replica.query.get_or_404(replica_id)
            if replica.annullato:
                return jsonify({'error': 'Questa replica è stata annullata.'}), 400

            # VALIDAZIONE 4: Controllo che ci siano abbastanza posti disponibili
            posti_disponibili = calcola_posti_disponibili(replica_id, replica.rel_evento.rel_locale.posti)
            if quantita > posti_disponibili:
                return jsonify({'error': f'Solo {posti_disponibili} posti disponibili'}), 400

            # Se tutte le validazioni passano, creo la prenotazione
            try:
                prenotazione = Prenotazione(
                    utente_id=session['user_id'],
                    replica_id=replica_id,
                    quantita=quantita,
                    stato='confermata'
                )
                db.session.add(prenotazione)  # Aggiungo al database
                db.session.commit()            # Salvo le modifiche
                return jsonify({'message': 'Prenotazione effettuata con successo!'}), 201
            except Exception:
                db.session.rollback()  # In caso di errore, annullo le modifiche
                return jsonify({'error': 'Errore durante la prenotazione'}), 500

        # ----- AZIONE: UPDATE (Modifica prenotazione esistente) -----
        elif action == 'update':
            '''
            UPDATE: Modifica la quantità di posti di una prenotazione esistente
            Dati richiesti: prenotazione_id, quantita (nuovo numero di posti)
            '''
            prenotazione_id = data.get('prenotazione_id')  # ID della prenotazione da modificare
            nuova_quantita = data.get('quantita')          # Nuovo numero di posti

            # Cerco la prenotazione nel database
            prenotazione = Prenotazione.query.get_or_404(prenotazione_id)

            # VALIDAZIONE 1: Controllo che la prenotazione appartenga all'utente loggato
            if prenotazione.utente_id != session['user_id']:
                return jsonify({'error': 'Non autorizzato'}), 403

            # VALIDAZIONE 2: Controllo che la prenotazione sia ancora confermata (non annullata)
            if prenotazione.stato != 'confermata':
                return jsonify({'error': 'Non puoi modificare questa prenotazione'}), 400

            # Aggiorno la quantità e salvo nel database
            try:
                prenotazione.quantita = nuova_quantita
                db.session.commit()
                return jsonify({'message': 'Prenotazione aggiornata!'})
            except Exception:
                db.session.rollback()  # In caso di errore, annullo le modifiche
                return jsonify({'error': 'Errore durante la modifica'}), 500

        # ----- AZIONE: DELETE (Cancella prenotazione) -----
        elif action == 'delete':
            '''
            DELETE: Annulla una prenotazione esistente (soft delete)
            Dati richiesti: prenotazione_id
            Nota: Non cancella fisicamente dal database, ma cambia lo stato in 'annullata'
            '''
            prenotazione_id = data.get('prenotazione_id')  # ID della prenotazione da cancellare

            # Cerco la prenotazione nel database
            prenotazione = Prenotazione.query.get_or_404(prenotazione_id)

            # VALIDAZIONE: Controllo che la prenotazione appartenga all'utente loggato
            if prenotazione.utente_id != session['user_id']:
                return jsonify({'error': 'Non autorizzato'}), 403

            # Cambio lo stato a 'annullata' invece di cancellarla fisicamente (soft delete)
            try:
                prenotazione.stato = 'annullata'
                db.session.commit()
                return jsonify({'message': 'Prenotazione cancellata!'})
            except Exception:
                db.session.rollback()  # In caso di errore, annullo le modifiche
                return jsonify({'error': 'Errore durante la cancellazione'}), 500

@app.route('/prenotazioni')
@login_required
def prenotazioni():
    '''
    Route: /prenotazioni
    Pagina dove il passeggero vede tutte le sue prenotazioni

    Cosa fa: Mostra una lista completa delle prenotazioni dell'utente loggato,
             permettendo di modificarle o cancellarle. Solo per passeggeri.

    Valore di ritorno:
        template -> pagina HTML prenotazioni.html con lista prenotazioni utente
    '''
    # Controllo che l'utente sia un passeggero
    user = Utente.query.get(session['user_id'])
    if not user.is_passeggero():
        flash('Accesso negato. Funzione riservata ai passeggeri.', 'danger')
        return redirect(url_for('index'))

    # Mostro la pagina (i dati vengono caricati via JavaScript chiamando /api/prenotazioni)
    return render_template('prenotazioni.html')

# ========================================
# ROUTES PER PERSONALE DI BORDO
# ========================================
# Queste routes sono accessibili solo al personale (amministratori)

@app.route('/dashboard')
@personale_required  # Solo personale può accedere
def dashboard_personale():
    '''
    Route: /dashboard
    Dashboard amministrativa con statistiche generali del sistema

    Cosa fa: Mostra una panoramica con il numero totale di eventi, repliche,
             prenotazioni attive e passeggeri registrati. È la home del personale.

    Valore di ritorno:
        template -> pagina HTML dashboard.html con statistiche
    '''
    # Conto il numero totale di eventi nel sistema
    total_eventi = Evento.query.count()

    # Conto il numero totale di repliche (date/orari) programmate
    total_repliche = Replica.query.count()

    # Conto solo le prenotazioni confermate (non quelle annullate)
    total_prenotazioni = Prenotazione.query.filter_by(stato='confermata').count()

    # Conto i passeggeri attivi (esclusi quelli disattivati)
    total_passeggeri = Utente.query.filter_by(ruolo='passeggero', attivo=True).count()

    # Passo i dati al template HTML
    return render_template('dashboard.html',
                         total_eventi=total_eventi,
                         total_repliche=total_repliche,
                         total_prenotazioni=total_prenotazioni,
                         total_passeggeri=total_passeggeri)

@app.route('/gestione-locali')
@personale_required  # Solo personale può accedere
def gestione_locali():
    '''
    Route: /gestione-locali
    Pagina per visualizzare tutti i locali della nave e i posti disponibili

    Cosa fa: Mostra l'elenco di tutti i locali (teatri, sale, ristoranti) della nave
             con il numero di posti, eventi attivi e disponibilità. Permette al
             personale di monitorare l'utilizzo degli spazi.

    Valore di ritorno:
        template -> pagina HTML gestione_locali.html con lista locali
    '''
    # Recupero tutti i locali dal database
    locali = Locale.query.all()

    # Preparo i dati da passare al template
    locali_data = []
    for locale in locali:
        # Conto quanti eventi hanno almeno una replica programmata in questo locale
        eventi_attivi = len([e for e in locale.rel_eventi if len(e.rel_repliche) > 0])
        posti_totali = locale.posti

        # Creo un dizionario con tutte le info del locale
        locali_data.append({
            'id': locale.id,
            'nome_locale': locale.nome_locale,
            'luogo': locale.luogo,  # Es: "Ponte 5, Prua"
            'posti': posti_totali,
            'eventi_attivi': eventi_attivi,
            # Lista degli eventi che si tengono in questo locale
            'eventi': [{'nome': e.nome_evento, 'repliche': len(e.rel_repliche)} for e in locale.rel_eventi]
        })

    # Passo i dati al template
    return render_template('gestione_locali.html', locali=locali_data)

@app.route('/gestione-utenti')
@personale_required  # Solo personale può accedere
def gestione_utenti():
    '''
    Route: /gestione-utenti
    Pagina per gestire tutti gli utenti del sistema (passeggeri e personale)

    Cosa fa: Visualizza la lista di tutti gli utenti registrati con possibilità
             di cercare per nome/email e filtrare per ruolo. Permette al personale
             di inserire, modificare o disattivare utenti.

    Parametri URL (opzionali):
        search -> testo da cercare in nome/cognome/email
        ruolo -> filtro per ruolo ('passeggero' o 'personale')

    Valore di ritorno:
        template -> pagina HTML gestione_utenti.html con lista utenti filtrata
    '''
    # Prendo i parametri di ricerca dall'URL (se presenti)
    search = request.args.get('search', '')  # Testo di ricerca
    ruolo_filter = request.args.get('ruolo', '')  # Filtro per ruolo

    # Inizio la query al database
    query = Utente.query

    # Se c'è un testo di ricerca, filtro per nome/cognome/email
    if search:
        query = query.filter(or_(
            Utente.nome.contains(search),
            Utente.cognome.contains(search),
            Utente.email.contains(search)
        ))

    # Se c'è un filtro per ruolo, lo applico
    if ruolo_filter:
        query = query.filter_by(ruolo=ruolo_filter)

    # Eseguo la query e ottengo tutti gli utenti che corrispondono ai filtri
    utenti = query.all()

    # Passo i dati al template, inclusi i parametri di ricerca per mantenerli nel form
    return render_template('gestione_utenti.html', utenti=utenti, search=search, ruolo_filter=ruolo_filter)

# ========================================
# API GESTIONE UTENTI (PERSONALE)
# ========================================

@app.route('/api/utenti', methods=['GET', 'POST', 'PUT', 'DELETE'])
@personale_required  # Solo personale può accedere
def api_utenti():
    '''
    API: /api/utenti
    API REST completa per la gestione degli utenti (CRUD completo)

    Cosa fa: Permette al personale di:
             - GET: visualizzare tutti gli utenti
             - POST: creare un nuovo utente (passeggero o personale)
             - PUT: modificare i dati di un utente esistente
             - DELETE: disattivare un utente (soft delete)

    Metodi HTTP supportati:
        GET -> lista tutti gli utenti
        POST -> crea nuovo utente
        PUT -> modifica utente esistente
        DELETE -> disattiva utente

    Valore di ritorno:
        JSON con dati utenti o messaggio di successo/errore
    '''
    # ===== METODO GET: VISUALIZZA TUTTI GLI UTENTI =====
    if request.method == 'GET':
        '''
        GET: Restituisce la lista completa di tutti gli utenti nel sistema
        '''
        # Recupero tutti gli utenti dal database
        utenti = Utente.query.all()

        # Trasformo in JSON (array di oggetti utente)
        return jsonify([{
            'id': u.id, 'nome': u.nome, 'cognome': u.cognome,
            'email': u.email, 'telefono': u.telefono, 'ruolo': u.ruolo, 'attivo': u.attivo
        } for u in utenti])

    # ===== METODO POST: CREA NUOVO UTENTE =====
    elif request.method == 'POST':
        '''
        POST: Crea un nuovo utente (passeggero o personale)
        Dati richiesti: nome, cognome, email, password
        Dati opzionali: telefono, ruolo (default: 'passeggero')
        '''
        data = request.json  # Ricevo i dati in JSON

        try:
            # Creo un nuovo oggetto Utente
            nuovo_utente = Utente(
                nome=data['nome'],
                cognome=data['cognome'],
                email=data['email'],
                telefono=data.get('telefono', ''),  # Opzionale
                password=data['password'],
                ruolo=data.get('ruolo', 'passeggero'),  # Default: passeggero
                attivo=True  # Il nuovo utente è attivo di default
            )
            db.session.add(nuovo_utente)  # Aggiungo al database
            db.session.commit()            # Salvo
            return jsonify({'message': 'Utente creato con successo'}), 201
        except Exception as e:
            db.session.rollback()  # In caso di errore, annullo
            return jsonify({'error': str(e)}), 400

    # ===== METODO PUT: MODIFICA UTENTE ESISTENTE =====
    elif request.method == 'PUT':
        '''
        PUT: Modifica i dati di un utente esistente
        Dati richiesti: id (ID dell'utente da modificare)
        Dati opzionali: tutti i campi modificabili
        '''
        data = request.json
        utente_id = data.get('id')  # Prendo l'ID dell'utente da modificare

        # VALIDAZIONE 1: Controllo che sia stato fornito l'ID
        if not utente_id:
            return jsonify({'error': 'ID utente richiesto'}), 400

        # Cerco l'utente nel database
        utente = Utente.query.get(utente_id)
        if not utente:
            return jsonify({'error': 'Utente non trovato'}), 404

        try:
            # Aggiorno solo i campi che sono stati forniti nel JSON
            if 'nome' in data:
                utente.nome = data['nome']
            if 'cognome' in data:
                utente.cognome = data['cognome']
            if 'email' in data:
                utente.email = data['email']
            if 'telefono' in data:
                utente.telefono = data['telefono']
            if 'password' in data and data['password']:  # Password solo se non vuota
                utente.password = data['password']
            if 'ruolo' in data:
                utente.ruolo = data['ruolo']
            if 'attivo' in data:
                utente.attivo = data['attivo']

            db.session.commit()  # Salvo le modifiche
            return jsonify({'message': 'Utente aggiornato con successo'}), 200
        except Exception as e:
            db.session.rollback()  # In caso di errore, annullo
            return jsonify({'error': str(e)}), 400

    # ===== METODO DELETE: DISATTIVA UTENTE =====
    elif request.method == 'DELETE':
        '''
        DELETE: Disattiva un utente (soft delete)
        Dati richiesti: id (ID dell'utente da disattivare)
        Nota: Non cancella fisicamente dal database, ma imposta attivo=False
        '''
        data = request.json
        utente_id = data.get('id')

        # VALIDAZIONE 1: Controllo che sia stato fornito l'ID
        if not utente_id:
            return jsonify({'error': 'ID utente richiesto'}), 400

        # Cerco l'utente nel database
        utente = Utente.query.get(utente_id)
        if not utente:
            return jsonify({'error': 'Utente non trovato'}), 404

        # VALIDAZIONE 2: Impedisco al personale di cancellare se stesso
        if utente.id == session['user_id']:
            return jsonify({'error': 'Non puoi cancellare il tuo stesso account'}), 400

        try:
            # Soft delete: disattivo l'utente invece di eliminarlo
            # Questo mantiene i dati storici (prenotazioni, ecc.)
            utente.attivo = False
            db.session.commit()
            return jsonify({'message': 'Utente disattivato con successo'}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400

# ========================================
# GESTIONE ERRORI
# ========================================
# Questi handlers gestiscono gli errori HTTP comuni

@app.errorhandler(404)
def not_found(error):
    '''
    Error Handler: 404 Not Found
    Gestisce gli errori quando una pagina non viene trovata

    Cosa fa: Quando l'utente cerca di accedere a una pagina che non esiste
             (es: /pagina-inesistente), mostro una pagina di errore personalizzata.

    Valore di ritorno:
        template -> pagina HTML error.html con messaggio di errore 404
    '''
    return render_template('error.html', error="Pagina non trovata"), 404

@app.errorhandler(500)
def internal_error(error):
    '''
    Error Handler: 500 Internal Server Error
    Gestisce gli errori interni del server

    Cosa fa: Quando si verifica un errore non gestito nel codice
             (es: errore database, eccezione Python), mostro una pagina di errore
             e faccio rollback del database per sicurezza.

    Valore di ritorno:
        template -> pagina HTML error.html con messaggio di errore 500
    '''
    # Faccio rollback del database in caso di transazione interrotta
    db.session.rollback()
    return render_template('error.html', error="Errore interno del server"), 500

# ========================================
# AVVIO APPLICAZIONE
# ========================================
if __name__ == '__main__':
    '''
    Punto di ingresso dell'applicazione

    Cosa fa: Quando eseguo "python app.py", Flask avvia il server web locale.
             debug=True abilita:
             - Auto-reload quando modifico il codice
             - Messaggi di errore dettagliati
             - Debugger interattivo in caso di errori

    '''
    app.run(debug=True)