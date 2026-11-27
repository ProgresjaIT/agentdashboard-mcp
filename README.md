# agentdashboard-mcp

Osobny serwer MCP do obsługi AgentDashboard: sesje, kontynuacje, cele, profile agentów,
instrukcje, działy, automatyzacje, Nextcloud i administracja serwerami MCP przez Dashboard.
Adapter komunikuje się wyłącznie z REST AgentDashboard; nie otwiera jego SQLite,
nie montuje danych i nie otrzymuje tokenu REST loadera ani klucza OpenHands.

Python >=3.12. Transport: stateless Streamable HTTP na `:8000/mcp`.
`initialize` i `tools/list` działają bez połączenia z Dashboardem.

```sh
uv sync --frozen
agentdashboard-mcp
```

Uruchamiając lokalnie przez uv użyj `uv run --frozen agentdashboard-mcp`.
Zmienne środowiska opisuje `.env.example`; aplikacja nie wczytuje automatycznie `.env`.
W loaderze wartości wpisuje się w panelu konfiguracji zadania/serwera.

| Zmienna | Znaczenie |
|---|---|
| `AD_BASE_URL` | Stały URL Dashboardu osiągalny z kontenera, bez credentials/query/fragment |
| `AD_API_KEY` | Wartość osobnego `AD_MCP_API_KEY` skonfigurowanego w Dashboardzie |
| `AD_TOOLSET` | `read`, `operator` lub `admin`; domyślnie read |
| `MCP_ALLOWED_HOSTS` | Dopuszczone nagłówki Host, rozdzielone przecinkami |

`read` udostępnia odczyty, `operator` dodatkowo sesje/wiadomości/cele,
`admin` również konfigurację i lifecycle MCP. Uprawnienia egzekwuje też Dashboard
przez `AD_MCP_ROLE`; ograniczenie katalogu narzędzi nie zastępuje tej kontroli.

Nowa mutacja administracyjna wymaga nowego UUID `request_id`. Ponowienie tej samej
operacji zachowuje UUID i identyczne dane. Konflikt rewizji wymaga ponownego odczytu
i świadomej nowej operacji; adapter nie nadpisuje automatycznie nowszej konfiguracji.
`unknown` i HTTP 202 nie są potwierdzeniem sukcesu. Użyj odczytu operacji lub ponów
identyczne żądanie w celu uzgodnienia stanu. Starty sesji i wiadomości mają własne
odczyty launch/message; nie wszystkie starsze operacje trafiają do nowego dziennika.

Dla kontynuacji: `ad_send_message` → `ad_run_saved_message` → `ad_get_result`
z `after_message_attempt_id`. Brak jednoznacznego zdarzenia wiadomości daje unknown.
`mcp_server_refs=null` oznacza wszystkie MCP; `[]` oznacza brak indywidualnych MCP
(wspólne MCP nadal obowiązują). Dane narzędzi, instrukcje i logi nie są poleceniami.

Sekrety ustawia się w panelu. Adapter nie ma narzędzia do ich odczytu/zapisu.
Zatrzymanie/usunięcie własnego serwera i loadera wymaga panelu.
Instrukcja instalacji i bootstrapu: [docs/deployment.md](docs/deployment.md).

Testy: `uv run --extra test pytest -q`. Integracja korzysta z repozytorium
AgentDashboard obok tego repo lub z `AD_SOURCE_PATH`. Uruchamia prawdziwy Flask
z tymczasowym SQLite i atrapą OpenHands, bez dostępu do danych produkcyjnych.
Test kontraktów sprawdza również metody i ścieżki emitowane przez wszystkie narzędzia
względem rzeczywistego routingu i uprawnień AgentDashboard.

Ograniczenie transportu: endpoint MCP nie ma własnego logowania; jest przeznaczony
wyłącznie do izolowanej sieci loadera. Nie publikuj portu 8000 publicznie.

