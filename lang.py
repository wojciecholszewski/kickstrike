"""All translatable strings for KickStrike."""

STRINGS: dict[str, dict[str, str]] = {}

# Helper to define a string in all languages at once
def _s(key: str, pl: str, en: str, es: str, de: str):
    STRINGS[key] = {"pl": pl, "en": en, "es": es, "de": de}


# Current language (set at startup)
_current_lang = "en"  # English is the default


def set_lang(lang: str):
    global _current_lang
    _current_lang = lang


def t(key: str) -> str:
    """Get translated string for current language."""
    return STRINGS.get(key, {}).get(_current_lang, key)


# ── Language selection ───────────────────────────────────────────────

_s("lang_prompt", "Choose language:", "Choose language:",
   "Choose language:", "Choose language:")

# ── Intro / title screen ────────────────────────────────────────────

_s("intro_subtitle", "Kickstarter Entrepreneur Simulator", "Kickstarter Entrepreneur Simulator",
   "Simulador de Emprendedor Kickstarter", "Kickstarter-Unternehmer-Simulator")
_s("intro_data", "Dane: 330K+ prawdziwych projektów", "Data: 330K+ real projects",
   "Datos: 330K+ proyectos reales", "Daten: 330K+ echte Projekte")
_s("intro_line1", "Jesteś młodym przedsiębiorcą.", "You are a young entrepreneur.",
   "Eres un joven emprendedor.", "Du bist ein junger Unternehmer.")
_s("intro_line2", "Wybieraj projekty do wystawienia na Kickstarterze.",
   "Choose projects to launch on Kickstarter.",
   "Elige proyectos para lanzar en Kickstarter.",
   "Wähle Projekte für Kickstarter aus.")
_s("intro_line3", "Pomnóż swój kapitał — albo zbankrutuj.",
   "Multiply your capital — or go bankrupt.",
   "Multiplica tu capital — o ve a la bancarrota.",
   "Vermehre dein Kapital — oder geh pleite.")
_s("intro_help_hint", "Wciśnij H w trakcie gry by zobaczyć pełną pomoc.",
   "Press H during the game to see full help.",
   "Pulsa H durante el juego para ver la ayuda.",
   "Drücke H im Spiel für die vollständige Hilfe.")
_s("loaded_projects", "Załadowano {n} projektów.", "Loaded {n} projects.",
   "Cargados {n} proyectos.", "{n} Projekte geladen.")

# ── Round setup menus ────────────────────────────────────────────────

_s("choose_rounds", "Ile rund chcesz grać?", "How many rounds?",
   "¿Cuántas rondas?", "Wie viele Runden?")
_s("rounds_10", "10 rund  — szybka gra", "10 rounds — quick game",
   "10 rondas — partida rápida", "10 Runden — schnelles Spiel")
_s("rounds_20", "20 rund  — standardowa", "20 rounds — standard",
   "20 rondas — estándar", "20 Runden — Standard")
_s("rounds_50", "50 rund  — maraton", "50 rounds — marathon",
   "50 rondas — maratón", "50 Runden — Marathon")
_s("choose_prompt", "Wybierz (1/2/3): ", "Choose (1/2/3): ",
   "Elige (1/2/3): ", "Wähle (1/2/3): ")
_s("invalid_123", "Wpisz 1, 2 lub 3.", "Enter 1, 2 or 3.",
   "Escribe 1, 2 o 3.", "Gib 1, 2 oder 3 ein.")

_s("choose_difficulty", "Kapitał startowy:", "Starting capital:",
   "Capital inicial:", "Startkapital:")
_s("diff_hard", "$500    — trudny", "$500    — hard",
   "$500    — difícil", "$500    — schwer")
_s("diff_normal", "$1,000  — normalny", "$1,000  — normal",
   "$1,000  — normal", "$1,000  — normal")
_s("diff_easy", "$5,000  — łatwy", "$5,000  — easy",
   "$5,000  — fácil", "$5,000  — leicht")

# ── Round header ─────────────────────────────────────────────────────

_s("round_label", "RUNDA", "ROUND", "RONDA", "RUNDE")
_s("wallet_label", "Portfel", "Wallet", "Cartera", "Geld")
_s("hot_trending", "Trending: {cat} (+25% zysku)", "Trending: {cat} (+25% profit)",
   "Trending: {cat} (+25% ganancia)", "Trending: {cat} (+25% Gewinn)")
