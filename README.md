# Holy War

## Primo avvio su Windows 10 o 11 a 64 bit

1. Clona il repository oppure estrai lo ZIP di GitHub in una cartella scrivibile. Non eseguire i file dall’archivio compresso.
2. Fai doppio clic su **Prepara Holy War.bat**. Al primo avvio serve una connessione Internet.
3. Quando leggi **Ambiente pronto**, apri **Avvia Holy War.bat**. Per modificare il gioco, apri la cartella del progetto nel tuo editor e seleziona `.venv\Scripts\python.exe` come interprete.

La preparazione cerca Python 3.11 o successivo a 64 bit. Se manca usa WinGet per installare Python 3.13 per l’utente corrente e accetta le condizioni del pacchetto e della sorgente WinGet. Crea un ambiente isolato in `.venv`, installa il progetto modificabile con le dipendenze di sviluppo dichiarate in `pyproject.toml`, esegue la validazione delle carte e i test. Se trova un ambiente inutilizzabile, lo rinomina in `.venv-backup-<data e ora>`. Puoi ripetere la preparazione dopo un aggiornamento.

Per giocare offline e sviluppare il motore bastano questi passaggi. La finestra desktop usa Microsoft Edge WebView2. Se la preparazione non trova WebView2 prova a installarlo tramite WinGet. Se l’operazione fallisce, installa il [runtime WebView2](https://developer.microsoft.com/microsoft-edge/webview2/) oppure usa il browser. Node.js è facoltativo.

## Comandi da PowerShell

Esegui i comandi dalla cartella che contiene `pyproject.toml`. Non serve attivare manualmente l’ambiente virtuale.

| Operazione | Comando |
|---|---|
| Preparazione completa | `& ".\Prepara Holy War.bat"` |
| Aggiornamento dipendenze senza test | `& ".\Prepara Holy War.bat" -SkipTests` |
| Gioco in finestra | `& ".\Avvia Holy War.bat"` |
| Gioco nel browser | `& ".\Avvia Holy War.bat" --browser` |
| Solo server locale | `.\.venv\Scripts\python.exe -m holywar.web --no-browser` |
| Validazione dati e script delle carte | `.\.venv\Scripts\python.exe -m holywar.validation` |
| Tutti i test | `.\.venv\Scripts\python.exe -m pytest -ra` |
| Test del motore e delle carte | `.\.venv\Scripts\python.exe -m pytest tests/test_card_mechanics_regressions.py -v` |
| Solo test relativi a Monsone | `.\.venv\Scripts\python.exe -m pytest -k monsone` |
| Verifica apertura finestra desktop | `.\.venv\Scripts\python.exe -m holywar.web --smoke-window --port 0` |

Per modificare HTML, CSS e JavaScript avvia in modalità browser e aggiorna la pagina con **Ctrl+F5**. Per modifiche Python riavvia il server. L’indirizzo predefinito è `http://127.0.0.1:5174/`. Usa **Ctrl+C** nel terminale per fermarlo. Se usi Node, `npm run dev -- --browser` richiama lo stesso avvio.

### Preparazione manuale

Se WinGet non è disponibile, installa [Python per Windows](https://www.python.org/downloads/windows/) a 64 bit con il launcher, riapri PowerShell e riprova il BAT. In alternativa esegui questi comandi.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m holywar.validation
.\.venv\Scripts\python.exe -m pytest
```

## Sviluppare le carte

Ogni carta del catalogo deve avere un unico file in `holywar/effects/card_scripts/cards/<tipo>/`.
`SCRIPT` descrive le azioni e le condizioni usando le operazioni generiche del runtime.
Le regole particolari devono restare nel file della carta:

- `ACTION_HANDLERS`: mappa delle azioni personalizzate a funzioni con firma
  `(runtime, engine, owner_idx, source_uid, targets, effect)`; il runtime le cerca nello script della sorgente.
- `RULE_HOOKS`: modificatori di regole con firma `(runtime, engine, value, **context)`.
  Ogni funzione verifica se la propria carta o protezione si applica e restituisce il valore aggiornato.
- `TARGETING_HANDLERS`: adattatori opzionali `web_options(session, uid, player_idx)` e
  `gui_target(gui, uid)` per selezioni particolari; `target_payload_prefix` identifica il formato del payload.

Motore, AI e interfacce non devono introdurre controlli sul nome di una carta per applicarne gli effetti.
I test in `tests/test_card_script_architecture.py` verificano la copertura del catalogo,
la collocazione degli script e la separazione delle azioni personalizzate dal runtime condiviso.

Se vuoi usare deck premade custom, aggiungi `--premades-json "my_premades.json"` al comando.

I deck creati/modificati da GUI vengono salvati in:
- Windows: `%APPDATA%\HolyWar\premade_decks.json`

Al primo avvio questo archivio personale viene inizializzato con i deck base inclusi
nel gioco. In seguito gli aggiornamenti non lo sovrascrivono: ogni giocatore puo
modificare o eliminare i deck base e crearne di propri. Dal Deck Editor e possibile
importare uno o piu file JSON ed esportare uno o piu deck selezionati in un unico
pacchetto JSON condivisibile.

La vecchia GUI desktop e la CLI restano nel repository soltanto come riferimento compatibile durante il completamento del porting.

## Guida, tutorial e dati locali

La guida è disponibile dalla home e dal menu di pausa. Cerca una regola e premi Invio. Le dimostrazioni si possono rivedere, avanzare a mano e, dove indicato, controllare trascinando la carta nella zona illuminata. Il tutorial comprende 12 capitoli e una prova sul campo contro il Custode. La prova e il Campo di prova funzionano anche senza mazzi salvati.

Il Deck Editor conserva la libreria in `%APPDATA%\HolyWar\premade_decks.json`. Il file distribuito in `holywar/data` serve per la prima inizializzazione e per il pulsante **Recupera deck iniziali**. Una libreria vuota è valida. Il recupero aggiunge gli identificativi mancanti e conserva i mazzi modificati. Per conservare un originale usa **Salva copia** prima di modificarlo.

Prima di aggiornare una vecchia installazione esporta i mazzi personali. I vecchi programmi di disinstallazione possono cancellare la cartella dei dati. Lo script di installazione aggiornato conserva i dati utente.

I progressi del tutorial e lo storico delle partite concluse vengono salvati nel profilo web locale. Browser, finestra desktop e porte diverse possono avere archivi separati. Lo storico permette di rivedere le posizioni osservate durante il duello e di cancellare tutte le registrazioni. Non registra il contenuto delle mani.

La modalità **Auto** esclude le risposte per cui il motore segnala esplicitamente l’assenza di bersagli validi. **Sì** mantiene le finestre complete e **No** disattiva le risposte facoltative. Usa i pulsanti nella barra per rispondere o premi Spazio per passare quando il campo ha il focus.

## Modalità e strumenti

- Modalita `1v1 locale`, `vs AI` e multiplayer online 1v1 tramite Epic Online Services
- Deck test deterministici per ogni religione (niente deck casuali)
- Deck premade selezionabili per religione nella GUI
- Meccaniche core: pesca, ispirazione, mano max 8, campo attacco/difesa, attacchi, peccato, cimitero, scomunica, token
- Effetti implementati carta per carta tramite script
- Deck Editor e Laboratorio Partita integrati
- Log partita consultabile nell'interfaccia
- Test automatici con `pytest`

## Architettura Effetti

- `holywar/effects/library.py`: dispatcher leggero
- `holywar/effects/runtime.py`: facade runtime con dataclass/spec comuni
- `holywar/effects/runtime_sections/registry.py`: bootstrap script e proprieta statiche carta
- `holywar/effects/runtime_sections/resolution.py`: play/enter/activate e binding trigger
- `holywar/effects/runtime_sections/effects.py`: dispatcher centrale delle action runtime
- `holywar/effects/runtime_sections/effects_combat.py`: buff/debuff, scudi, equipment, damage, faith/strength combat effects
- `holywar/effects/runtime_sections/effects_board.py`: stato turno/campo, swap righe, controllo temporaneo, sigilli e tick speciali
- `holywar/effects/runtime_sections/effects_decking.py`: draw, mill, recover, ricerca e manipolazione reliquiario/cimitero
- `holywar/effects/runtime_sections/effects_removal.py`: destroy, excommunicate e spostamenti semplici verso la mano/uscita campo
- `holywar/effects/runtime_sections/effects_resources.py`: sin, inspiration e faith/flag effects
- `holywar/effects/runtime_sections/effects_summoning.py`: summon, token e ingressi sul campo
- `holywar/effects/runtime_sections/effects_targeting.py`: targeting, move tra zone, equipment, token summon
- `holywar/effects/runtime_sections/effects_conditions.py`: matching eventi/condizioni e requirement cards
- `holywar/effects/card_scripts/cards/...`: script per carta, uno per file

## Note

Il motore usa nomi/variabili in inglese e testi output in italiano.

## Creare l’installer Windows x64

### Una volta per ogni PC di sviluppo

```powershell
& ".\Prepara Holy War.bat" -BuildTools
```

Questa opzione prepara anche PyInstaller, il kit .NET 8 locale in `.tools\dotnet` e Inno Setup 6 tramite WinGet. Potrebbe apparire una richiesta di autorizzazione di Windows. Se WinGet manca, installa [Inno Setup 6](https://jrsoftware.org/isdl.php) manualmente.

Il setup include il bridge EOS e il runtime, con un client EOS pubblico dedicato per il login automatico tramite Device ID. Per compilare il bridge serve il kit Epic.

1. Scarica l’SDK EOS C# per Windows dal portale Epic e scompattalo in `multiplayer\eos-sdk`. Controlla la presenza di `SDK\Source` e `SDK\Bin\EOSSDK-Win64-Shipping.dll` dentro quella cartella.
2. Configura il client con il comando seguente. Lo script crea `multiplayer\eos.settings.json`. Questa configurazione resta sul PC di sviluppo. Non pubblicarla.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\scripts\configure_eos.ps1"
```

Vedi [guida multiplayer](multiplayer/README.md) per configurare il prodotto Epic.

### Per ogni nuova versione

Chiudi le copie di Holy War eseguite da `dist`. Sostituisci `0.5.0` con il numero della release.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\scripts\build_installer.ps1" -Version "0.5.0"
```

Lo script aggiorna gli strumenti, esegue i test, rigenera `build` e `dist\HolyWar`, verifica il server e la finestra, pubblica il bridge EOS e compila il setup. Il file da distribuire è **`installer\dist\HolyWar-Setup-0.5.0.exe`**. Chi lo installa non deve preparare l’ambiente di sviluppo.

Usa `-SkipPyInstaller` solo per ricreare il setup da una build già aggiornata. Questa opzione riutilizza anche le vecchie copie di codice, grafica e carte dentro `dist\HolyWar`.

L’app si installa in `%LOCALAPPDATA%\Programs\Holy War`. Se non parte, consulta `%APPDATA%\HolyWar\startup_error.log`. Le nuove build conservano i profili alla disinstallazione. Esporta i mazzi prima di disinstallare una versione precedente.
## Pubblicare Holy War su GitHub

Prima della prima release configura il [client EOS pubblico](multiplayer/README.md#online-automatico-con-device-id). Il suo Client Secret viene distribuito nel setup ed e leggibile dai giocatori. Le credenziali di sviluppo restano separate.

Il ciclo di test parte da **0.0.1**. Il tag storico v0.4.3 resta riservato.
Dopo git add, verifica le modifiche con git diff --cached e avvia il controllo prima del commit e del push su main.

```powershell
.\.venv\Scripts\python.exe .\scripts\check_release.py --git-only
```

Il controllo cerca valori EOS locali e alcuni formati di dati sensibili. Non sostituisce la revisione manuale. Se cambiano Python, .NET o i file del gioco, verifica ogni variazione in scripts/public_files.txt prima di aggiornare la lista.
Dalla radice del progetto avvia il comando seguente con Git Credential Manager
configurato per un account che possa pubblicare release.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\scripts\publish_release.ps1"
```

Inserisci il numero senza v e il testo del changelog. Per note su più righe, prepara
`web_concept/changelog.txt` e `web_concept/version.txt` nello stesso commit. Se la versione
corrisponde, premi Invio alla richiesta del changelog per usare il file.
Lo script usa le stesse note per il setup e la release GitHub. Dopo i test e la build
carica il setup in bozza e pubblica solo dopo la verifica SHA-256.
In caso di errore di upload controlla le bozze su GitHub prima di riprovare.

La prima installazione richiede il setup scaricato da GitHub Releases.
Dalla 0.0.2 il desktop Windows controlla la release stabile Latest prima di aprire il gioco.
Se trova una versione superiore, la memorizza in `%APPDATA%\HolyWar\updates\minimum.txt`.
Si può aggiornare o uscire. Dopo la verifica SHA-256, il setup installa e riapre il gioco.
La versione desktop installata richiede la verifica online a ogni avvio, anche per le partite locali.
Se la verifica fallisce, riprova o esci. Rimuovere una release non cancella il minimo già rilevato.
In caso di problemi pubblica una correzione con un numero superiore.
Il link Changelog mostra le note della versione installata, usando il testo GitHub
se la release corrente corrisponde e altrimenti quello incluso nel setup.
Diagnostica in `%APPDATA%\HolyWar\updates\error.log`.
Il controllo si affida a GitHub e ai permessi di pubblicazione del repository.
Le build precedenti prive di aggiornamento automatico richiedono il nuovo setup.

### Licenze di prova da implementare

Prevedere chiavi individuali consegnate dall'autore, attivazione al primo avvio,
elenco delle attivazioni, revoca e reset anche in blocco a fine test.
Valutare un servizio gestito per controllare lo stato delle chiavi e definire
un periodo di tolleranza offline. Per ora il gioco rimane ad accesso libero.
