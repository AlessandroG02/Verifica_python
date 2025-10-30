"""
Modelli del Database - Sistema Gestione Eventi Nave da Crociera
Autore: Ganzit Alessandro
Data: 07/10/2024

Questo modulo definisce i modelli ORM (Object-Relational Mapping) per il database MySQL.
Utilizza SQLAlchemy per mappare le classi Python su tabelle del database.

Struttura Database:
- Locale: Locali della nave (teatro, sala concerti, etc.)
- Evento: Eventi culturali e di intrattenimento
- Replica: Date e orari specifici di un evento
- Utente: Utenti del sistema (passeggeri e personale)
- Prenotazione: Prenotazioni effettuate dai passeggeri
"""

# Import delle librerie necessarie
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy_serializer import SerializerMixin
from sqlalchemy import func
from datetime import datetime

# Inizializzazione dell'istanza SQLAlchemy
# Questa variabile verrà utilizzata in app.py per connettere Flask al database
db = SQLAlchemy()

# ========================================
# MODELLO: LOCALE
# ========================================
class Locale(db.Model, SerializerMixin):
    """
    Modello per i locali della nave dove si tengono gli eventi.

    Rappresenta spazi fisici come teatro, sala concerti, ristorante, pool deck, etc.
    Ogni locale ha una capacità massima di posti.

    Attributes:
        id (int): Chiave primaria auto-incrementale
        nome_locale (str): Nome del locale (es: "Teatro Principale")
        luogo (str): Ubicazione sulla nave (es: "Ponte 5, Prua")
        posti (int): Capacità massima del locale
        rel_eventi (relationship): Relazione con gli eventi che si tengono nel locale
    """
    __tablename__ = 'locali'

    # Colonne della tabella
    id = db.Column(db.Integer, primary_key=True)
    nome_locale = db.Column(db.String(50), nullable=False)
    luogo = db.Column(db.String(100), nullable=False)
    posti = db.Column(db.Integer, nullable=False)

    # Relazione One-to-Many: Un locale può ospitare molti eventi
    rel_eventi = db.relationship('Evento', back_populates='rel_locale', lazy=True)

    # Regole di serializzazione: evita loop infiniti quando si converte in JSON
    serialize_rules = ('-rel_eventi.rel_locale',)

# ========================================
# MODELLO: EVENTO
# ========================================
class Evento(db.Model, SerializerMixin):
    """
    Modello per gli eventi culturali e di intrattenimento.

    Rappresenta spettacoli, concerti, attività ricreative, etc.
    Ogni evento si tiene in un locale specifico e può avere multiple repliche (date/orari).

    Attributes:
        id (int): Chiave primaria auto-incrementale
        locale_id (int): Foreign key verso la tabella locali
        nome_evento (str): Nome dell'evento (es: "Concerto Beethoven")
        img (str): Percorso dell'immagine dell'evento
        descrizione (str): Descrizione dettagliata dell'evento
        created_at (datetime): Timestamp di creazione del record
        rel_locale (relationship): Relazione con il locale dove si tiene
        rel_repliche (relationship): Relazione con le repliche (date/orari) dell'evento
    """
    __tablename__ = 'eventi'

    # Colonne della tabella
    id = db.Column(db.Integer, primary_key=True)
    locale_id = db.Column(db.Integer, db.ForeignKey('locali.id'), nullable=False)
    nome_evento = db.Column(db.String(200), nullable=False)
    img = db.Column(db.String(500))
    descrizione = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=func.current_timestamp())

    # Relazioni
    # Many-to-One: Molti eventi possono essere in un locale
    rel_locale = db.relationship('Locale', back_populates='rel_eventi', lazy=True)
    # One-to-Many: Un evento può avere molte repliche
    rel_repliche = db.relationship('Replica', back_populates='rel_evento', lazy=True)

    # Regole di serializzazione JSON
    serialize_rules = ('-rel_locale.rel_eventi', '-rel_repliche.rel_evento')

    @classmethod
    def get_all_with_availability(cls):
        """
        Metodo di classe per recuperare tutti gli eventi con eager loading.

        Utilizza joinedload per ottimizzare le query ed evitare il problema N+1.
        Carica in una singola query eventi, locali e repliche associate.

        Returns:
            list: Lista di oggetti Evento con locale e repliche pre-caricati
        """
        return cls.query.options(
            db.joinedload(cls.rel_locale),      # Pre-carica il locale
            db.joinedload(cls.rel_repliche)     # Pre-carica le repliche
        ).all()