_s("active_projects", "Aktywne projekty: {n} — {info}",
   "Active projects: {n} — {info}", "Proyectos activos: {n} — {info}",
   "Aktive Projekte: {n} — {info}")

# ── Project display ──────────────────────────────────────────────────

_s("project_ideas", "Pomysły na projekty:", "Project ideas:",
   "Ideas de proyectos:", "Projektideen:")
_s("goal_label", "Cel", "Goal", "Meta", "Ziel")
_s("campaign_label", "Kampania", "Campaign", "Campaña", "Kampagne")
_s("days", "dni", "days", "días", "Tage")
_s("your_cost", "Twój koszt", "Your cost", "Tu coste", "Deine Kosten")
_s("of_goal", "celu", "of goal", "de la meta", "des Ziels")

# ── Actions ──────────────────────────────────────────────────────────

_s("input_prompt", "Twój ruch: ", "Your move: ", "Tu turno: ", "Dein Zug: ")
_s("input_hint", "Wpisz np. A, B 15, A 10, B 20 — lub H by zobaczyć pomoc",
   "Type e.g. A, B 15, A 10, B 20 — or H for help",
   "Escribe p.ej. A, B 15, A 10, B 20 — o H para ayuda",
   "Tippe z.B. A, B 15, A 10, B 20 — oder H für Hilfe")

# ── Errors ───────────────────────────────────────────────────────────

_s("cant_afford", "Nie stać cię! Potrzebujesz {need}, masz {have}",
   "Can't afford! Need {need}, have {have}",
   "¡No puedes! Necesitas {need}, tienes {have}",
   "Zu teuer! Brauchst {need}, hast {have}")
_s("too_expensive", "Za drogo! Łączny koszt: {cost}, masz: {have}",
   "Too expensive! Total: {cost}, have: {have}",
   "¡Muy caro! Total: {cost}, tienes: {have}",
   "Zu teuer! Gesamt: {cost}, hast: {have}")
_s("duplicate_project", "Nie możesz wybrać tego samego projektu dwa razy!",
   "Can't pick the same project twice!",
   "¡No puedes elegir el mismo proyecto dos veces!",
   "Du kannst dasselbe Projekt nicht zweimal wählen!")

# ── Launch feedback ──────────────────────────────────────────────────

_s("launched", "Uruchomiono \"{name}\"!", "Launched \"{name}\"!",
   "¡Lanzado \"{name}\"!", "\"{name}\" gestartet!")
_s("invested", "Zainwestowano: {amount} ({pct}% celu)",
   "Invested: {amount} ({pct}% of goal)",
   "Invertido: {amount} ({pct}% de la meta)",
   "Investiert: {amount} ({pct}% des Ziels)")
_s("result_in", "Wynik za: {n} {unit}", "Result in: {n} {unit}",
   "Resultado en: {n} {unit}", "Ergebnis in: {n} {unit}")
_s("round_one", "rundę", "round", "ronda", "Runde")
_s("rounds_many", "rundy", "rounds", "rondas", "Runden")

# ── No funds ─────────────────────────────────────────────────────────

_s("no_funds", "Brak środków — czekasz na wyniki aktywnych projektów...",
   "No funds — waiting for active project results...",
   "Sin fondos — esperando resultados de proyectos activos...",
   "Kein Geld — warte auf aktive Projektergebnisse...")
_s("no_projects", "Brak projektów w tej rundzie. Pominięto.",
   "No projects this round. Skipped.",
   "Sin proyectos esta ronda. Saltada.",
   "Keine Projekte diese Runde. Übersprungen.")

# ── Event display ────────────────────────────────────────────────────

_s("event_wallet_plus", "+{pct}% portfela", "+{pct}% wallet",
   "+{pct}% cartera", "+{pct}% Geld")
_s("event_wallet_minus", "-{pct}% portfela", "-{pct}% wallet",
   "-{pct}% cartera", "-{pct}% Geld")
_s("event_active_bonus", "Aktywne projekty: zysk ×{val}",
   "Active projects: profit ×{val}",
   "Proyectos activos: ganancia ×{val}",
   "Aktive Projekte: Gewinn ×{val}")
