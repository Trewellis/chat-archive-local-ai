# 📁 Chat Archive & Local AI Environment

Detta projekt dokumenterar min resa med att sätta upp en helt lokal, privat och gratis AI-miljö, samt hur jag strukturerar och söker i mina historiska chattdata. Syftet är att lägga en stabil grund för framtida projekt inom **Agentic AI** och avancerade språkmodeller (LLM).

## 💻 Min Hårdvara
* **CPU:** Intel Core i9-10900K
* **GPU:** NVIDIA GeForce RTX 2070 (8GB VRAM)
* **OS:** Windows 10/11

---

## 📂 Projektstruktur & Chatt-hantering

Projektet är uppbyggt för att isolera och indexera råa chattloggar i en lokal databas för snabb sökning:

```text
chat_archive/
├── database/          # Lokal databas för indexerad chattdata
├── processed_chats/   # Formaterade och rensade chattfiler
├── raw_chats/         # Råa textfiler och loggar från AI-konversationer
├── scripts/           # Python-skript för sökning och bearbetning
│   ├── chat_processor.py
│   └── search_engine.py
└── README.md          # Denna dokumentation
```

### 🚀 Så här använder du chattsökningen:
1. Lägg dina råa chattfiler i mappen `raw_chats/`.
2. Aktivera den virtuella miljön i terminalen: `.\.venv\Scripts\Activate.ps1`
3. Kör processorn för att indexera datan: `py .\scripts\chat_processor.py`
4. Sök i dina tidigare konversationer via: `py .\scripts\search_engine.py --query "sökord"`

---

## 🛠️ Felsökningsregister & Systemarkitektur (Mina Lärdomar)

Under uppsättningen av Ollama, Open WebUI och Git stötte jag på flera klassiska Windows- och nätverkshinder. Här är hur jag analyserade och löste dem:

### ❌ Problem 1: SSL/TLS-anslutningen stängdes (GlobalConnect SafeSurf)
* **Orsak:** Internetleverantörens säkerhetsfilter blockerade direktnedladdningen från Ollamas hemsida och flaggade den som osäker.
* **Lösning:** Jag gick runt webbläsaren och använde Microsofts betrodda pakethanterare `winget install Ollama.Ollama`. Eftersom trafiken validerades via Microsofts egna servrar släpptes nedladdningen igenom direkt.

### ❌ Problem 2: PowerShell script execution disabled (`UnauthorizedAccess`)
* **Orsak:** Windows inbyggda säkerhetspolicy blockerade aktiveringen av den virtuella miljöns skript (`Activate.ps1`).
* **Lösning:** Tillät tillfälligt skript exklusivt för den aktuella terminalsessionen med kommandot:
  `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process`

### ❌ Problem 3: Git-trassel och dolda historikkrockar
* **Orsak:** När filer flyttades grafiskt mellan undermappar och en global paraplymapp hamnade Gits interna index i osynk. Det gjorde att filer "saknades" och att uppladdningar till GitHub blev röriga.
* **Lösning:** Jag rensade bort Gits lokala dolda minne (`.git`-mappen) för att nollställa spårningen, isolerade projektet i sin helt egna rotmapp, och genomförde en ren dra-och-släpp-uppladdning direkt via GitHubs webbgränssnitt för att säkerställa en perfekt struktur.

---

## 🔒 Säkerhet & SecAI-insikter
* **Isolering av miljöer:** Genom att köra en lokal `.venv` och en strikt `.gitignore` förhindras känsliga paket och dolda systemfiler från att laddas upp publikt.
* **Nyckelskydd:** Alla lokala testfiler (t.ex. `openai_test.py` och `.webui_secret_key`) har exkluderats från versionshanteringen för att förhindra att privata API-nycklar läcker ut på internet.
* **Brandväggskonfiguration:** Open WebUI har konfigurerats till att enbart tillåta nätverkstrafik på **Privata nätverk**, vilket säkrar att all LLM-kommunikation stannar lokalt på IP `127.0.0.1` och inte exponeras offentligt.
