"""Startseite: HTML-Vorlage, Texte in den angebotenen Sprachen, Sprachwahl nach ``Accept-Language``.

Angeboten werden die häufigsten Sprachen Europas: Englisch, Deutsch, Französisch, Italienisch,
Portugiesisch, Spanisch, Niederländisch und die nordischen Sprachen (Schwedisch, Dänisch,
Norwegisch Bokmål, Finnisch, Isländisch). Ohne passende Vorgabe des Browsers gilt Englisch.
"""

from __future__ import annotations

import json
from string import Template

from rankapanka.config import Settings

SPRACHEN = ("en", "de", "fr", "it", "pt", "es", "nl", "sv", "da", "nb", "fi", "is")
STANDARD = "en"

TEXTE: dict[str, dict[str, str]] = {
    "en": {
        "titel": "RankaPanka — Word, PDF, Quarto or Markdown to a website with writing analysis",
        "untertitel": "Document to Quarto website with writing analysis",
        "ueberschrift": "Your manuscript as a website, with writing analysis",
        "einleitung": (
            "Upload a Word or PDF document. The service splits it with <strong>docling</strong>, "
            "turns it into a <strong>Quarto</strong> document and renders it as a website. A "
            "ready-made Quarto file (<code>.qmd</code>) or <strong>Markdown</strong> file "
            "(<code>.md</code>) is rendered directly, without splitting; Markdown gets a Quarto "
            "header with title, language and the analysis filter. The "
            "<strong>quarto-scientific-writing</strong> extension then analyses the text in your "
            "browser: you see at once where wording and structure can be tightened."
        ),
        "s1": (
            "<strong>Split.</strong> docling reads headings, paragraphs, lists, tables and images "
            "from the document — for <code>.qmd</code> and <code>.md</code> this step is skipped."
        ),
        "s2": (
            "<strong>Render.</strong> Quarto turns it into a website; code blocks in the text are "
            "shown as text, not executed."
        ),
        "s3": (
            "<strong>Analyse.</strong> The extension marks spots in the text and shows metrics "
            "per paragraph and section."
        ),
        "ablegen": "Drop a file here or click",
        "datei_hinweis": ".docx, .pdf, .qmd or .md",
        "hochladen": "Upload",
        "grenzen": (
            "Limits: at most $max_mb MB, for PDF at most $max_pages pages, kept for $retention "
            "hours. Allowed: .docx, .pdf, .qmd (Quarto) and .md (Markdown)."
        ),
        "oeffnen": "Open website",
        "analyse_titel": "What the analysis shows",
        "merkmale": (
            "<li><strong>Marks in the text:</strong> long sentences, passive voice, hedges, "
            "nominalisations, repetition, connectors, filler words</li>"
            "<li><strong>Note per paragraph:</strong> words, sentences, lexical diversity, "
            "passive density, readability</li>"
            "<li><strong>Section summary:</strong> score and topic coverage</li>"
            "<li><strong>Overview card</strong> with metrics for sentences, paragraphs, "
            "readability, style and evidence</li>"
            "<li><strong>Search</strong> with regular expressions, over paragraphs or "
            "sentences</li>"
            "<li><strong>Focus mode:</strong> click a metric to show only the matching "
            "paragraphs</li>"
            "<li><strong>Report</strong> as a downloadable Markdown file</li>"
            "<li><strong>Bilingual:</strong> English and Portuguese, detected from "
            "<code>lang</code> in the document header</li>"
        ),
        "ext_titel": "The extension",
        "ext_text": (
            "The analysis comes from <strong>quarto-scientific-writing</strong>, a Quarto filter "
            "by Lucas S.B. Jordão (MIT licence)."
        ),
        "ext_demo": "Website and demo: Quarto Scientific Writing Extension",
        "fuss1": (
            "docling &middot; Quarto &middot; quarto-scientific-writing &mdash; the pipeline runs "
            "in a Docker container, the analysis in your browser."
        ),
        "fuss2": (
            "<strong>Privacy:</strong> The analysis runs in your browser. For the NLP checks "
            "(entities, topics, adverbs, tense) the extension loads <code>compromise.js</code> "
            "from <code>cdn.jsdelivr.net</code> by default; your IP address is sent to the CDN, "
            "the text stays in your browser. Described in the “Privacy &amp; network” section of "
            'the <a href="https://github.com/lsbjordao/quarto-scientific-writing#privacy--network" '
            'target="_blank" rel="noopener">extension README</a>.'
        ),
        "js_datei": ".docx, .pdf, .qmd or .md",
        "js_fertig": "Done.",
        "js_fehler": "Failed: ",
        "js_unbekannt": "unknown error",
        "js_arbeit": "Working …",
        "js_hochladen": "Uploading …",
        "js_uploadfehler": "Upload failed",
    },
    "de": {
        "titel": "RankaPanka — Word, PDF, Quarto oder Markdown zu Website mit Schreibanalyse",
        "untertitel": "Dokument zu Quarto-Website mit Schreibanalyse",
        "ueberschrift": "Dein Manuskript als Website, mit Schreibanalyse",
        "einleitung": (
            "Lade ein Word- oder PDF-Dokument hoch. Der Dienst zerlegt es mit "
            "<strong>docling</strong>, erzeugt daraus ein <strong>Quarto</strong>-Dokument und "
            "rendert es zu einer Website. Eine fertige Quarto-Datei (<code>.qmd</code>) oder eine "
            "<strong>Markdown</strong>-Datei (<code>.md</code>) wird direkt gerendert, ohne "
            "Zerlegen; bei Markdown kommt ein Quarto-Kopf mit Titel, Sprache und Analyse-Filter "
            "dazu. Die Erweiterung <strong>quarto-scientific-writing</strong> analysiert den Text "
            "dann im Browser: du siehst sofort, wo Sprache und Aufbau nachschärfen können."
        ),
        "s1": (
            "<strong>Zerlegen.</strong> docling liest Überschriften, Absätze, Listen, Tabellen und "
            "Bilder aus dem Dokument — bei <code>.qmd</code> und <code>.md</code> entfällt dieser "
            "Schritt."
        ),
        "s2": (
            "<strong>Rendern.</strong> Quarto macht daraus eine Website; Codeblöcke im Text "
            "werden als Text gezeigt, nicht ausgeführt."
        ),
        "s3": (
            "<strong>Analysieren.</strong> Die Erweiterung markiert Stellen im Text und zeigt "
            "Kennzahlen je Absatz und Abschnitt."
        ),
        "ablegen": "Datei hier ablegen oder klicken",
        "datei_hinweis": ".docx, .pdf, .qmd oder .md",
        "hochladen": "Hochladen",
        "grenzen": (
            "Grenzen: höchstens $max_mb MB, bei PDF höchstens $max_pages Seiten, Aufbewahrung "
            "$retention Stunden. Erlaubt sind .docx, .pdf, .qmd (Quarto) und .md (Markdown)."
        ),
        "oeffnen": "Website öffnen",
        "analyse_titel": "Was die Analyse zeigt",
        "merkmale": (
            "<li><strong>Markierungen im Text:</strong> lange Sätze, Passiv, Hedges, "
            "Nominalisierungen, Wiederholungen, Konnektoren, Füllwörter</li>"
            "<li><strong>Notiz je Absatz:</strong> Wörter, Sätze, lexikalische Vielfalt, "
            "Passivdichte, Lesbarkeit</li>"
            "<li><strong>Bilanz je Abschnitt:</strong> Punkte und Abdeckung der Themen</li>"
            "<li><strong>Übersichtskarte</strong> mit Kennzahlen zu Sätzen, Absätzen, Lesbarkeit, "
            "Stil und Belegen</li>"
            "<li><strong>Suche</strong> mit regulärem Ausdruck, wahlweise über Absätze oder "
            "Sätze</li>"
            "<li><strong>Fokus-Modus:</strong> Klick auf eine Kennzahl blendet die passenden "
            "Absätze ein</li>"
            "<li><strong>Bericht</strong> als Markdown herunterladen</li>"
            "<li><strong>Zweisprachig:</strong> Englisch und Portugiesisch, erkannt an "
            "<code>lang</code> im Kopf des Dokuments</li>"
        ),
        "ext_titel": "Die Erweiterung",
        "ext_text": (
            "Die Analyse stammt von <strong>quarto-scientific-writing</strong>, einem Quarto-Filter "
            "von Lucas S.B. Jordão (MIT-Lizenz)."
        ),
        "ext_demo": "Website und Demo: Quarto Scientific Writing Extension",
        "fuss1": (
            "docling &middot; Quarto &middot; quarto-scientific-writing &mdash; die Pipeline läuft "
            "in einem Docker-Container, die Analyse in deinem Browser."
        ),
        "fuss2": (
            "<strong>Datenschutz:</strong> Die Analyse läuft in deinem Browser. Für die "
            "NLP-Prüfungen (Entitäten, Themen, Adverbien, Tempus) lädt die Erweiterung "
            "<code>compromise.js</code> standardmäßig von <code>cdn.jsdelivr.net</code>; dabei "
            "wird deine IP-Adresse an das CDN übertragen, der Text bleibt in deinem Browser. "
            "Beschrieben im Abschnitt „Privacy &amp; network“ der "
            '<a href="https://github.com/lsbjordao/quarto-scientific-writing#privacy--network" '
            'target="_blank" rel="noopener">README der Erweiterung</a>.'
        ),
        "js_datei": ".docx, .pdf, .qmd oder .md",
        "js_fertig": "Fertig.",
        "js_fehler": "Fehlgeschlagen: ",
        "js_unbekannt": "unbekannter Fehler",
        "js_arbeit": "In Arbeit …",
        "js_hochladen": "Wird hochgeladen …",
        "js_uploadfehler": "Fehler beim Hochladen",
    },
    "fr": {
        "titel": (
            "RankaPanka — Word, PDF, Quarto ou Markdown vers un site web avec analyse rédactionnelle"
        ),
        "untertitel": "Document vers site Quarto avec analyse rédactionnelle",
        "ueberschrift": "Votre manuscrit en site web, avec analyse rédactionnelle",
        "einleitung": (
            "Téléversez un document Word ou PDF. Le service le découpe avec <strong>docling</strong>, "
            "en fait un document <strong>Quarto</strong> et le rend sous forme de site web. Un "
            "fichier Quarto (<code>.qmd</code>) ou <strong>Markdown</strong> (<code>.md</code>) est "
            "rendu directement, sans découpage ; pour le Markdown, un en-tête Quarto avec titre, "
            "langue et filtre d’analyse est ajouté. L’extension "
            "<strong>quarto-scientific-writing</strong> analyse ensuite le texte dans votre "
            "navigateur : vous voyez tout de suite où la langue et la structure peuvent être "
            "resserrées."
        ),
        "s1": (
            "<strong>Découper.</strong> docling extrait titres, paragraphes, listes, tableaux et "
            "images du document — pour <code>.qmd</code> et <code>.md</code>, cette étape est omise."
        ),
        "s2": (
            "<strong>Rendre.</strong> Quarto en fait un site web ; les blocs de code du texte sont "
            "affichés comme texte, sans être exécutés."
        ),
        "s3": (
            "<strong>Analyser.</strong> L’extension marque les passages du texte et affiche des "
            "indicateurs par paragraphe et par section."
        ),
        "ablegen": "Déposez un fichier ici ou cliquez",
        "datei_hinweis": ".docx, .pdf, .qmd ou .md",
        "hochladen": "Téléverser",
        "grenzen": (
            "Limites : au plus $max_mb Mo, pour les PDF au plus $max_pages pages, conservation "
            "$retention heures. Formats acceptés : .docx, .pdf, .qmd (Quarto) et .md (Markdown)."
        ),
        "oeffnen": "Ouvrir le site",
        "analyse_titel": "Ce que montre l’analyse",
        "merkmale": (
            "<li><strong>Repères dans le texte :</strong> phrases longues, passif, formules de "
            "prudence, nominalisations, répétitions, connecteurs, mots de remplissage</li>"
            "<li><strong>Note par paragraphe :</strong> mots, phrases, diversité lexicale, densité "
            "du passif, lisibilité</li>"
            "<li><strong>Bilan par section :</strong> points et couverture des thèmes</li>"
            "<li><strong>Carte d’ensemble</strong> avec des indicateurs sur les phrases, les "
            "paragraphes, la lisibilité, le style et les preuves</li>"
            "<li><strong>Recherche</strong> par expression régulière, sur les paragraphes ou les "
            "phrases</li>"
            "<li><strong>Mode focus :</strong> un clic sur un indicateur n’affiche que les "
            "paragraphes correspondants</li>"
            "<li><strong>Rapport</strong> à télécharger en Markdown</li>"
            "<li><strong>Bilingue :</strong> anglais et portugais, détectés par <code>lang</code> "
            "dans l’en-tête du document</li>"
        ),
        "ext_titel": "L’extension",
        "ext_text": (
            "L’analyse provient de <strong>quarto-scientific-writing</strong>, un filtre Quarto de "
            "Lucas S.B. Jordão (licence MIT)."
        ),
        "ext_demo": "Site et démo : Quarto Scientific Writing Extension",
        "fuss1": (
            "docling &middot; Quarto &middot; quarto-scientific-writing &mdash; la chaîne de "
            "traitement tourne dans un conteneur Docker, l’analyse dans votre navigateur."
        ),
        "fuss2": (
            "<strong>Confidentialité :</strong> L’analyse se fait dans votre navigateur. Pour les "
            "contrôles NLP (entités, thèmes, adverbes, temps), l’extension charge "
            "<code>compromise.js</code> depuis <code>cdn.jsdelivr.net</code> par défaut ; votre "
            "adresse IP est transmise au CDN, le texte reste dans votre navigateur. Décrit dans la "
            "section « Privacy &amp; network » du "
            '<a href="https://github.com/lsbjordao/quarto-scientific-writing#privacy--network" '
            'target="_blank" rel="noopener">README de l’extension</a>.'
        ),
        "js_datei": ".docx, .pdf, .qmd ou .md",
        "js_fertig": "Terminé.",
        "js_fehler": "Échec : ",
        "js_unbekannt": "erreur inconnue",
        "js_arbeit": "En cours …",
        "js_hochladen": "Téléversement …",
        "js_uploadfehler": "Échec du téléversement",
    },
    "it": {
        "titel": (
            "RankaPanka — Da Word, PDF, Quarto o Markdown a un sito web con analisi della scrittura"
        ),
        "untertitel": "Documento in sito Quarto con analisi della scrittura",
        "ueberschrift": "Il tuo manoscritto come sito web, con analisi della scrittura",
        "einleitung": (
            "Carica un documento Word o PDF. Il servizio lo scompone con <strong>docling</strong>, "
            "ne ricava un documento <strong>Quarto</strong> e lo rende come sito web. Un file "
            "Quarto (<code>.qmd</code>) o <strong>Markdown</strong> (<code>.md</code>) viene "
            "renderizzato direttamente, senza scomposizione; per Markdown si aggiunge "
            "un’intestazione Quarto con titolo, lingua e filtro di analisi. L’estensione "
            "<strong>quarto-scientific-writing</strong> analizza poi il testo nel browser: vedi "
            "subito dove lingua e struttura possono essere affinate."
        ),
        "s1": (
            "<strong>Scomporre.</strong> docling legge titoli, paragrafi, elenchi, tabelle e "
            "immagini dal documento — per <code>.qmd</code> e <code>.md</code> questo passo non "
            "serve."
        ),
        "s2": (
            "<strong>Renderizzare.</strong> Quarto ne fa un sito web; i blocchi di codice nel testo "
            "vengono mostrati come testo, non eseguiti."
        ),
        "s3": (
            "<strong>Analizzare.</strong> L’estensione segna i punti nel testo e mostra indicatori "
            "per paragrafo e per sezione."
        ),
        "ablegen": "Trascina un file qui o fai clic",
        "datei_hinweis": ".docx, .pdf, .qmd o .md",
        "hochladen": "Carica",
        "grenzen": (
            "Limiti: al massimo $max_mb MB, per i PDF al massimo $max_pages pagine, conservazione "
            "$retention ore. Ammessi: .docx, .pdf, .qmd (Quarto) e .md (Markdown)."
        ),
        "oeffnen": "Apri il sito",
        "analyse_titel": "Cosa mostra l’analisi",
        "merkmale": (
            "<li><strong>Segnalazioni nel testo:</strong> frasi lunghe, passivo, formule "
            "dubitative, nominalizzazioni, ripetizioni, connettivi, parole riempitivo</li>"
            "<li><strong>Nota per paragrafo:</strong> parole, frasi, varietà lessicale, densità "
            "del passivo, leggibilità</li>"
            "<li><strong>Bilancio per sezione:</strong> punteggio e copertura dei temi</li>"
            "<li><strong>Panoramica</strong> con indicatori su frasi, paragrafi, leggibilità, stile "
            "e prove</li>"
            "<li><strong>Ricerca</strong> con espressione regolare, su paragrafi o frasi</li>"
            "<li><strong>Modalità focus:</strong> un clic su un indicatore mostra solo i paragrafi "
            "corrispondenti</li>"
            "<li><strong>Rapporto</strong> scaricabile in Markdown</li>"
            "<li><strong>Bilingue:</strong> inglese e portoghese, riconosciuti da <code>lang</code> "
            "nell’intestazione del documento</li>"
        ),
        "ext_titel": "L’estensione",
        "ext_text": (
            "L’analisi viene da <strong>quarto-scientific-writing</strong>, un filtro Quarto di "
            "Lucas S.B. Jordão (licenza MIT)."
        ),
        "ext_demo": "Sito e demo: Quarto Scientific Writing Extension",
        "fuss1": (
            "docling &middot; Quarto &middot; quarto-scientific-writing &mdash; la pipeline gira "
            "in un contenitore Docker, l’analisi nel tuo browser."
        ),
        "fuss2": (
            "<strong>Privacy:</strong> L’analisi avviene nel tuo browser. Per i controlli NLP "
            "(entità, temi, avverbi, tempi verbali) l’estensione carica <code>compromise.js</code> "
            "da <code>cdn.jsdelivr.net</code> per impostazione predefinita; il tuo indirizzo IP "
            "viene inviato al CDN, il testo resta nel tuo browser. Descritto nella sezione "
            "«Privacy &amp; network» del "
            '<a href="https://github.com/lsbjordao/quarto-scientific-writing#privacy--network" '
            'target="_blank" rel="noopener">README dell’estensione</a>.'
        ),
        "js_datei": ".docx, .pdf, .qmd o .md",
        "js_fertig": "Fatto.",
        "js_fehler": "Non riuscito: ",
        "js_unbekannt": "errore sconosciuto",
        "js_arbeit": "In corso …",
        "js_hochladen": "Caricamento …",
        "js_uploadfehler": "Caricamento non riuscito",
    },
    "pt": {
        "titel": (
            "RankaPanka — Word, PDF, Quarto ou Markdown para um site com análise de escrita"
        ),
        "untertitel": "Documento para site Quarto com análise de escrita",
        "ueberschrift": "O seu manuscrito como site, com análise de escrita",
        "einleitung": (
            "Carregue um documento Word ou PDF. O serviço divide-o com <strong>docling</strong>, "
            "gera um documento <strong>Quarto</strong> e renderiza-o como site. Um ficheiro "
            "Quarto (<code>.qmd</code>) ou <strong>Markdown</strong> (<code>.md</code>) é "
            "renderizado diretamente, sem divisão; no Markdown é acrescentado um cabeçalho Quarto "
            "com título, língua e filtro de análise. A extensão "
            "<strong>quarto-scientific-writing</strong> analisa depois o texto no seu navegador: "
            "vê logo onde a linguagem e a estrutura podem ser afinadas."
        ),
        "s1": (
            "<strong>Dividir.</strong> O docling lê títulos, parágrafos, listas, tabelas e imagens "
            "do documento — em <code>.qmd</code> e <code>.md</code> este passo não se aplica."
        ),
        "s2": (
            "<strong>Renderizar.</strong> O Quarto transforma-o num site; os blocos de código no "
            "texto são mostrados como texto, não são executados."
        ),
        "s3": (
            "<strong>Analisar.</strong> A extensão marca pontos no texto e mostra indicadores por "
            "parágrafo e por secção."
        ),
        "ablegen": "Largue um ficheiro aqui ou clique",
        "datei_hinweis": ".docx, .pdf, .qmd ou .md",
        "hochladen": "Carregar",
        "grenzen": (
            "Limites: no máximo $max_mb MB, em PDF no máximo $max_pages páginas, retenção de "
            "$retention horas. Permitidos: .docx, .pdf, .qmd (Quarto) e .md (Markdown)."
        ),
        "oeffnen": "Abrir o site",
        "analyse_titel": "O que a análise mostra",
        "merkmale": (
            "<li><strong>Marcas no texto:</strong> frases longas, passiva, fórmulas de cautela, "
            "nominalizações, repetições, conectores, palavras de enchimento</li>"
            "<li><strong>Nota por parágrafo:</strong> palavras, frases, diversidade lexical, "
            "densidade de passiva, legibilidade</li>"
            "<li><strong>Balanço por secção:</strong> pontuação e cobertura dos temas</li>"
            "<li><strong>Cartão de visão geral</strong> com indicadores de frases, parágrafos, "
            "legibilidade, estilo e evidências</li>"
            "<li><strong>Pesquisa</strong> com expressão regular, sobre parágrafos ou frases</li>"
            "<li><strong>Modo foco:</strong> um clique num indicador mostra apenas os parágrafos "
            "correspondentes</li>"
            "<li><strong>Relatório</strong> para descarregar em Markdown</li>"
            "<li><strong>Bilingue:</strong> inglês e português, detetados por <code>lang</code> no "
            "cabeçalho do documento</li>"
        ),
        "ext_titel": "A extensão",
        "ext_text": (
            "A análise vem de <strong>quarto-scientific-writing</strong>, um filtro Quarto de "
            "Lucas S.B. Jordão (licença MIT)."
        ),
        "ext_demo": "Site e demonstração: Quarto Scientific Writing Extension",
        "fuss1": (
            "docling &middot; Quarto &middot; quarto-scientific-writing &mdash; a pipeline corre "
            "num contentor Docker, a análise no seu navegador."
        ),
        "fuss2": (
            "<strong>Privacidade:</strong> A análise corre no seu navegador. Para as verificações "
            "de NLP (entidades, temas, advérbios, tempos verbais) a extensão carrega "
            "<code>compromise.js</code> de <code>cdn.jsdelivr.net</code> por predefinição; o seu "
            "endereço IP é enviado ao CDN, o texto fica no seu navegador. Descrito na secção "
            "«Privacy &amp; network» do "
            '<a href="https://github.com/lsbjordao/quarto-scientific-writing#privacy--network" '
            'target="_blank" rel="noopener">README da extensão</a>.'
        ),
        "js_datei": ".docx, .pdf, .qmd ou .md",
        "js_fertig": "Concluído.",
        "js_fehler": "Falhou: ",
        "js_unbekannt": "erro desconhecido",
        "js_arbeit": "Em curso …",
        "js_hochladen": "A carregar …",
        "js_uploadfehler": "Falha no carregamento",
    },
    "es": {
        "titel": (
            "RankaPanka — De Word, PDF, Quarto o Markdown a un sitio web con análisis de escritura"
        ),
        "untertitel": "Documento a sitio Quarto con análisis de escritura",
        "ueberschrift": "Tu manuscrito como sitio web, con análisis de escritura",
        "einleitung": (
            "Sube un documento de Word o PDF. El servicio lo descompone con <strong>docling</strong>, "
            "crea un documento <strong>Quarto</strong> y lo renderiza como sitio web. Un archivo "
            "Quarto (<code>.qmd</code>) o <strong>Markdown</strong> (<code>.md</code>) se "
            "renderiza directamente, sin descomponer; en Markdown se añade una cabecera Quarto con "
            "título, idioma y filtro de análisis. La extensión "
            "<strong>quarto-scientific-writing</strong> analiza después el texto en tu navegador: "
            "ves al instante dónde se pueden afinar el lenguaje y la estructura."
        ),
        "s1": (
            "<strong>Descomponer.</strong> docling extrae títulos, párrafos, listas, tablas e "
            "imágenes del documento — con <code>.qmd</code> y <code>.md</code> se omite este paso."
        ),
        "s2": (
            "<strong>Renderizar.</strong> Quarto lo convierte en un sitio web; los bloques de "
            "código del texto se muestran como texto, no se ejecutan."
        ),
        "s3": (
            "<strong>Analizar.</strong> La extensión marca puntos del texto y muestra indicadores "
            "por párrafo y por sección."
        ),
        "ablegen": "Suelta un archivo aquí o haz clic",
        "datei_hinweis": ".docx, .pdf, .qmd o .md",
        "hochladen": "Subir",
        "grenzen": (
            "Límites: como máximo $max_mb MB, en PDF como máximo $max_pages páginas, conservación "
            "de $retention horas. Formatos permitidos: .docx, .pdf, .qmd (Quarto) y .md "
            "(Markdown)."
        ),
        "oeffnen": "Abrir el sitio",
        "analyse_titel": "Qué muestra el análisis",
        "merkmale": (
            "<li><strong>Marcas en el texto:</strong> frases largas, pasiva, matices de cautela, "
            "nominalizaciones, repeticiones, conectores, palabras de relleno</li>"
            "<li><strong>Nota por párrafo:</strong> palabras, frases, diversidad léxica, densidad "
            "de pasiva, legibilidad</li>"
            "<li><strong>Balance por sección:</strong> puntuación y cobertura de temas</li>"
            "<li><strong>Tarjeta general</strong> con indicadores de frases, párrafos, "
            "legibilidad, estilo y pruebas</li>"
            "<li><strong>Búsqueda</strong> con expresión regular, en párrafos o frases</li>"
            "<li><strong>Modo enfoque:</strong> un clic en un indicador muestra solo los párrafos "
            "correspondientes</li>"
            "<li><strong>Informe</strong> descargable en Markdown</li>"
            "<li><strong>Bilingüe:</strong> inglés y portugués, detectados por <code>lang</code> en "
            "la cabecera del documento</li>"
        ),
        "ext_titel": "La extensión",
        "ext_text": (
            "El análisis procede de <strong>quarto-scientific-writing</strong>, un filtro de "
            "Quarto de Lucas S.B. Jordão (licencia MIT)."
        ),
        "ext_demo": "Sitio y demo: Quarto Scientific Writing Extension",
        "fuss1": (
            "docling &middot; Quarto &middot; quarto-scientific-writing &mdash; la cadena de "
            "procesamiento corre en un contenedor Docker, el análisis en tu navegador."
        ),
        "fuss2": (
            "<strong>Privacidad:</strong> El análisis se ejecuta en tu navegador. Para las "
            "comprobaciones de NLP (entidades, temas, adverbios, tiempos verbales) la extensión "
            "carga <code>compromise.js</code> desde <code>cdn.jsdelivr.net</code> de forma "
            "predeterminada; tu dirección IP se envía a la CDN, el texto permanece en tu navegador. "
            "Se describe en la sección «Privacy &amp; network» del "
            '<a href="https://github.com/lsbjordao/quarto-scientific-writing#privacy--network" '
            'target="_blank" rel="noopener">README de la extensión</a>.'
        ),
        "js_datei": ".docx, .pdf, .qmd o .md",
        "js_fertig": "Listo.",
        "js_fehler": "Error: ",
        "js_unbekannt": "error desconocido",
        "js_arbeit": "En curso …",
        "js_hochladen": "Subiendo …",
        "js_uploadfehler": "Error al subir",
    },
    "nl": {
        "titel": "RankaPanka — Word, PDF, Quarto of Markdown naar een website met schrijfanalyse",
        "untertitel": "Document naar Quarto-website met schrijfanalyse",
        "ueberschrift": "Je manuscript als website, met schrijfanalyse",
        "einleitung": (
            "Upload een Word- of PDF-document. De dienst splitst het met <strong>docling</strong>, "
            "maakt er een <strong>Quarto</strong>-document van en rendert het als website. Een "
            "kant-en-klaar Quarto-bestand (<code>.qmd</code>) of <strong>Markdown</strong>-bestand "
            "(<code>.md</code>) wordt direct gerenderd, zonder splitsen; bij Markdown komt er een "
            "Quarto-kop bij met titel, taal en analysefilter. De extensie "
            "<strong>quarto-scientific-writing</strong> analyseert de tekst daarna in je browser: "
            "je ziet meteen waar taal en opbouw strakker kunnen."
        ),
        "s1": (
            "<strong>Splitsen.</strong> docling leest koppen, alinea’s, lijsten, tabellen en "
            "afbeeldingen uit het document — bij <code>.qmd</code> en <code>.md</code> vervalt "
            "deze stap."
        ),
        "s2": (
            "<strong>Renderen.</strong> Quarto maakt er een website van; codeblokken in de tekst "
            "worden als tekst getoond, niet uitgevoerd."
        ),
        "s3": (
            "<strong>Analyseren.</strong> De extensie markeert plekken in de tekst en toont cijfers "
            "per alinea en per sectie."
        ),
        "ablegen": "Bestand hier neerzetten of klikken",
        "datei_hinweis": ".docx, .pdf, .qmd of .md",
        "hochladen": "Uploaden",
        "grenzen": (
            "Grenzen: hoogstens $max_mb MB, bij PDF hoogstens $max_pages pagina’s, bewaring "
            "$retention uur. Toegestaan: .docx, .pdf, .qmd (Quarto) en .md (Markdown)."
        ),
        "oeffnen": "Website openen",
        "analyse_titel": "Wat de analyse laat zien",
        "merkmale": (
            "<li><strong>Markeringen in de tekst:</strong> lange zinnen, passief, "
            "voorzichtigheidsformuleringen, nominalisaties, herhalingen, verbindingswoorden, "
            "vulwoorden</li>"
            "<li><strong>Notitie per alinea:</strong> woorden, zinnen, lexicale diversiteit, "
            "passiefdichtheid, leesbaarheid</li>"
            "<li><strong>Balans per sectie:</strong> punten en dekking van de thema’s</li>"
            "<li><strong>Overzichtskaart</strong> met cijfers over zinnen, alinea’s, leesbaarheid, "
            "stijl en bewijs</li>"
            "<li><strong>Zoeken</strong> met reguliere expressie, in alinea’s of zinnen</li>"
            "<li><strong>Focusmodus:</strong> klik op een cijfer om alleen de bijbehorende alinea’s "
            "te tonen</li>"
            "<li><strong>Rapport</strong> downloaden als Markdown</li>"
            "<li><strong>Tweetalig:</strong> Engels en Portugees, herkend aan <code>lang</code> in "
            "de kop van het document</li>"
        ),
        "ext_titel": "De extensie",
        "ext_text": (
            "De analyse komt van <strong>quarto-scientific-writing</strong>, een Quarto-filter van "
            "Lucas S.B. Jordão (MIT-licentie)."
        ),
        "ext_demo": "Website en demo: Quarto Scientific Writing Extension",
        "fuss1": (
            "docling &middot; Quarto &middot; quarto-scientific-writing &mdash; de pipeline draait "
            "in een Docker-container, de analyse in je browser."
        ),
        "fuss2": (
            "<strong>Privacy:</strong> De analyse draait in je browser. Voor de NLP-controles "
            "(entiteiten, onderwerpen, bijwoorden, tijd) laadt de extensie <code>compromise.js</code> "
            "standaard van <code>cdn.jsdelivr.net</code>; daarbij gaat je IP-adres naar het CDN, de "
            "tekst blijft in je browser. Beschreven in de sectie „Privacy &amp; network” van de "
            '<a href="https://github.com/lsbjordao/quarto-scientific-writing#privacy--network" '
            'target="_blank" rel="noopener">README van de extensie</a>.'
        ),
        "js_datei": ".docx, .pdf, .qmd of .md",
        "js_fertig": "Klaar.",
        "js_fehler": "Mislukt: ",
        "js_unbekannt": "onbekende fout",
        "js_arbeit": "Bezig …",
        "js_hochladen": "Bezig met uploaden …",
        "js_uploadfehler": "Uploaden mislukt",
    },
    "sv": {
        "titel": (
            "RankaPanka — Word, PDF, Quarto eller Markdown till en webbplats med skrivanalys"
        ),
        "untertitel": "Dokument till Quarto-webbplats med skrivanalys",
        "ueberschrift": "Ditt manuskript som webbplats, med skrivanalys",
        "einleitung": (
            "Ladda upp ett Word- eller PDF-dokument. Tjänsten delar upp det med <strong>docling</strong>, "
            "gör ett <strong>Quarto</strong>-dokument av det och renderar det till en webbplats. En "
            "färdig Quarto-fil (<code>.qmd</code>) eller <strong>Markdown</strong>-fil "
            "(<code>.md</code>) renderas direkt, utan uppdelning; Markdown får ett Quarto-huvud med "
            "titel, språk och analysfilter. Tillägget <strong>quarto-scientific-writing</strong> "
            "analyserar sedan texten i din webbläsare: du ser direkt var språk och struktur kan "
            "skärpas."
        ),
        "s1": (
            "<strong>Dela upp.</strong> docling läser rubriker, stycken, listor, tabeller och "
            "bilder ur dokumentet — för <code>.qmd</code> och <code>.md</code> hoppas detta steg "
            "över."
        ),
        "s2": (
            "<strong>Rendera.</strong> Quarto gör det till en webbplats; kodblock i texten visas "
            "som text, inte körs."
        ),
        "s3": (
            "<strong>Analysera.</strong> Tillägget markerar ställen i texten och visar nyckeltal "
            "per stycke och avsnitt."
        ),
        "ablegen": "Släpp en fil här eller klicka",
        "datei_hinweis": ".docx, .pdf, .qmd eller .md",
        "hochladen": "Ladda upp",
        "grenzen": (
            "Gränser: högst $max_mb MB, för PDF högst $max_pages sidor, sparas $retention timmar. "
            "Tillåtna: .docx, .pdf, .qmd (Quarto) och .md (Markdown)."
        ),
        "oeffnen": "Öppna webbplatsen",
        "analyse_titel": "Vad analysen visar",
        "merkmale": (
            "<li><strong>Markeringar i texten:</strong> långa meningar, passiv, "
            "försiktighetsuttryck, nominaliseringar, upprepningar, konnektorer, utfyllnadsord</li>"
            "<li><strong>Anteckning per stycke:</strong> ord, meningar, lexikal variation, "
            "passivtäthet, läsbarhet</li>"
            "<li><strong>Summering per avsnitt:</strong> poäng och ämnenas täckning</li>"
            "<li><strong>Översiktskort</strong> med nyckeltal för meningar, stycken, läsbarhet, "
            "stil och belägg</li>"
            "<li><strong>Sökning</strong> med reguljärt uttryck, över stycken eller meningar</li>"
            "<li><strong>Fokusläge:</strong> klicka på ett nyckeltal för att visa bara de matchande "
            "styckena</li>"
            "<li><strong>Rapport</strong> som Markdown att ladda ner</li>"
            "<li><strong>Tvåspråkigt:</strong> engelska och portugisiska, igenkända från "
            "<code>lang</code> i dokumentets huvud</li>"
        ),
        "ext_titel": "Tillägget",
        "ext_text": (
            "Analysen kommer från <strong>quarto-scientific-writing</strong>, ett Quarto-filter av "
            "Lucas S.B. Jordão (MIT-licens)."
        ),
        "ext_demo": "Webbplats och demo: Quarto Scientific Writing Extension",
        "fuss1": (
            "docling &middot; Quarto &middot; quarto-scientific-writing &mdash; kedjan körs i en "
            "Docker-container, analysen i din webbläsare."
        ),
        "fuss2": (
            "<strong>Integritet:</strong> Analysen körs i din webbläsare. För NLP-kontrollerna "
            "(entiteter, ämnen, adverb, tempus) laddar tillägget <code>compromise.js</code> från "
            "<code>cdn.jsdelivr.net</code> som standard; din IP-adress skickas till CDN:et, texten "
            "stannar i din webbläsare. Beskrivet i avsnittet ”Privacy &amp; network” i "
            '<a href="https://github.com/lsbjordao/quarto-scientific-writing#privacy--network" '
            'target="_blank" rel="noopener">tilläggets README</a>.'
        ),
        "js_datei": ".docx, .pdf, .qmd eller .md",
        "js_fertig": "Klar.",
        "js_fehler": "Misslyckades: ",
        "js_unbekannt": "okänt fel",
        "js_arbeit": "Arbetar …",
        "js_hochladen": "Laddar upp …",
        "js_uploadfehler": "Uppladdningen misslyckades",
    },
    "da": {
        "titel": "RankaPanka — Word, PDF, Quarto eller Markdown til et website med skriveanalyse",
        "untertitel": "Dokument til Quarto-website med skriveanalyse",
        "ueberschrift": "Dit manuskript som website, med skriveanalyse",
        "einleitung": (
            "Upload et Word- eller PDF-dokument. Tjenesten opdeler det med <strong>docling</strong>, "
            "laver et <strong>Quarto</strong>-dokument ud af det og renderer det til et website. En "
            "færdig Quarto-fil (<code>.qmd</code>) eller <strong>Markdown</strong>-fil "
            "(<code>.md</code>) renderes direkte, uden opdeling; til Markdown tilføjes et "
            "Quarto-hoved med titel, sprog og analysefilter. Udvidelsen "
            "<strong>quarto-scientific-writing</strong> analyserer derefter teksten i din browser: "
            "du ser straks, hvor sprog og struktur kan strammes op."
        ),
        "s1": (
            "<strong>Opdel.</strong> docling læser overskrifter, afsnit, lister, tabeller og "
            "billeder fra dokumentet — ved <code>.qmd</code> og <code>.md</code> udelades dette trin."
        ),
        "s2": (
            "<strong>Render.</strong> Quarto laver det til et website; kodeblokke i teksten vises "
            "som tekst, ikke kørt."
        ),
        "s3": (
            "<strong>Analyser.</strong> Udvidelsen markerer steder i teksten og viser nøgletal pr. "
            "afsnit og sektion."
        ),
        "ablegen": "Slip en fil her eller klik",
        "datei_hinweis": ".docx, .pdf, .qmd eller .md",
        "hochladen": "Upload",
        "grenzen": (
            "Grænser: højst $max_mb MB, for PDF højst $max_pages sider, opbevaring $retention "
            "timer. Tilladt: .docx, .pdf, .qmd (Quarto) og .md (Markdown)."
        ),
        "oeffnen": "Åbn websitet",
        "analyse_titel": "Hvad analysen viser",
        "merkmale": (
            "<li><strong>Markeringer i teksten:</strong> lange sætninger, passiv, forbehold, "
            "nominaliseringer, gentagelser, bindeord, fyldord</li>"
            "<li><strong>Note pr. afsnit:</strong> ord, sætninger, leksikalsk variation, "
            "passivtæthed, læsbarhed</li>"
            "<li><strong>Status pr. sektion:</strong> point og emnedækning</li>"
            "<li><strong>Oversigtskort</strong> med nøgletal for sætninger, afsnit, læsbarhed, "
            "stil og belæg</li>"
            "<li><strong>Søgning</strong> med regulært udtryk, over afsnit eller sætninger</li>"
            "<li><strong>Fokustilstand:</strong> klik på et nøgletal for kun at vise de matchende "
            "afsnit</li>"
            "<li><strong>Rapport</strong> som Markdown til download</li>"
            "<li><strong>Tosproget:</strong> engelsk og portugisisk, genkendt ud fra "
            "<code>lang</code> i dokumentets hoved</li>"
        ),
        "ext_titel": "Udvidelsen",
        "ext_text": (
            "Analysen kommer fra <strong>quarto-scientific-writing</strong>, et Quarto-filter af "
            "Lucas S.B. Jordão (MIT-licens)."
        ),
        "ext_demo": "Website og demo: Quarto Scientific Writing Extension",
        "fuss1": (
            "docling &middot; Quarto &middot; quarto-scientific-writing &mdash; kæden kører i en "
            "Docker-container, analysen i din browser."
        ),
        "fuss2": (
            "<strong>Privatliv:</strong> Analysen kører i din browser. Til NLP-kontrollerne "
            "(enheder, emner, adverbier, tempus) indlæser udvidelsen <code>compromise.js</code> fra "
            "<code>cdn.jsdelivr.net</code> som standard; din IP-adresse sendes til CDN’et, teksten "
            "bliver i din browser. Beskrevet i afsnittet »Privacy &amp; network« i "
            '<a href="https://github.com/lsbjordao/quarto-scientific-writing#privacy--network" '
            'target="_blank" rel="noopener">udvidelsens README</a>.'
        ),
        "js_datei": ".docx, .pdf, .qmd eller .md",
        "js_fertig": "Færdig.",
        "js_fehler": "Mislykkedes: ",
        "js_unbekannt": "ukendt fejl",
        "js_arbeit": "Arbejder …",
        "js_hochladen": "Uploader …",
        "js_uploadfehler": "Upload mislykkedes",
    },
    "nb": {
        "titel": "RankaPanka — Word, PDF, Quarto eller Markdown til et nettsted med skriveanalyse",
        "untertitel": "Dokument til Quarto-nettsted med skriveanalyse",
        "ueberschrift": "Manuskriptet ditt som nettsted, med skriveanalyse",
        "einleitung": (
            "Last opp et Word- eller PDF-dokument. Tjenesten deler det opp med <strong>docling</strong>, "
            "lager et <strong>Quarto</strong>-dokument av det og renderer det til et nettsted. En "
            "ferdig Quarto-fil (<code>.qmd</code>) eller <strong>Markdown</strong>-fil "
            "(<code>.md</code>) renderes direkte, uten oppdeling; Markdown får en Quarto-topp med "
            "tittel, språk og analysefilter. Utvidelsen <strong>quarto-scientific-writing</strong> "
            "analyserer deretter teksten i nettleseren din: du ser straks hvor språk og struktur "
            "kan strammes inn."
        ),
        "s1": (
            "<strong>Del opp.</strong> docling leser overskrifter, avsnitt, lister, tabeller og "
            "bilder fra dokumentet — for <code>.qmd</code> og <code>.md</code> hoppes dette trinnet "
            "over."
        ),
        "s2": (
            "<strong>Render.</strong> Quarto gjør det til et nettsted; kodeblokker i teksten vises "
            "som tekst, ikke kjørt."
        ),
        "s3": (
            "<strong>Analyser.</strong> Utvidelsen markerer steder i teksten og viser nøkkeltall per "
            "avsnitt og seksjon."
        ),
        "ablegen": "Slipp en fil her eller klikk",
        "datei_hinweis": ".docx, .pdf, .qmd eller .md",
        "hochladen": "Last opp",
        "grenzen": (
            "Grenser: høyst $max_mb MB, for PDF høyst $max_pages sider, oppbevaring $retention "
            "timer. Tillatt: .docx, .pdf, .qmd (Quarto) og .md (Markdown)."
        ),
        "oeffnen": "Åpne nettstedet",
        "analyse_titel": "Hva analysen viser",
        "merkmale": (
            "<li><strong>Markeringer i teksten:</strong> lange setninger, passiv, forbehold, "
            "nominaliseringer, gjentakelser, bindeord, fyllord</li>"
            "<li><strong>Notat per avsnitt:</strong> ord, setninger, leksikalsk variasjon, "
            "passivtetthet, lesbarhet</li>"
            "<li><strong>Status per seksjon:</strong> poeng og emnedekning</li>"
            "<li><strong>Oversiktskort</strong> med nøkkeltall for setninger, avsnitt, lesbarhet, "
            "stil og belegg</li>"
            "<li><strong>Søk</strong> med regulært uttrykk, over avsnitt eller setninger</li>"
            "<li><strong>Fokusmodus:</strong> klikk på et nøkkeltall for å vise bare de samsvarende "
            "avsnittene</li>"
            "<li><strong>Rapport</strong> som Markdown for nedlasting</li>"
            "<li><strong>Tospråklig:</strong> engelsk og portugisisk, gjenkjent fra <code>lang</code> "
            "i dokumentets topp</li>"
        ),
        "ext_titel": "Utvidelsen",
        "ext_text": (
            "Analysen kommer fra <strong>quarto-scientific-writing</strong>, et Quarto-filter av "
            "Lucas S.B. Jordão (MIT-lisens)."
        ),
        "ext_demo": "Nettsted og demo: Quarto Scientific Writing Extension",
        "fuss1": (
            "docling &middot; Quarto &middot; quarto-scientific-writing &mdash; kjeden kjører i en "
            "Docker-container, analysen i nettleseren din."
        ),
        "fuss2": (
            "<strong>Personvern:</strong> Analysen kjører i nettleseren din. For NLP-kontrollene "
            "(enheter, emner, adverb, tempus) laster utvidelsen <code>compromise.js</code> fra "
            "<code>cdn.jsdelivr.net</code> som standard; IP-adressen din sendes til CDN-et, teksten "
            "blir i nettleseren din. Beskrevet i avsnittet «Privacy &amp; network» i "
            '<a href="https://github.com/lsbjordao/quarto-scientific-writing#privacy--network" '
            'target="_blank" rel="noopener">utvidelsens README</a>.'
        ),
        "js_datei": ".docx, .pdf, .qmd eller .md",
        "js_fertig": "Ferdig.",
        "js_fehler": "Mislyktes: ",
        "js_unbekannt": "ukjent feil",
        "js_arbeit": "Jobber …",
        "js_hochladen": "Laster opp …",
        "js_uploadfehler": "Opplastingen mislyktes",
    },
    "fi": {
        "titel": (
            "RankaPanka — Word-, PDF-, Quarto- tai Markdown-tiedostosta verkkosivu "
            "kirjoitusanalyysilla"
        ),
        "untertitel": "Dokumentista Quarto-verkkosivu kirjoitusanalyysilla",
        "ueberschrift": "Käsikirjoituksesi verkkosivuna, kirjoitusanalyysilla",
        "einleitung": (
            "Lataa Word- tai PDF-dokumentti. Palvelu pilkkoo sen <strong>docling</strong>-työkalulla, "
            "tekee siitä <strong>Quarto</strong>-dokumentin ja renderöi sen verkkosivuksi. Valmis "
            "Quarto-tiedosto (<code>.qmd</code>) tai <strong>Markdown</strong>-tiedosto "
            "(<code>.md</code>) renderöidään suoraan ilman pilkkomista; Markdowniin lisätään "
            "Quarto-otsake, jossa on otsikko, kieli ja analyysisuodatin. Laajennus "
            "<strong>quarto-scientific-writing</strong> analysoi tekstin sitten selaimessasi: "
            "näet heti, missä kieltä ja rakennetta voi tiivistää."
        ),
        "s1": (
            "<strong>Pilko.</strong> docling lukee otsikot, kappaleet, luettelot, taulukot ja kuvat "
            "dokumentista — tiedostoilla <code>.qmd</code> ja <code>.md</code> tämä vaihe jää pois."
        ),
        "s2": (
            "<strong>Renderöi.</strong> Quarto tekee siitä verkkosivun; tekstin koodilohkot "
            "näytetään tekstinä, niitä ei suoriteta."
        ),
        "s3": (
            "<strong>Analysoi.</strong> Laajennus merkitsee kohdat tekstissä ja näyttää tunnusluvut "
            "kappaleittain ja osioittain."
        ),
        "ablegen": "Pudota tiedosto tähän tai napsauta",
        "datei_hinweis": ".docx, .pdf, .qmd tai .md",
        "hochladen": "Lataa",
        "grenzen": (
            "Rajoitukset: enintään $max_mb Mt, PDF:llä enintään $max_pages sivua, säilytys "
            "$retention tuntia. Sallitut: .docx, .pdf, .qmd (Quarto) ja .md (Markdown)."
        ),
        "oeffnen": "Avaa verkkosivu",
        "analyse_titel": "Mitä analyysi näyttää",
        "merkmale": (
            "<li><strong>Merkinnät tekstissä:</strong> pitkät virkkeet, passiivi, varaukselliset "
            "ilmaisut, nominalisaatiot, toistot, konnektorit, täytesanat</li>"
            "<li><strong>Huomio kappaleittain:</strong> sanat, virkkeet, sanaston monimuotoisuus, "
            "passiivin osuus, luettavuus</li>"
            "<li><strong>Yhteenveto osioittain:</strong> pisteet ja aiheiden kattavuus</li>"
            "<li><strong>Yleiskatsauskortti</strong> tunnusluvuilla virkkeistä, kappaleista, "
            "luettavuudesta, tyylistä ja todisteista</li>"
            "<li><strong>Haku</strong> säännöllisellä lausekkeella, kappaleista tai virkkeistä</li>"
            "<li><strong>Fokustila:</strong> napsauta tunnuslukua ja näet vain vastaavat "
            "kappaleet</li>"
            "<li><strong>Raportti</strong> ladattavaksi Markdownina</li>"
            "<li><strong>Kaksikielinen:</strong> englanti ja portugali, tunnistetaan dokumentin "
            "otsakkeen <code>lang</code>-kentästä</li>"
        ),
        "ext_titel": "Laajennus",
        "ext_text": (
            "Analyysi tulee laajennuksesta <strong>quarto-scientific-writing</strong>, Lucas S.B. "
            "Jordãon Quarto-suodatin (MIT-lisenssi)."
        ),
        "ext_demo": "Verkkosivu ja demo: Quarto Scientific Writing Extension",
        "fuss1": (
            "docling &middot; Quarto &middot; quarto-scientific-writing &mdash; putki toimii "
            "Docker-kontissa, analyysi selaimessasi."
        ),
        "fuss2": (
            "<strong>Tietosuoja:</strong> Analyysi toimii selaimessasi. NLP-tarkistuksia varten "
            "(entiteetit, aiheet, adverbit, aikamuodot) laajennus lataa <code>compromise.js</code> "
            "oletuksena osoitteesta <code>cdn.jsdelivr.net</code>; IP-osoitteesi lähetetään CDN:lle, "
            "teksti pysyy selaimessasi. Kuvattu laajennuksen "
            '<a href="https://github.com/lsbjordao/quarto-scientific-writing#privacy--network" '
            'target="_blank" rel="noopener">README-tiedoston</a> osiossa ”Privacy &amp; network”.'
        ),
        "js_datei": ".docx, .pdf, .qmd tai .md",
        "js_fertig": "Valmis.",
        "js_fehler": "Epäonnistui: ",
        "js_unbekannt": "tuntematon virhe",
        "js_arbeit": "Käsitellään …",
        "js_hochladen": "Ladataan …",
        "js_uploadfehler": "Lataus epäonnistui",
    },
    "is": {
        "titel": "RankaPanka — Word, PDF, Quarto eða Markdown í vefsíðu með ritgreiningu",
        "untertitel": "Skjal í Quarto-vefsíðu með ritgreiningu",
        "ueberschrift": "Handritið þitt sem vefsíða, með ritgreiningu",
        "einleitung": (
            "Hladdu upp Word- eða PDF-skjali. Þjónustan skiptir því með <strong>docling</strong>, "
            "býr til <strong>Quarto</strong>-skjal og birtir það sem vefsíðu. Tilbúin Quarto-skjal "
            "(<code>.qmd</code>) eða <strong>Markdown</strong>-skjal (<code>.md</code>) er birt "
            "beint, án skiptingar; Markdown fær Quarto-haus með titli, tungumáli og "
            "greiningarsíu. Viðbótin <strong>quarto-scientific-writing</strong> greinir síðan "
            "textann í vafranum þínum: þú sérð strax hvar má herða málið og uppbygginguna."
        ),
        "s1": (
            "<strong>Skipta.</strong> docling les fyrirsagnir, efnisgreinar, lista, töflur og myndir "
            "úr skjalinu — fyrir <code>.qmd</code> og <code>.md</code> fellur þetta skref niður."
        ),
        "s2": (
            "<strong>Birta.</strong> Quarto gerir úr því vefsíðu; kóðabútar í textanum birtast sem "
            "texti, þeir eru ekki keyrðir."
        ),
        "s3": (
            "<strong>Greina.</strong> Viðbótin merkir staði í textanum og sýnir mælitölur fyrir "
            "hverja efnisgrein og hvern kafla."
        ),
        "ablegen": "Slepptu skjali hér eða smelltu",
        "datei_hinweis": ".docx, .pdf, .qmd eða .md",
        "hochladen": "Hlaða upp",
        "grenzen": (
            "Mörk: að hámarki $max_mb MB, fyrir PDF að hámarki $max_pages síður, geymt í $retention "
            "klukkustundir. Leyfð: .docx, .pdf, .qmd (Quarto) og .md (Markdown)."
        ),
        "oeffnen": "Opna vefsíðu",
        "analyse_titel": "Hvað greiningin sýnir",
        "merkmale": (
            "<li><strong>Merkingar í texta:</strong> langar setningar, þolmynd, varfærnisorð, "
            "nafngervingar, endurtekningar, tengiorð, fylliorð</li>"
            "<li><strong>Skýring á efnisgrein:</strong> orð, setningar, orðaforðafjölbreytni, "
            "þéttleiki þolmyndar, læsileiki</li>"
            "<li><strong>Samantekt á kafla:</strong> stig og þekja efna</li>"
            "<li><strong>Yfirlitskort</strong> með mælitölum um setningar, efnisgreinar, læsileika, "
            "stíl og sönnunargögn</li>"
            "<li><strong>Leit</strong> með reglulegri segð, yfir efnisgreinar eða setningar</li>"
            "<li><strong>Áherslustilling:</strong> smelltu á mælitölu til að sýna aðeins samsvarandi "
            "efnisgreinar</li>"
            "<li><strong>Skýrsla</strong> til niðurhals sem Markdown</li>"
            "<li><strong>Tvítyngt:</strong> enska og portúgalska, greint út frá <code>lang</code> í "
            "haus skjalsins</li>"
        ),
        "ext_titel": "Viðbótin",
        "ext_text": (
            "Greiningin kemur frá <strong>quarto-scientific-writing</strong>, Quarto-síu eftir "
            "Lucas S.B. Jordão (MIT-leyfi)."
        ),
        "ext_demo": "Vefsíða og sýnidæmi: Quarto Scientific Writing Extension",
        "fuss1": (
            "docling &middot; Quarto &middot; quarto-scientific-writing &mdash; ferlið keyrir í "
            "Docker-gámi, greiningin í vafranum þínum."
        ),
        "fuss2": (
            "<strong>Persónuvernd:</strong> Greiningin keyrir í vafranum þínum. Fyrir NLP-prófanir "
            "(einingar, efni, atviksorð, tíðir) hleður viðbótin <code>compromise.js</code> "
            "sjálfgefið frá <code>cdn.jsdelivr.net</code>; IP-tala þín sendist til CDN, textinn "
            "verður eftir í vafranum þínum. Lýst í kaflanum „Privacy &amp; network” í "
            '<a href="https://github.com/lsbjordao/quarto-scientific-writing#privacy--network" '
            'target="_blank" rel="noopener">README viðbótarinnar</a>.'
        ),
        "js_datei": ".docx, .pdf, .qmd eða .md",
        "js_fertig": "Búið.",
        "js_fehler": "Mistókst: ",
        "js_unbekannt": "ókunnug villa",
        "js_arbeit": "Er að vinna …",
        "js_hochladen": "Hleð upp …",
        "js_uploadfehler": "Upphleðsla mistókst",
    },
}