_s("event_active_penalty", "Aktywne projekty: zysk ×{val}",
   "Active projects: profit ×{val}",
   "Proyectos activos: ganancia ×{val}",
   "Aktive Projekte: Gewinn ×{val}")
_s("event_no_effect", "(brak efektu mechanicznego)",
   "(no mechanical effect)", "(sin efecto mecánico)", "(kein mechanischer Effekt)")

# ── Results ──────────────────────────────────────────────────────────

_s("results_header", "WYNIKI TWOICH PROJEKTÓW:", "YOUR PROJECT RESULTS:",
   "RESULTADOS DE TUS PROYECTOS:", "DEINE PROJEKTERGEBNISSE:")
_s("collected", "Zebrano", "Raised", "Recaudado", "Gesammelt")
_s("your_investment", "Twoja inwestycja", "Your investment",
   "Tu inversión", "Deine Investition")
_s("profit_label", "Zysk", "Profit", "Ganancia", "Gewinn")
_s("loss_label", "Strata", "Loss", "Pérdida", "Verlust")
_s("instead_of", "zamiast", "instead of", "en vez de", "statt")
_s("press_enter", "Naciśnij Enter by kontynuować...",
   "Press Enter to continue...",
   "Pulsa Enter para continuar...",
   "Drücke Enter zum Fortfahren...")

# ── Game over ────────────────────────────────────────────────────────

_s("game_over", "GAME OVER", "GAME OVER", "FIN DEL JUEGO", "SPIELENDE")
_s("go_start", "Start", "Start", "Inicio", "Start")
_s("go_end", "Koniec", "End", "Fin", "Ende")
_s("go_projects", "Projekty: {n} uruchomionych", "Projects: {n} launched",
   "Proyectos: {n} lanzados", "Projekte: {n} gestartet")
_s("go_success", "Sukces", "Success", "Éxito", "Erfolg")
_s("go_failed", "Failed", "Failed", "Fracasos", "Gescheitert")
_s("go_skipped", "Pominięte: {n} rund", "Skipped: {n} rounds",
   "Saltadas: {n} rondas", "Übersprungen: {n} Runden")
_s("go_twists", "Twisty", "Twists", "Giros", "Wendungen")
_s("go_events", "Wydarzenia", "Events", "Eventos", "Ereignisse")
_s("go_best", "Najlepszy", "Best", "Mejor", "Bester")
_s("go_worst", "Najgorszy", "Worst", "Peor", "Schlechtester")
_s("go_rank", "RANGA", "RANK", "RANGO", "RANG")
_s("end_resolving", "Koniec gry — rozliczanie aktywnych projektów...",
   "Game over — resolving active projects...",
   "Fin del juego — resolviendo proyectos activos...",
   "Spielende — aktive Projekte werden abgerechnet...")
_s("press_enter_back", "Naciśnij Enter by wrócić do gry...",
   "Press Enter to return to the game...",
   "Pulsa Enter para volver al juego...",
   "Drücke Enter um zum Spiel zurückzukehren...")

# ── Help screen ──────────────────────────────────────────────────────

_s("help_title", "KICKSTRIKE — ZASADY GRY", "KICKSTRIKE — GAME RULES",
   "KICKSTRIKE — REGLAS DEL JUEGO", "KICKSTRIKE — SPIELREGELN")
_s("help_goal", "CEL:", "GOAL:", "OBJETIVO:", "ZIEL:")
_s("help_goal_text",
   "Pomnóż swój kapitał wybierając projekty\n  do wystawienia na Kickstarterze.",
   "Multiply your capital by choosing projects\n  to launch on Kickstarter.",
   "Multiplica tu capital eligiendo proyectos\n  para lanzar en Kickstarter.",
   "Vermehre dein Kapital durch die Auswahl von\n  Projekten für Kickstarter.")
_s("help_launch", "URUCHAMIANIE PROJEKTÓW:", "LAUNCHING PROJECTS:",
   "LANZAR PROYECTOS:", "PROJEKTE STARTEN:")
