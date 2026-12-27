# Modificare le catene

Apri il file della carta sotto `cards/<tipo>/` e cerca `SCRIPT`.
Per esempio, in `cards/maledizione/muraglia.py` trovi queste due righe.

```python
    "chain_mode": "both",
    "chain_event": "attack",
```

| chain_mode | Attivazione manuale dalla mano | Richiesta con Catena ON |
|---|---|---|
| `"manual"` | Sì | Mai |
| `"reaction"` | No | Solo per l’evento configurato |
| `"both"` | Sì | Solo per l’evento configurato |

Per togliere la richiesta a Muraglia, cambia solo `"both"` in `"manual"`.
Conserva `"attack"` e il vincolo del primo attacco. Per aggiungere una richiesta a
una magia che ha `None`, scegli anche un evento compatibile con i suoi bersagli.
Non esiste un evento generico per qualsiasi mossa.

| chain_event | Quando interviene |
|---|---|
| `"attack"` | Attacco avversario |
| `"spell"` | Benedizione o Maledizione avversaria |
| `"curse"` | Solo Maledizione avversaria |
| `"saint"` | Attivazione di un Santo |
| `"target"` | Scelta di un bersaglio |
| `"summon"` | Evocazione |
| `"before_destroy"` | Prima della distruzione |
| `"destroy"` | Dopo la distruzione |
| `"sin"` | Guadagno di Peccato |
| `"discard"` | Scarto della carta stessa per effetto |
| `"field"` | Richiesta specifica già implementata sul terreno |
| `None` | Nessun evento |

Le condizioni in `listen:reaction_...` filtrano ulteriormente l’evento. Mantieni
il nome dell’evento allineato alla funzione. Se giochi manualmente una magia
con questo filtro o con `cancel_current_event`, la prepari per il primo evento
compatibile del turno. Si risolve anche con Catena OFF. Se resta inutilizzata,
va al cimitero a fine turno. L’avversario può rispondere alla preparazione.

Il selettore riguarda le attivazioni rapide esistenti. Restano validi costi,
bersagli, limiti di turno, evocazioni normali e abilità obbligatorie. Sul terreno
`manual` disabilita le richieste opzionali. Per aggiungere un comando a un
permanente serve anche la sua azione di attivazione.

Dalla radice del progetto esegui `.venv\Scripts\python.exe -m holywar.validation`.
Riavvia con `Avvia Holy War.bat` per provare le modifiche. Per distribuirle
con l’eseguibile occorre ricompilarlo. In PvP usa la stessa versione su entrambi
i client. Se cambi la classificazione del catalogo aggiorna anche le attese
in `tests/test_response_timing.py`.