def sprache_waehlen(accept_language: str | None) -> str:
    """Sprache nach ``Accept-Language`` wählen; unbekannt oder leer ergibt Englisch.

    Gewertet wird der erste Untertag (``de-CH`` → ``de``); ``no`` und ``nn`` fallen auf
    Norwegisch Bokmål (``nb``) zurück. ``q``-Werte ordnen die Wünsche.
    """
    if not accept_language:
        return STANDARD
    eintraege: list[tuple[float, int, str]] = []
    for stelle, teil in enumerate(accept_language.split(",")):
        stuecke = teil.strip().split(";")
        tag = stuecke[0].strip().lower()
        if not tag or tag == "*":
            continue
        gewicht = 1.0
        for stueck in stuecke[1:]:
            schluessel, _, wert = stueck.strip().partition("=")
            if schluessel.strip().lower() == "q":
                try:
                    gewicht = float(wert)
                except ValueError:
                    gewicht = 0.0
        if gewicht <= 0:
            continue
        eintraege.append((-gewicht, stelle, tag))
    for _, _, tag in sorted(eintraege):
        basis = tag.split("-")[0]
        if basis in ("no", "nn"):
            basis = "nb"
        if basis in TEXTE:
            return basis
    return STANDARD


def texte(lang: str) -> dict[str, str]:
    """Texte einer Sprache; unbekannte Kürzel ergeben Englisch."""
    return TEXTE.get(lang, TEXTE[STANDARD])