_s("help_launch_text",
   """    A           → uruchom projekt A (domyślnie 20% celu)
    A 10        → uruchom projekt A, zainwestuj 10% celu
    B 30        → uruchom projekt B, zainwestuj 30% celu
    A 15, B 10  → uruchom oba projekty naraz""",
   """    A           → launch project A (default 20% of goal)
    A 10        → launch project A, invest 10% of goal
    B 30        → launch project B, invest 30% of goal
    A 15, B 10  → launch both projects at once""",
   """    A           → lanzar proyecto A (por defecto 20% de la meta)
    A 10        → lanzar proyecto A, invertir 10% de la meta
    B 30        → lanzar proyecto B, invertir 30% de la meta
    A 15, B 10  → lanzar ambos proyectos a la vez""",
   """    A           → Projekt A starten (Standard 20% des Ziels)
    A 10        → Projekt A starten, 10% des Ziels investieren
    B 30        → Projekt B starten, 30% des Ziels investieren
    A 15, B 10  → beide Projekte gleichzeitig starten""")
_s("help_invest", "INWESTYCJA (10-30% celu projektu):", "INVESTMENT (10-30% of project goal):",
   "INVERSIÓN (10-30% de la meta):", "INVESTITION (10-30% des Projektziels):")
_s("help_invest_text",
   """    Płacisz X% celu jako koszt przygotowania kampanii.
    • 10% = niskie ryzyko, mnożnik zysku 0.5x
    • 20% = standard, mnożnik zysku 1x
    • 30% = agresywnie, mnożnik zysku 1.5x""",
   """    You pay X% of the goal as campaign preparation cost.
    • 10% = low risk, profit multiplier 0.5x
    • 20% = standard, profit multiplier 1x
    • 30% = aggressive, profit multiplier 1.5x""",
   """    Pagas X% de la meta como coste de preparación.
    • 10% = bajo riesgo, multiplicador 0.5x
    • 20% = estándar, multiplicador 1x
    • 30% = agresivo, multiplicador 1.5x""",
   """    Du zahlst X% des Ziels als Vorbereitungskosten.
    • 10% = geringes Risiko, Gewinnmultiplikator 0.5x
    • 20% = Standard, Gewinnmultiplikator 1x
    • 30% = aggressiv, Gewinnmultiplikator 1.5x""")
_s("help_results", "WYNIKI:", "RESULTS:", "RESULTADOS:", "ERGEBNISSE:")
_s("help_results_text",
   """    Dowiadujesz się po 1-3 rundach (zależy od kampanii).
    • SUKCES: zwrot inwestycji + (nadwyżka - 8% prowizji KS) × mnożnik
    • FAIL: tracisz całą inwestycję
    • Uwaga: nie każda runda ma projekt, który się uda!""",
   """    Results come in after 1-3 rounds (depends on campaign).
    • SUCCESS: investment returned + (surplus - 8% KS fee) × multiplier
    • FAIL: you lose the entire investment
    • Note: not every round has a winning project!""",
   """    Los resultados llegan tras 1-3 rondas (según la campaña).
    • ÉXITO: inversión devuelta + (excedente - 8% comisión KS) × multiplicador
    • FRACASO: pierdes toda la inversión
    • ¡Ojo: no todas las rondas tienen un proyecto exitoso!""",
   """    Ergebnisse kommen nach 1-3 Runden (je nach Kampagne).
    • ERFOLG: Investition zurück + (Überschuss - 8% KS-Gebühr) × Multiplikator
    • FEHLSCHLAG: du verlierst die gesamte Investition
    • Achtung: nicht jede Runde hat ein erfolgreiches Projekt!""")
_s("help_example", "Przykład (cel $5,000, zebrano $15,000, invest 20%):",
   "Example (goal $5,000, raised $15,000, invest 20%):",
   "Ejemplo (meta $5,000, recaudado $15,000, inversión 20%):",
   "Beispiel (Ziel $5.000, gesammelt $15.000, Investition 20%):")
