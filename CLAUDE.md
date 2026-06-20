/no_think

# Leak Checker

## Cos'è

Strumento CLI in Python che verifica se un'email o una password compaiono in dati leakati, utilizzando le API pubbliche di [Have I Been Pwned (HIBP)](https://haveibeenpwned.com).

- **Email** → Breached Account API (richiede chiave API)
- **Password** → Pwned Passwords API con protocollo K-Anonymity (niente password in chiaro inviata alla rete)

## File

| File | Ruolo |
|---|---|
| `leak_checker.py` | Script principale — logica di verifica email e password |
| `run_test.py` | Script di test — lancia 4 scenari di prova |
| `README.md` | Documentazione pubblica per GitHub |

## Ambiente

- **Python:** 3.12 (percorso Windows Store)
- **Dipendenze:** `requests`
- **Installazione:** `pip install requests`

## Uso

```bash
# Verifica email
python leak_checker.py --email utente@esempio.it

# Verifica password
python leak_checker.py --password "miaPassword123"

# Entrambi + chiave API (richiesta per il check email)
python leak_checker.py --email utente@esempio.it --password "miaPassword123" --api-key <tua_chiave>

# Test automatizzati
python run_test.py
```

## Come funziona

### Email Check
Chiede a `haveibeenpwned.com/api/v3/breachedaccount/<email>` se l'indirizzo compare in breach noti. Restituisce nome del breach, dominio, data e descrizione.

### Password Check (K-Anonymity)
1. Calcola lo SHA-1 della password
2. Invia solo i **primi 5 caratteri** dell'hash a `api.pwnedpasswords.com/range/<prefix>`
3. Confronta il resto dell'hash in locale — la password originale non lascia mai il terminale

### Errori gestiti
- `401` → chiave API mancante o invalida
- `404` → email non trovata (nessun breach)
- `429` → rate limit, attendi e riprova
- **Guard:** se `--email` è passato senza `--api-key`, il script esce con messaggio chiaro
- UTF-8 su stdout/stderr per compatibilità Windows (cp1252)

## Fix Recenti

### 2025-06 — API Key Authorization (bug fix)
Il parametro `--api-key` era parsed ma non usato: le richieste HTTP partivano senza header `Authorization`, causando errori 401. Ora la chiave viene impostata come `Bearer <key>` in `SESSION.headers` prima di ogni check email. Aggiunto anche un guard che rifiuta `--email` senza chiave con messaggio esplicito.

## Note

- La chiave API (`--api-key`) è obbligatoria per il check email dal 2024 — viene inviata come header `Authorization: Bearer <key>`
- Il check password è gratuito e non richiede autenticazione
- Usa un `requests.Session` condiviso per riutilizzare la connessione TCP
