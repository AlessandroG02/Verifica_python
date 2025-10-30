/**
 * Script per la gestione delle repliche eventi
 * Autore: Ganzit Alessandro
 *
 * Funzionalità:
 * - Caricamento dinamico delle repliche di un evento
 * - Visualizzazione posti disponibili per ogni replica
 * - Prenotazione posti tramite form interattivo
 */

// Event listener che si attiva quando il DOM è completamente caricato
document.addEventListener('DOMContentLoaded', () => {
    // Recupera l'ID dell'evento dal data-attribute del container
    const eventoId = document.getElementById('repliche-container').dataset.eventoId;

    // Carica le repliche dell'evento
    loadRepliche(eventoId);
});

/**
 * Funzione per caricare le repliche di un evento tramite chiamata API
 *
 * @param {number} eventoId - ID dell'evento di cui caricare le repliche
 */
function loadRepliche(eventoId) {
    // Chiamata GET all'API per ottenere i dati delle repliche
    fetch(`/api/repliche/${eventoId}`)
        .then(response => response.json()) // Converte la risposta in JSON
        .then(data => {
            // Riferimento al container HTML dove inserire le repliche
            const container = document.getElementById('repliche-container');

            // Costruisce dinamicamente l'HTML con i dati ricevuti dall'API
            container.innerHTML = `
                <h1 class="mb-4">Repliche di "${data.nome_evento}"</h1>
                <h2 class="mb-3">${data.locale}</h2>
                <div class="alert alert-dark">
                    <strong><span>Luogo: ${data.luogo}</span></strong>
                </div>
                <div class="row">
                    ${data.repliche.map(replica => createReplicaCard(replica)).join('')}
                </div>
            `;
        })
        .catch(error => {
            // Gestione errori in caso di fallimento della chiamata API
            console.error('Error:', error);
        });
}

/**
 * Funzione per creare il HTML di una card replica
 *
 * @param {Object} replica - Oggetto replica con proprietà: id, data_ora, posti_disponibili, annullato
 * @returns {string} HTML della card come stringa
 */
function createReplicaCard(replica) {
    return `
        <div class="col-md-4 mb-3">
            <div class="card">
                <div class="card-body">
                    <!-- Titolo con data e ora della replica -->
                    <h5 class="card-title">${replica.data_ora}</h5>

                    <!-- Numero posti disponibili -->
                    <p class="card-text">Posti disponibili: ${replica.posti_disponibili}</p>

                    <!-- Controllo condizionale: se annullata mostra messaggio, altrimenti form prenotazione -->
                    ${replica.annullato
                        ? '<p class="text-danger">Questa replica è stata annullata.</p>'
                        : `
                            <!-- Form prenotazione con submit handler -->
                            <form onsubmit="prenota(event, ${replica.id})">
                                <div class="mb-3">
                                    <label for="quantita-${replica.id}" class="form-label">Quantità:</label>

                                    <!-- Input numerico con vincoli min/max -->
                                    <input type="number" class="form-control"
                                           id="quantita-${replica.id}"
                                           name="quantita"
                                           value="1"
                                           min="1"
                                           max="${replica.posti_disponibili}">
                                </div>
                                <button type="submit" class="btn btn-outline-info">Prenota</button>
                            </form>
                        `
                    }
                </div>
            </div>
        </div>
    `;
}

/**
 * Funzione per gestire la prenotazione di una replica
 * Invia una richiesta POST all'API per creare una nuova prenotazione
 *
 * @param {Event} event - Evento di submit del form
 * @param {number} replicaId - ID della replica da prenotare
 */
function prenota(event, replicaId) {
    // Previene il comportamento default del form (ricaricamento pagina)
    event.preventDefault();

    // Legge il valore della quantità dall'input corrispondente
    const quantita = parseInt(document.getElementById(`quantita-${replicaId}`).value);

    // Validazione lato client: la quantità deve essere almeno 1
    if (quantita < 1) {
        alert('La quantità deve essere almeno 1');
        return;
    }

    // Chiamata POST all'API per creare la prenotazione
    fetch('/api/prenotazioni', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json', // Specifica che inviamo JSON
        },
        body: JSON.stringify({
            action: 'create',         // Azione da eseguire (create/update/delete)
            replica_id: replicaId,    // ID della replica
            quantita: quantita        // Numero di posti da prenotare
        }),
    })
    .then(response => response.json()) // Converte la risposta in JSON
    .then(data => {
        // Gestione della risposta del server
        if (data.message) {
            // Successo: mostra messaggio e ricarica le repliche (per aggiornare i posti disponibili)
            alert(data.message);
            const eventoId = document.getElementById('repliche-container').dataset.eventoId;
            loadRepliche(eventoId);
        } else if (data.error) {
            // Errore dal server: mostra il messaggio di errore
            alert(data.error);
        }
    })
    .catch((error) => {
        // Gestione errori di rete o altri errori imprevisti
        console.error('Error:', error);
        alert('Si è verificato un errore durante la prenotazione.');
    });
}