_s("help_events", "LOSOWE WYDARZENIA:", "RANDOM EVENTS:", "EVENTOS ALEATORIOS:", "ZUFALLSEREIGNISSE:")
_s("help_events_text",
   """    Między rundami mogą pojawić się niespodzianki:
    • Pozytywne: bonus do zysku, premia do portfela
    • Negatywne: kary, straty, problemy
    Wpływają na aktywne projekty lub portfel.""",
   """    Surprises may appear between rounds:
    • Positive: profit bonus, wallet bonus
    • Negative: penalties, losses, problems
    They affect active projects or your wallet.""",
   """    Pueden aparecer sorpresas entre rondas:
    • Positivas: bonus de ganancia, bonus de cartera
    • Negativas: penalizaciones, pérdidas, problemas
    Afectan a proyectos activos o tu cartera.""",
   """    Zwischen den Runden können Überraschungen auftreten:
    • Positiv: Gewinnbonus, Geldbonus
    • Negativ: Strafen, Verluste, Probleme
    Sie betreffen aktive Projekte oder dein Geld.""")
_s("help_hot", "HOT CATEGORY:", "HOT CATEGORY:", "CATEGORÍA CALIENTE:", "HOT-KATEGORIE:")
_s("help_hot_text",
   """    Jedna kategoria jest \"na topie\" — projekty z niej
    dają +25% zysku. Trend zmienia się co 5 rund.""",
   """    One category is \"hot\" — projects in it
    give +25% profit. Trend changes every 5 rounds.""",
   """    Una categoría está \"de moda\" — los proyectos
    dan +25% ganancia. Cambia cada 5 rondas.""",
   """    Eine Kategorie ist \"angesagt\" — Projekte daraus
    geben +25% Gewinn. Trend wechselt alle 5 Runden.""")
_s("help_twists", "TWISTY PRZY ROZLICZENIU:", "RESOLUTION TWISTS:", "GIROS AL RESOLVER:", "WENDUNGEN BEI ABRECHNUNG:")
_s("help_twists_text",
   """    ~25% szans na twist modyfikujący wynik:
    • 📱 Viral TikTok (zysk ×1.5)
    • 🤝 Donor Match (zysk ×2.0)
    • 🏭 Problemy z produkcją (zysk ×0.5)
    • 💸 Partial Refund (fail → odzyskasz 30%)""",
   """    ~25% chance of a twist modifying the result:
    • 📱 Viral TikTok (profit ×1.5)
    • 🤝 Donor Match (profit ×2.0)
    • 🏭 Production Problems (profit ×0.5)
    • 💸 Partial Refund (fail → recover 30%)""",
   """    ~25% de probabilidad de un giro que modifica el resultado:
    • 📱 Viral TikTok (ganancia ×1.5)
    • 🤝 Donor Match (ganancia ×2.0)
    • 🏭 Problemas de producción (ganancia ×0.5)
    • 💸 Reembolso parcial (fracaso → recuperas 30%)""",
   """    ~25% Chance auf eine Wendung, die das Ergebnis ändert:
    • 📱 Viral TikTok (Gewinn ×1.5)
    • 🤝 Donor Match (Gewinn ×2.0)
    • 🏭 Produktionsprobleme (Gewinn ×0.5)
    • 💸 Teilerstattung (Fehlschlag → 30% zurück)""")
_s("help_other", "INNE AKCJE:", "OTHER ACTIONS:", "OTRAS ACCIONES:", "WEITERE AKTIONEN:")
_s("help_other_text",
   """    S        → skip rundy
    Q        → wyjdź z gry""",
   """    S        → skip round
    Q        → quit game""",
   """    S        → saltar ronda
    Q        → salir del juego""",
   """    S        → Runde überspringen
    Q        → Spiel beenden""")

# ── Events & twists (name + description per language) ────────────────

