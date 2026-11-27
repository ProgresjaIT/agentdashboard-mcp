# Instalacja przez mcp_loader

1. Wdróż zmiany AgentDashboard i mcp_loader. Wykonaj kopię bazy przed migracją.
   Obie usługi pracują jako pojedynczy proces z wątkami; wiele niezależnych procesów
   na tej samej bazie nie jest obsługiwane przez mechanizm odzyskiwania.
2. W konfiguracji Dashboardu ustaw odrębny, losowy `AD_MCP_API_KEY`,
   `AD_MCP_ROLE=admin` i `AD_MCP_SERVER_NAME=agentdashboard`.
   Nie używaj tej samej wartości co `AD_API_KEY`. Zrestartuj Dashboard.
3. Udostępnij repozytorium loaderowi przez GitHub. Loader nie instaluje z lokalnej
   ścieżki Windows. Pliki robocze muszą najpierw znaleźć się w wskazanym commicie;
   przygotowanie kodu nie publikuje repozytorium ani nie wykonuje push.
4. Wywołaj istniejące `mcp_vet`, następnie `mcp_prepare` z parametrami z
   `install.example.json`; zastąp placeholder URL i przypnij rzeczywisty SHA.
5. Pierwszy bootstrap zatwierdź w panelu. Wpisz tam `AD_BASE_URL`, `AD_API_KEY`,
   `AD_TOOLSET=admin` i `MCP_ALLOWED_HOSTS`. `AD_API_KEY` jest wartością
   `AD_MCP_API_KEY` z Dashboardu. Nigdy nie wklejaj go do rozmowy.
6. Wybierz dedykowany profil administratora. Profile z `mcp_server_refs=null`
   otrzymują wszystkie MCP, także administracyjne; sprawdź ich zakres przed instalacją.
7. Poczekaj na `ready`, sprawdź `initialize`, `tools/list`, `ad_capabilities`, odczyt
   działów, następnie utworzenie testowego działu i odczyt jego operacji/audytu.
   Ponów ten sam UUID: ID działu nie może się zmienić. Usuń dział z jego rewizją.

## Sieć i kontener

`AD_BASE_URL` musi działać z sieci kontenera. `127.0.0.1` kontenera nie jest hostem
Dashboardu. Preferuj istniejący adres HTTPS Dashboardu. Jeśli używasz adresu DNS
usługi w prywatnej sieci, zapewnij routing i dopasuj certyfikat do tego adresu.
Nie montuj katalogu Dashboardu, SQLite ani socketa Dockera do adaptera.

Loader używa szablonu `python-uv`, natywnego HTTP i polecenia
`["agentdashboard-mcp"]`. Kontener nasłuchuje na 8000; loader zarządza siecią,
użytkownikiem UID 10010, read-only rootfs i limitem pamięci. Weryfikacja kontenerowa
musi potwierdzić te ustawienia na hoście z Dockerem; same testy Python ich nie dowodzą.

## Awaria i aktualizacja

Po utracie odpowiedzi zachowaj request_id. Odczyt dziennika pokazuje stan;
identyczne ponowienie mutacji profilu uzgadnia zapis przez odczyt upstream.
Przy unknown restartu serwera nie wykonuj automatycznie nowego restartu.
Usuwanie serwera zapisuje etapy i pozwala wznowić ten sam request_id.
Po restarcie Dashboardu niedokończone pending stają się unknown przed pierwszym
żądaniem HTTP; import aplikacji przez osobny scheduler nie uruchamia odzyskiwania.
Loader odzyskuje pending podczas uruchamiania API. Gdy loader potwierdzi brak wpisu
operacji, identyczne żądanie z tym samym UUID może zostać bezpiecznie wysłane ponownie.

Aktualizację własnego adaptera wykonaj z panelu lub osobnego MCP loadera.
Nie dodawaj go do wspólnych MCP bez świadomej decyzji. Rollback wykonuj mechanizmem
poprzedniego obrazu loadera; cofnięcie kodu nie cofa automatycznie migracji baz.
Przywrócenie bazy wymaga zatrzymania usługi i zgodnej kopii sprzed aktualizacji.