# ========================================
# MODELLO: REPLICA
# ========================================
class Replica(db.Model, SerializerMixin):
    """
    Modello per le repliche (date e orari specifici) di un evento.

    Un evento può essere replicato in date e orari diversi. Ogni replica
    ha una propria disponibilità di posti e può essere annullata.

    Attributes:
        id (int): Chiave primaria auto-incrementale
        evento_id (int): Foreign key verso la tabella eventi
        data_ora (datetime): Data e ora della replica
        annullato (bool): Flag che indica se la replica è stata annullata
        rel_evento (relationship): Relazione con l'evento di appartenenza
        rel_prenotazioni (relationship): Relazione con le prenotazioni per questa replica
    """
    __tablename__ = 'repliche'

    # Colonne della tabella
    id = db.Column(db.Integer, primary_key=True)
    evento_id = db.Column(db.Integer, db.ForeignKey('eventi.id'), nullable=False)
    data_ora = db.Column(db.DateTime, nullable=False)
    annullato = db.Column(db.Boolean, default=False)

    # Relazioni
    # Many-to-One: Molte repliche appartengono a un evento
    rel_evento = db.relationship('Evento', back_populates='rel_repliche', lazy=True)
    # One-to-Many: Una replica può avere molte prenotazioni
    rel_prenotazioni = db.relationship('Prenotazione', back_populates='rel_replica', lazy=True)

    # Regole di serializzazione JSON
    serialize_rules = ('-rel_evento.rel_repliche', '-rel_prenotazioni.rel_replica')

    def get_posti_prenotati(self):
        """
        Calcola il numero totale di posti prenotati per questa replica.

        Esegue una query aggregata che somma tutte le quantità delle prenotazioni
        con stato 'confermata' per questa replica.

        Returns:
            int: Numero totale di posti prenotati (0 se non ci sono prenotazioni)
        """
        return db.session.query(func.sum(Prenotazione.quantita)).filter_by(replica_id=self.id).scalar() or 0

    def get_posti_disponibili(self):
        """
        Calcola il numero di posti ancora disponibili per questa replica.

        Sottrae i posti prenotati dalla capacità massima del locale.

        Returns:
            int: Numero di posti disponibili
        """
        return self.rel_evento.rel_locale.posti - self.get_posti_prenotati()

# ========================================
# MODELLO: UTENTE
# ========================================
class Utente(db.Model, SerializerMixin):
    """
    Modello per gli utenti del sistema.

    Rappresenta sia i passeggeri (che possono prenotare eventi) sia il personale
    di bordo (che ha accesso alla dashboard amministrativa).

    Attributes:
        id (int): Chiave primaria auto-incrementale
        cognome (str): Cognome dell'utente
        nome (str): Nome dell'utente
        telefono (str): Numero di telefono (opzionale)
        email (str): Email univoca per il login
        password (str): Password in chiaro (in produzione dovrebbe essere hashata)
        ruolo (str): 'passeggero' o 'personale'
        attivo (bool): Flag per soft delete (False = utente disattivato)
        created_at (datetime): Timestamp di registrazione
        rel_prenotazioni (relationship): Relazione con le prenotazioni dell'utente
    """
    __tablename__ = 'utenti'

    # Colonne della tabella
    id = db.Column(db.Integer, primary_key=True)
    cognome = db.Column(db.String(100), nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    telefono = db.Column(db.String(20))
    email = db.Column(db.String(150), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)
    ruolo = db.Column(db.String(20), default='passeggero')  # 'passeggero' o 'personale'
    attivo = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=func.current_timestamp())

    # Relazione One-to-Many: Un utente può avere molte prenotazioni
    rel_prenotazioni = db.relationship('Prenotazione', back_populates='rel_utente', lazy=True)

    # Regole di serializzazione: escludi password per sicurezza
    serialize_rules = ('-rel_prenotazioni.rel_utente', '-password')

    def is_passeggero(self):
        """
        Verifica se l'utente è un passeggero.

        Returns:
            bool: True se il ruolo è 'passeggero', False altrimenti
        """
        return self.ruolo == 'passeggero'

    def is_personale(self):
        """
        Verifica se l'utente è del personale di bordo.

        Returns:
            bool: True se il ruolo è 'personale', False altrimenti
        """
        return self.ruolo == 'personale'