EVENTS_I18N = {
    "pl": {
        "Artykuł w TechCrunch": ("Artykuł w TechCrunch", "TechCrunch napisał o Tobie!"),
        "Strona główna KS": ("Strona główna KS", "Twój projekt trafił na stronę główną Kickstartera!"),
        "Anioł biznesu": ("Anioł biznesu", "Anioł biznesu zainwestował w Ciebie!"),
        "Wygrana w konkursie": ("Wygrana w konkursie", "Wygrałeś konkurs dla startupów!"),
        "Darmowy marketing": ("Darmowy marketing", "Influencer promuje Twój projekt za darmo!"),
        "Zepsuty laptop": ("Zepsuty laptop", "Twój laptop padł — musisz kupić nowy."),
        "Prowizja KS": ("Prowizja KS", "Kickstarter podnosi prowizję w tym kwartale."),
        "Konkurent": ("Konkurent", "Konkurent wypuścił podobny produkt!"),
        "Problemy z dostawcą": ("Problemy z dostawcą", "Twój dostawca podniósł ceny."),
        "Podatki": ("Podatki", "Urząd skarbowy chce swoją działkę."),
        "Insider Tip": ("Insider Tip", "Ktoś szepnął ci coś o rynku..."),
    },
    "en": {
        "Artykuł w TechCrunch": ("TechCrunch Article", "TechCrunch wrote about you!"),
        "Strona główna KS": ("KS Front Page", "Your project hit the Kickstarter front page!"),
        "Anioł biznesu": ("Angel Investor", "An angel investor backed you!"),
        "Wygrana w konkursie": ("Startup Contest Win", "You won a startup contest!"),
        "Darmowy marketing": ("Free Marketing", "An influencer promoted your project for free!"),
        "Zepsuty laptop": ("Broken Laptop", "Your laptop died — time to buy a new one."),
        "Prowizja KS": ("KS Fee Hike", "Kickstarter raised their fees this quarter."),
        "Konkurent": ("Competitor", "A competitor launched a similar product!"),
        "Problemy z dostawcą": ("Supplier Issues", "Your supplier raised their prices."),
        "Podatki": ("Taxes", "The tax office wants their cut."),
        "Insider Tip": ("Insider Tip", "Someone whispered something about the market..."),
    },
    "es": {
        "Artykuł w TechCrunch": ("Artículo en TechCrunch", "¡TechCrunch escribió sobre ti!"),
        "Strona główna KS": ("Portada de KS", "¡Tu proyecto llegó a la portada de Kickstarter!"),
        "Anioł biznesu": ("Inversor Ángel", "¡Un inversor ángel apostó por ti!"),
        "Wygrana w konkursie": ("Concurso Ganado", "¡Ganaste un concurso de startups!"),
        "Darmowy marketing": ("Marketing Gratis", "¡Un influencer promocionó tu proyecto gratis!"),
        "Zepsuty laptop": ("Portátil Roto", "Tu portátil murió — toca comprar uno nuevo."),
        "Prowizja KS": ("Subida de Comisión", "Kickstarter subió su comisión este trimestre."),
        "Konkurent": ("Competidor", "¡Un competidor lanzó un producto similar!"),
        "Problemy z dostawcą": ("Problemas con Proveedor", "Tu proveedor subió los precios."),
        "Podatki": ("Impuestos", "Hacienda quiere su parte."),
        "Insider Tip": ("Información Privilegiada", "Alguien te susurró algo sobre el mercado..."),
    },
    "de": {
        "Artykuł w TechCrunch": ("TechCrunch-Artikel", "TechCrunch hat über dich geschrieben!"),
        "Strona główna KS": ("KS-Startseite", "Dein Projekt ist auf der Kickstarter-Startseite!"),
        "Anioł biznesu": ("Business Angel", "Ein Business Angel hat in dich investiert!"),
        "Wygrana w konkursie": ("Startup-Wettbewerb", "Du hast einen Startup-Wettbewerb gewonnen!"),
        "Darmowy marketing": ("Gratis-Marketing", "Ein Influencer bewirbt dein Projekt kostenlos!"),
        "Zepsuty laptop": ("Kaputter Laptop", "Dein Laptop ist kaputt — du musst einen neuen kaufen."),
        "Prowizja KS": ("KS-Gebührenerhöhung", "Kickstarter erhöht die Gebühren in diesem Quartal."),
        "Konkurent": ("Konkurrent", "Ein Konkurrent hat ein ähnliches Produkt gestartet!"),
        "Problemy z dostawcą": ("Lieferantenprobleme", "Dein Lieferant hat die Preise erhöht."),
        "Podatki": ("Steuern", "Das Finanzamt will seinen Anteil."),
        "Insider Tip": ("Insider-Tipp", "Jemand hat dir etwas über den Markt geflüstert..."),
    },
}

