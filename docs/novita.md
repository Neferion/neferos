# Novità di NeferOS

**Italiano** · [English](en/changelog.md)

Che cosa cambia da una versione all'altra. Se hai già NeferOS arriva tutto da solo, con gli aggiornamenti: non serve scaricare di nuovo la ISO.

## 1.0 RC 2

*In arrivo il 9 gennaio 2027*

La seconda candidata. Chi ha scelto il canale *Di prova* ha già tutto. Dopo viene la RC 3, e poi la 1.0: vedi [Piani futuri](piani.md).

### Nuovo

- **WhiteSur, l'altro aspetto.** Finestre grigie o bianche, con i pulsanti tondi rosso, giallo e verde, e le sue icone: cartelle azzurre e programmi nel riquadro arrotondato. Si sceglie nel Portale, e si torna a NeferOS quando vuoi. Il tema è di [Vince Liuice](https://github.com/vinceliuice/WhiteSur-kde).
- **La barra come su Windows, a chi la vuole.** Al primo accesso NeferOS chiede se vuoi la sua, in alto e con il dock, o una sola in basso con il menu a sinistra. Con quella anche i pulsanti delle finestre sono come su Windows. Poi si cambia nel Portale, sotto *Aspetto*. Solo nella versione KDE. Vedi [Barra come su Windows](README.md#barra-come-su-windows).
- **Si aggiorna mentre la installi.** Prima dell'installatore c'è la pagina Internet: con il cavo vai avanti, con il Wi-Fi scegli la rete e scrivi la password. Gli aggiornamenti del sistema e dei programmi arrivano alla fine dell'installazione, e al primo avvio il PC è già a posto. Se la rete cade, o se hai fretta e li salti, parte lo stesso. Vedi [Installare su un PC](iso.md#installare-su-un-pc).
- **Le icone sul desktop, come su Windows.** Questo PC, i tuoi file, le cartelle, il cestino, il Gaming Center: nel Portale, sotto *Aspetto*, scegli quali tenere. Su KDE le sposti dove vuoi. Di partenza il desktop resta vuoto. Vedi [Icone sul desktop](README.md#icone-sul-desktop).
- **Questo PC.** Una pagina del Portale con i dischi, lo spazio che resta e le cartelle.
- **Gli aggiornamenti hanno la loro pagina nel Portale.** Si cercano, si scaricano e si applicano da lì, con l'anello che si riempie. Quando la versione nuova è pronta ti chiede se riavviare, e se nel frattempo fai altro ti arriva una notifica. Ci sono anche il canale, gli automatici e il ritorno alla versione precedente. Vedi [Aggiornamenti](README.md#aggiornamenti).
- **L'edizione giusta per la scheda video.** Chi installa con la ISO di un'altra scheda non resta più con i driver sbagliati: quella giusta arriva mentre si installa, se c'è Internet, o con il primo aggiornamento. Chi ha già installato la prende dal Portale.
- **Segnalare un problema è più semplice.** Dal Portale, in *Aiuto*, copi il rapporto del PC e apri il modulo su GitHub. Nello stesso modo puoi lasciare un feedback o proporre un'idea.
- **Portatili:** l'icona della batteria mostra anche la percentuale.

### Più veloce

- **Gli shader non si rifanno a ogni avvio.** Il driver può tenerne da parte fino a 10 GB invece di 1 o poco più: i giochi grossi smettono di andare a scatti ogni volta per rifarli.
- **Un download non inceppa più il gioco.** Mentre qualcosa scrive tanto sul disco, un gioco che carica aspetta meno: le attese che si notano sono quasi la metà.
- **Steam trova subito i giochi sugli altri dischi.** Su KDE i dischi arrivavano 5 secondi dopo la schermata di accesso, e adesso sono pronti prima.

### Più sicuro

- **Le immagini di NeferOS sono firmate.** Chiunque può controllare che un aggiornamento venga davvero da noi: [ecco come](progetto.md#firma). Più avanti lo farà il PC da solo.
- **La password del Wi-Fi resta solo dove serve.** Se sceglievi la rete durante l'installazione, l'installatore la scriveva anche nei suoi file di log, che può leggere solo un amministratore. Adesso non succede più, e dai PC già installati sparisce da sola.
- **Controlli più severi su quello che si scarica.** XLM, ReShade e i filtri di Final Fantasy XIV sono versioni precise, verificate prima di usarle. GE-Proton arriva due giorni dopo l'uscita: se una versione ha un guaio, di solito la ritirano prima.

### Corretto

- **«NeferOS è aggiornato» adesso è vero.** Il Portale lo diceva anche senza rete, o dopo un aggiornamento interrotto a metà. E a volte *Cerca adesso* continuava a cercare all'infinito.
- **Due account di Steam sullo stesso PC:** *Rimetti com'era* poteva dare a uno le opzioni di avvio dell'altro.
- **Menu all'accensione:** bastava un disco dei dati protetto con BitLocker, e Windows non compariva più da solo nel menu. Adesso conta soltanto il disco di Windows.
- Se hai modificato a mano l'aspetto delle app GTK o i pulsanti delle finestre, un aggiornamento non te li cambia più.
- **GNOME:** cambiare tema dal Portale poteva bloccare la scrivania.
- *Desktop pulito*, che toglie le icone messe da Steam, in italiano non trovava la cartella.
- Se mentre installavi un programma partiva l'aggiornamento automatico, al programma potevano mancare i pezzi per vedere i video. Adesso il Gaming Center se ne accorge e li rimette.
- **GeForce NOW con le schede Intel, e con le AMD meno recenti:** il Gaming Center credeva che non bastassero, e al posto del programma di NVIDIA apriva il browser. Adesso parte il programma, e nel browser ci vai solo se lo scegli tu.
- **Le finestre ingrandite arrivano negli angoli dello schermo.** In Bazaar, nel Portale e in molte altre app gli angoli restavano tondi, e dietro si vedeva lo sfondo.

### Da sapere

- La versione KDE gira su due PC veri: uno fisso con una RTX 4090 e un portatile con la scheda video Intel. Il resto è provato in macchine virtuali.

## 1.0 RC 1

*30 dicembre 2026*

La prima versione che si scarica dal sito. «RC» vuol dire candidata: è quasi la 1.0, e serve a trovare quello che non va.

### Nuovo

- **NeferOS o Windows, all'accensione.** Se sul PC ci sono tutti e due, un menu chiede quale avviare. Da NeferOS si passa di là con *Riavvia in Windows*.
- **Anche in inglese.** Installatore, Portale, Gaming Center, guida ai giochi, avvisi e comandi seguono la lingua del sistema.
- **Lo stabile si aggiorna da solo** ogni sabato, KDE e GNOME, e solo con una versione che ha superato le prove.
- **Icone nuove.** Quelle di sistema, le cartelle e il cestino sono modellate in 3D per NeferOS. I programmi degli altri tengono la loro, quella ufficiale.
- **Nel Portale** accanto a ogni voce si legge l'impostazione attuale.
- **Nel Gaming Center** arrivano le mod, Copilot e altri programmi. La scheda di un gioco di Steam dice anche quante ore ci hai passato e quanto spazio occupa.

### Corretto

Trovato installandola su un PC vero, il 29 dicembre, e nelle prove dopo.

- La tastiera italiana non si poteva scegliere, perché l'installatore lasciava sbagliate le etichette di sicurezza di alcuni file. Chi aveva installato prima se le ritrova a posto da solo.
- Il PC si addormentava dopo un quarto d'ora anche con la corrente attaccata, e fermava i download.
- Su certi PC, scegliere Windows dal menu all'accensione poteva lasciare lo schermo nero.
- Un'installazione dal Gaming Center poteva fermarsi, se nel frattempo partiva l'aggiornamento automatico. Adesso riprende da sola.
- Il correttore ortografico c'era solo in inglese.
- Su certe reti il PC prendeva il nome deciso dal router.

### Da sapere

- Su un PC vero ha girato solo la versione KDE, con una RTX 4090. Il resto è provato in macchine virtuali.
- Le immagini non sono ancora firmate.
- I difetti che conosciamo, e come aggirarli, sono in [Se qualcosa non va](README.md#se-qualcosa-non-va).

## Versioni di prova

*Dal 23 al 29 dicembre 2026*

Come è nata, un giorno alla volta.

- **23 dicembre:** la prima versione, con la barra in alto e il dock.
- **24 dicembre:** i temi Notte e Giorno, l'eclisse, i giochi sui core con la 3D V-Cache, gli aggiornamenti che aspettano chi gioca. La sera arriva il Gaming Center.
- **25 dicembre:** la gestione attività con `Ctrl + Maiusc + Esc`, e NeferOS GNOME.
- **26 dicembre:** le prime ISO e la guida ai giochi.
- **27 dicembre:** il pulsante *Prepara*, il Portale NeferOS e la schermata di avvio.
- **28 dicembre:** l'installazione accanto a Windows, anche sullo stesso disco, e l'installatore che dice quanto manca.
- **29 dicembre:** NeferOS gira per la prima volta su un PC vero.