STARTSEITE = Template(
    """<!doctype html>
<html lang="$lang">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$titel</title>
<style>
  :root {
    --tinte: #1b1f23;
    --leise: #5a6470;
    --linie: #d9dee4;
    --flaeche: #ffffff;
    --grund: #f4f6f8;
    --akzent: #1f6e63;
    --akzent-hell: #e7f1ef;
  }
  * { box-sizing: border-box; }
  [hidden] { display: none !important; }
  body {
    margin: 0;
    font-family: ui-sans-serif, system-ui, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: var(--tinte);
    background: linear-gradient(180deg, #e9f1ef 0, var(--grund) 26rem);
    line-height: 1.55;
  }
  .kopf { padding: 1.4rem 1.5rem 0; }
  .kopf-inhalt { max-width: 70rem; margin: 0 auto; display: flex; gap: 0.9rem;
                 flex-wrap: wrap; align-items: baseline; }
  .marke { font-weight: 700; font-size: 1.1rem; letter-spacing: -0.01em; color: var(--akzent); }
  .kopf-zeile { color: var(--leise); font-size: 0.88rem; }
  .raster { display: grid; grid-template-columns: minmax(0, 1.08fr) minmax(0, 0.92fr);
            gap: 2.2rem; max-width: 70rem; margin: 0 auto; padding: 0 1.5rem 3rem;
            align-items: start; }
  h1 { font-size: clamp(1.7rem, 3.2vw, 2.4rem); line-height: 1.15; letter-spacing: -0.02em;
       margin: 1.4rem 0 0.8rem; text-wrap: balance; }
  .lead { font-size: 1.05rem; color: #303842; margin: 0 0 1.4rem; }
  .schritte { list-style: none; padding: 0; margin: 0 0 1.8rem; display: grid; gap: 0.6rem; }
  .schritte li { display: flex; gap: 0.8rem; align-items: flex-start; background: var(--flaeche);
                 border: 1px solid var(--linie); border-radius: 10px; padding: 0.65rem 0.9rem;
                 font-size: 0.95rem; }
  .nummer { flex: 0 0 auto; width: 1.6rem; height: 1.6rem; border-radius: 50%;
            background: var(--akzent-hell); color: var(--akzent); display: grid;
            place-items: center; font-weight: 700; font-size: 0.82rem; }
  form { display: flex; gap: 0.7rem; flex-wrap: wrap; align-items: stretch; }
  .datei { position: relative; flex: 1 1 16rem; display: flex; align-items: center; gap: 0.8rem;
           background: var(--flaeche); border: 1.5px dashed #a9b4bf; border-radius: 12px;
           padding: 0.85rem 1rem; cursor: pointer;
           transition: border-color 0.15s, background 0.15s; }
  .datei:hover, form.darueber .datei { border-color: var(--akzent);
                                       background: var(--akzent-hell); }
  .datei:focus-within { outline: 2px solid var(--akzent); outline-offset: 2px; }
  .datei input { position: absolute; width: 1px; height: 1px; opacity: 0; }
  .datei-symbol { font-size: 1.3rem; color: var(--akzent); line-height: 1; }
  .datei-text { display: flex; flex-direction: column; min-width: 0; }
  .datei-text strong { font-size: 0.95rem; word-break: break-word; }
  .datei-name { color: var(--leise); font-size: 0.85rem; word-break: break-all; }
  button { background: var(--akzent); color: #fff; border: 0; border-radius: 10px;
           padding: 0.8rem 1.3rem; font: inherit; font-weight: 600; cursor: pointer; }
  button:disabled { opacity: 0.55; cursor: progress; }
  .grenzen { color: var(--leise); font-size: 0.85rem; margin: 0.7rem 0 0.2rem; }
  #meldung { min-height: 1.4rem; margin: 0.8rem 0 0.4rem; font-weight: 500; }
  .knopf { display: inline-block; background: var(--akzent-hell); color: var(--akzent);
           border: 1px solid var(--akzent); border-radius: 10px; padding: 0.65rem 1.2rem;
           font-weight: 600; text-decoration: none; }
  .seite { display: grid; gap: 1.1rem; padding-top: 1.4rem; }
  .karte { background: var(--flaeche); border: 1px solid var(--linie); border-radius: 14px;
           padding: 1.2rem 1.3rem;
           box-shadow: 0 1px 2px rgba(16, 24, 32, 0.05), 0 10px 26px -20px rgba(16, 24, 32, 0.4); }
  .karte h2 { font-size: 0.82rem; margin: 0 0 0.8rem; letter-spacing: 0.08em;
              text-transform: uppercase; color: var(--akzent); }
  .karte p { margin: 0 0 0.8rem; font-size: 0.93rem; }
  .merkmale { margin: 0; padding-left: 1.1rem; display: grid; gap: 0.45rem; font-size: 0.92rem; }
  .verweise { list-style: none; margin: 0; padding: 0; display: grid; gap: 0.5rem;
              font-size: 0.93rem; }
  .verweise a { color: var(--akzent); word-break: break-word; }
  .fuss { max-width: 70rem; margin: 0 auto; padding: 1rem 1.5rem 2.4rem; color: var(--leise);
          font-size: 0.82rem; border-top: 1px solid var(--linie); }
  .fuss p { margin: 0 0 0.5rem; max-width: 58rem; }
  .fuss p:last-child { margin-bottom: 0; }
  .fuss a { color: var(--akzent); }
  @media (max-width: 820px) {
    .raster { grid-template-columns: 1fr; gap: 1.6rem; }
    .fuss { margin: 0 1.5rem; padding-left: 0; padding-right: 0; }
  }
</style>
</head>
<body>
<header class="kopf">
  <div class="kopf-inhalt">
    <span class="marke">RankaPanka</span>
    <span class="kopf-zeile">$untertitel</span>
  </div>
</header>
<main class="raster">
  <section>
    <h1>$ueberschrift</h1>
    <p class="lead">$einleitung</p>

    <ol class="schritte">
      <li><span class="nummer" aria-hidden="true">1</span>
        <span>$s1</span></li>
      <li><span class="nummer" aria-hidden="true">2</span>
        <span>$s2</span></li>
      <li><span class="nummer" aria-hidden="true">3</span>
        <span>$s3</span></li>
    </ol>

    <form id="form">
      <label class="datei" for="datei">
        <input type="file" id="datei" name="file" accept=".docx,.pdf,.qmd,.md,.markdown" required>
        <span class="datei-symbol" aria-hidden="true">&#8682;</span>
        <span class="datei-text">
          <strong>$ablegen</strong>
          <span class="datei-name" id="dateiname">$datei_hinweis</span>
        </span>
      </label>
      <button type="submit" disabled>$hochladen</button>
    </form>
    <p class="grenzen">$grenzen</p>
    <p id="meldung" role="status" aria-live="polite"></p>
    <p><a id="link" class="knopf" href="#" hidden>$oeffnen</a></p>
  </section>

  <aside class="seite">
    <section class="karte">
      <h2>$analyse_titel</h2>
      <ul class="merkmale">$merkmale</ul>
    </section>

    <section class="karte">
      <h2>$ext_titel</h2>
      <p>$ext_text</p>
      <ul class="verweise">
        <li><a href="https://github.com/lsbjordao/quarto-scientific-writing" target="_blank"
        rel="noopener">GitHub: lsbjordao/quarto-scientific-writing</a></li>
        <li><a href="https://lsbjordao.github.io/quarto-scientific-writing/" target="_blank"
        rel="noopener">$ext_demo</a></li>
      </ul>
    </section>
  </aside>
</main>
<footer class="fuss">
  <p>$fuss1</p>
  <p>$fuss2</p>
</footer>
<script>
const T = $js_texte;
const form = document.getElementById("form");
const meldung = document.getElementById("meldung");
const link = document.getElementById("link");
const datei = document.getElementById("datei");
const dateiname = document.getElementById("dateiname");
const knopf = form.querySelector("button");

datei.addEventListener("change", function () {
  dateiname.textContent = datei.files.length ? datei.files[0].name : T.datei;
  knopf.disabled = !datei.files.length;
});

["dragenter", "dragover"].forEach(function (name) {
  form.addEventListener(name, function (ereignis) {
    ereignis.preventDefault();
    form.classList.add("darueber");
  });
});
["dragleave", "drop"].forEach(function (name) {
  form.addEventListener(name, function (ereignis) {
    ereignis.preventDefault();
    form.classList.remove("darueber");
  });
});
form.addEventListener("drop", function (ereignis) {
  if (ereignis.dataTransfer.files.length) {
    datei.files = ereignis.dataTransfer.files;
    datei.dispatchEvent(new Event("change"));
  }
});

async function frage(url) {
  const antwort = await fetch(url);
  const daten = await antwort.json();
  if (daten.state === "done") {
    link.href = daten.site_url;
    link.hidden = false;
    meldung.textContent = T.fertig;
    knopf.disabled = !datei.files.length;
    return;
  }
  if (daten.state === "failed") {
    meldung.textContent = T.fehler + (daten.error || T.unbekannt);
    knopf.disabled = !datei.files.length;
    return;
  }
  meldung.textContent = T.arbeit;
  setTimeout(function () { frage(url); }, 2000);
}

form.addEventListener("submit", async function (ereignis) {
  ereignis.preventDefault();
  link.hidden = true;
  meldung.textContent = T.hochladen;
  knopf.disabled = true;
  const antwort = await fetch("/api/jobs", { method: "POST", body: new FormData(form) });
  const daten = await antwort.json();
  if (!antwort.ok) {
    meldung.textContent = daten.detail || T.uploadfehler;
    knopf.disabled = false;
    return;
  }
  frage(daten.status_url);
});
</script>
</body>
</html>
"""
)


def seiten_html(settings: Settings, lang: str) -> str:
    """HTML der Startseite in der gewählten Sprache, mit den geltenden Grenzen."""
    t = texte(lang)
    js = {
        "datei": t["js_datei"],
        "fertig": t["js_fertig"],
        "fehler": t["js_fehler"],
        "unbekannt": t["js_unbekannt"],
        "arbeit": t["js_arbeit"],
        "hochladen": t["js_hochladen"],
        "uploadfehler": t["js_uploadfehler"],
    }
    grenzen = {
        "max_mb": settings.max_upload_mb,
        "max_pages": settings.max_pages,
        "retention": settings.retention_hours,
    }
    werte = {
        schluessel: Template(wert).substitute(grenzen) if "$" in wert else wert
        for schluessel, wert in t.items()
    }
    werte.update(lang=lang, js_texte=json.dumps(js, ensure_ascii=False))
    return STARTSEITE.substitute(werte)