TWISTS_I18N = {
    "pl": {
        "Viral TikTok": ("Viral TikTok", "Twój projekt stał się viralem na TikToku!"),
        "Donor Match": ("Donor Match", "Hojny sponsor podwoił nadwyżkę!"),
        "Media Buzz": ("Media Buzz", "Prasa rozpisuje się o Twoim projekcie!"),
        "Celebrity Endorsement": ("Celebrity Endorsement", "Celebryta polecił Twój projekt!"),
        "Problemy z produkcją": ("Problemy z produkcją", "Koszty produkcji wyższe niż planowano."),
        "Opóźnienie w dostawie": ("Opóźnienie w dostawie", "Opóźnienia w łańcuchu dostaw zjadły część zysku."),
        "Zwroty od backerów": ("Zwroty od backerów", "Część backerów zażądała zwrotu."),
        "Partial Refund": ("Częściowy zwrot", "Udało ci się odzyskać część kosztów."),
        "Salvage Deal": ("Sprzedaż prototypu", "Sprzedałeś prototyp innemu startupowi."),
    },
    "en": {
        "Viral TikTok": ("Viral TikTok", "Your project went viral on TikTok!"),
        "Donor Match": ("Donor Match", "A generous sponsor doubled the surplus!"),
        "Media Buzz": ("Media Buzz", "The press is buzzing about your project!"),
        "Celebrity Endorsement": ("Celebrity Endorsement", "A celebrity endorsed your project!"),
        "Problemy z produkcją": ("Production Problems", "Production costs higher than planned."),
        "Opóźnienie w dostawie": ("Delivery Delay", "Supply chain delays ate into your profit."),
        "Zwroty od backerów": ("Backer Refunds", "Some backers demanded refunds."),
        "Partial Refund": ("Partial Refund", "You managed to recover some costs."),
        "Salvage Deal": ("Salvage Deal", "You sold the prototype to another startup."),
    },
    "es": {
        "Viral TikTok": ("Viral en TikTok", "¡Tu proyecto se hizo viral en TikTok!"),
        "Donor Match": ("Donante Generoso", "¡Un patrocinador generoso duplicó el excedente!"),
        "Media Buzz": ("Eco Mediático", "¡La prensa habla de tu proyecto!"),
        "Celebrity Endorsement": ("Apoyo de Celebridad", "¡Una celebridad recomendó tu proyecto!"),
        "Problemy z produkcją": ("Problemas de Producción", "Costes de producción más altos de lo previsto."),
        "Opóźnienie w dostawie": ("Retraso en Entrega", "Retrasos en la cadena de suministro redujeron tu ganancia."),
        "Zwroty od backerów": ("Devoluciones", "Algunos mecenas pidieron devoluciones."),
        "Partial Refund": ("Reembolso Parcial", "Lograste recuperar parte de los costes."),
        "Salvage Deal": ("Venta de Prototipo", "Vendiste el prototipo a otra startup."),
    },
    "de": {
        "Viral TikTok": ("Viral auf TikTok", "Dein Projekt ging auf TikTok viral!"),
        "Donor Match": ("Spender-Match", "Ein großzügiger Sponsor verdoppelte den Überschuss!"),
        "Media Buzz": ("Medienrummel", "Die Presse berichtet über dein Projekt!"),
        "Celebrity Endorsement": ("Promi-Empfehlung", "Ein Promi hat dein Projekt empfohlen!"),
        "Problemy z produkcją": ("Produktionsprobleme", "Produktionskosten höher als geplant."),
        "Opóźnienie w dostawie": ("Lieferverzögerung", "Lieferkettenverzögerungen fraßen den Gewinn."),
        "Zwroty od backerów": ("Backer-Rückgaben", "Einige Backer verlangten Rückerstattungen."),
        "Partial Refund": ("Teilerstattung", "Du konntest einen Teil der Kosten zurückholen."),
        "Salvage Deal": ("Prototyp-Verkauf", "Du hast den Prototyp an ein anderes Startup verkauft."),
    },
}


def get_event_text(event_key: str) -> tuple[str, str]:
    """Return (name, description) for current language."""
    lang_events = EVENTS_I18N.get(_current_lang, EVENTS_I18N["en"])
    return lang_events.get(event_key, (event_key, ""))


def get_twist_text(twist_key: str) -> tuple[str, str]:
    """Return (name, description) for current language."""
    lang_twists = TWISTS_I18N.get(_current_lang, TWISTS_I18N["en"])
    return lang_twists.get(twist_key, (twist_key, ""))