# ========================================
# MODELLO: PRENOTAZIONE
# ========================================
class Prenotazione(db.Model, SerializerMixin):
    """
    Modello per le prenotazioni degli eventi.

    Traccia le prenotazioni effettuate dai passeggeri per le repliche degli eventi.
    Supporta soft delete (stato='annullata' invece di cancellazione fisica).

    Attributes:
        id (int): Chiave primaria auto-incrementale
        utente_id (int): Foreign key verso la tabella utenti
        replica_id (int): Foreign key verso la tabella repliche
        quantita (int): Numero di posti prenotati
        stato (str): 'confermata' o 'annullata'
        created_at (datetime): Timestamp di creazione della prenotazione
        rel_utente (relationship): Relazione con l'utente che ha prenotato
        rel_replica (relationship): Relazione con la replica prenotata
    """
    __tablename__ = 'prenotazioni'

    # Colonne della tabella
    id = db.Column(db.Integer, primary_key=True)
    utente_id = db.Column(db.Integer, db.ForeignKey('utenti.id'), nullable=False)
    replica_id = db.Column(db.Integer, db.ForeignKey('repliche.id'), nullable=False)
    quantita = db.Column(db.Integer, nullable=False)
    stato = db.Column(db.String(20), default='confermata')  # 'confermata', 'annullata'
    created_at = db.Column(db.DateTime, default=func.current_timestamp())

    # Relazioni
    # Many-to-One: Molte prenotazioni appartengono a un utente
    rel_utente = db.relationship('Utente', back_populates='rel_prenotazioni', lazy=True)
    # Many-to-One: Molte prenotazioni sono per una replica
    rel_replica = db.relationship('Replica', back_populates='rel_prenotazioni', lazy=True)

    # Regole di serializzazione JSON
    serialize_rules = ('-rel_utente.rel_prenotazioni', '-rel_replica.rel_prenotazioni')

    @classmethod
    def get_user_bookings(cls, user_id):
        """
        Metodo di classe per recuperare tutte le prenotazioni di un utente con eager loading.

        Ottimizza le query caricando in anticipo tutte le relazioni necessarie:
        prenotazione -> replica -> evento -> locale

        Args:
            user_id (int): ID dell'utente di cui recuperare le prenotazioni

        Returns:
            list: Lista di oggetti Prenotazione con tutte le relazioni pre-caricate
        """
        return cls.query.filter_by(utente_id=user_id).options(
            # Chain di joinedload per caricare tutte le relazioni in una query
            db.joinedload(cls.rel_replica).joinedload(Replica.rel_evento).joinedload(Evento.rel_locale)
        ).all()

# ========================================
# FUNZIONE DI INIZIALIZZAZIONE DATABASE
# ========================================
def init_db(app):
    """
    Inizializza il database e crea tutte le tabelle se non esistono.

    Questa funzione viene chiamata da app.py durante l'avvio dell'applicazione.
    Utilizza db.create_all() per creare automaticamente tutte le tabelle definite
    nei modelli sopra, basandosi sulle definizioni delle classi.

    Args:
        app: Istanza dell'applicazione Flask
    """
    # Collega SQLAlchemy all'app Flask
    db.init_app(app)

    # Crea il contesto dell'applicazione necessario per operazioni sul database
    with app.app_context():
        # Crea tutte le tabelle se non esistono già
        # Non modifica tabelle esistenti (non è una migrazione)
        db.create_all()
        print("Database inizializzato.")

# Entry point per test diretti del modulo
if __name__ == '__main__':
    # Questo blocco viene eseguito solo se il file è lanciato direttamente
    # (non quando viene importato da app.py)
    init_db()
