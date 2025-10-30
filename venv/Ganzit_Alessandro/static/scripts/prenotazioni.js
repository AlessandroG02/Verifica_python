/**
 * Script per la gestione delle prenotazioni utente
 * Autore: Ganzit Alessandro
 *
 * Funzionalità:
 * - Caricamento dinamico delle prenotazioni dell'utente loggato
 * - Modifica quantità posti prenotati
 * - Cancellazione prenotazioni
 */

// Event listener che si attiva quando il DOM è completamente caricato
document.addEventListener('DOMContentLoaded', () => {
    // Carica automaticamente tutte le prenotazioni dell'utente
    loadPrenotazioni();
});

/**
 * Funzione per caricare tutte le prenotazioni dell'utente tramite chiamata API
 * Visualizza le prenotazioni in una tabella HTML dinamica
 */
function loadPrenotazioni() {
    // Chiamata GET all'API per ottenere le prenotazioni dell'utente loggato
    fetch('/api/prenotazioni')
        .then(response => response.json()) // Converte la risposta in JSON
        .then(prenotazioni => {
            // Riferimento al container HTML dove inserire le prenotazioni
            const container = document.getElementById('prenotazioni-container');

            // Controllo se l'utente non ha prenotazioni
            if (prenotazioni.length === 0) {
                container.innerHTML = '<p>Non hai ancora effettuato prenotazioni.</p>';
            } else {
                // Costruisce dinamicamente una tabella HTML con tutte le prenotazioni
                container.innerHTML = `
                    <table class="table">
                        <thead>
                            <tr>
                                <th>Evento</th>
                                <th>Locale</th>
                                <th>Data e Ora</th>
                                <th>Quantità</th>
                                <th>Stato</th>
                                <th>Azioni</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${prenotazioni.map(p => `
                                <tr>
                                    <!-- Nome dell'evento prenotato -->
                                    <td>${p.evento}</td>

                                    <!-- Locale dove si tiene l'evento -->
                                    <td>${p.locale}</td>

                                    <!-- Data e ora della replica -->
                                    <td>${p.data_ora}</td>

                                    <!-- Campo input per modificare la quantità -->
                                    <td>
                                        <input type="number"
                                               min="1"
                                               value="${p.quantita}"
                                               id="quantita-${p.id}"
                                               ${p.annullato ? 'disabled' : ''}>
                                    </td>

                                    <!-- Badge colorato per lo stato (confermato/annullato) -->
                                    <td>
                                        ${p.annullato
                                            ? '<span class="text-danger">Annullato</span>'
                                            : '<span class="text-success">Confermato</span>'}
                                    </td>

                                    <!-- Bottoni azioni (solo se non annullato) -->
                                    <td>
                                        ${p.annullato ? '' : `
                                            <button onclick="modificaPrenotazione(${p.id})"
                                                    class="btn btn-sm btn-primary">
                                                Modifica
                                            </button>
                                            <button onclick="cancellaPrenotazione(${p.id})"
                                                    class="btn btn-sm btn-danger">
                                                Cancella
                                            </button>
                                        `}
                                    </td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                `;
            }
        })
        .catch(error => {
            // Gestione errori in caso di fallimento della chiamata API
            console.error('Error:', error);
            document.getElementById('prenotazioni-container').innerHTML =
                '<p>Si è verificato un errore nel caricamento delle prenotazioni.</p>';
        });
}

/**
 * Funzione per modificare la quantità di posti di una prenotazione esistente
 * Invia una richiesta POST all'API con action='update'
 *
 * @param {number} prenotazioneId - ID della prenotazione da modificare
 */
function modificaPrenotazione(prenotazioneId) {
    // Legge il nuovo valore della quantità dall'input corrispondente
    const nuovaQuantita = parseInt(document.getElementById(`quantita-${prenotazioneId}`).value);

    // Validazione lato client: la quantità deve essere almeno 1
    if (nuovaQuantita < 1) {
        alert('La quantità deve essere almeno 1');
        return;
    }

    // Chiamata POST all'API per aggiornare la prenotazione
    fetch('/api/prenotazioni', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json', // Specifica che inviamo JSON
        },
        body: JSON.stringify({
            action: 'update',                   // Azione: modifica prenotazione esistente
            prenotazione_id: prenotazioneId,    // ID della prenotazione da modificare
            quantita: nuovaQuantita             // Nuova quantità di posti
        }),
    })
    .then(response => response.json()) // Converte la risposta in JSON
    .then(data => {
        // Gestione della risposta del server
        if (data.message) {
            // Successo: mostra messaggio e ricarica la lista (per aggiornare i dati)
            alert(data.message);
            loadPrenotazioni();
        } else if (data.error) {
            // Errore dal server: mostra il messaggio di errore
            alert(data.error);
        }
    })
    .catch(error => {
        // Gestione errori di rete o altri errori imprevisti
        console.error('Error:', error);
        alert('Si è verificato un errore durante la modifica della prenotazione.');
    });
}

/**
 * Funzione per cancellare una prenotazione (soft delete)
 * Cambia lo stato della prenotazione in 'annullata' invece di eliminarla dal database
 *
 * @param {number} prenotazioneId - ID della prenotazione da cancellare
 */
function cancellaPrenotazione(prenotazioneId) {
    // Richiede conferma all'utente prima di procedere con la cancellazione
    if (confirm('Sei sicuro di voler cancellare questa prenotazione?')) {
        // Chiamata POST all'API per cancellare la prenotazione
        fetch('/api/prenotazioni', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json', // Specifica che inviamo JSON
            },
            body: JSON.stringify({
                action: 'delete',                   // Azione: cancella prenotazione
                prenotazione_id: prenotazioneId     // ID della prenotazione da cancellare
            }),
        })
        .then(response => response.json()) // Converte la risposta in JSON
        .then(data => {
            // Gestione della risposta del server
            if (data.message) {
                // Successo: mostra messaggio e ricarica la lista
                alert(data.message);
                loadPrenotazioni();
            } else if (data.error) {
                // Errore dal server: mostra il messaggio di errore
                alert(data.error);
            }
        })
        .catch(error => {
            // Gestione errori di rete o altri errori imprevisti
            console.error('Error:', error);
            alert('Si è verificato un errore durante la cancellazione della prenotazione.');
        });
    }
}
