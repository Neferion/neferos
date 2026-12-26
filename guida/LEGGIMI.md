# Guida ai giochi di NeferOS

`guida.json.gz` è il file che il Gaming Center scarica per dire come far partire ogni gioco. Lo ricostruisce ogni giorno un'azione di GitHub, partendo da fonti aperte: il programma e le regole sono nella cartella [`guida`](https://github.com/Neferion/neferos/tree/main/guida) del ramo principale.

Questo ramo contiene solo il risultato, e ogni volta viene riscritto da capo.

## Da dove vengono i dati

- **[ProtonDB](https://www.protondb.com):** le segnalazioni di chi gioca, dalle [esportazioni pubbliche](https://github.com/bdefore/protondb-data) che escono circa una volta al mese. Contiene informazioni di ProtonDB, rese disponibili con la [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/1-0/).
- **[AreWeAntiCheatYet](https://areweanticheatyet.com):** lo stato degli anti-cheat su Linux, licenza MIT.
- **[Proton](https://github.com/ValveSoftware/Proton) di Valve, e il suo wiki:** le opzioni che legge oggi, e i giochi che ha appena sistemato.
- **[umu-protonfixes](https://github.com/Open-Wine-Components/umu-protonfixes):** i giochi con una correzione su misura in GE-Proton, licenza BSD.

Delle segnalazioni restano solo i conteggi: nessun testo, nessun nome, nessun dettaglio dei PC.

`guida.json.gz` è una base di dati derivata da quella di ProtonDB, e si può usare con la stessa licenza: **ODbL 1.0**.

NeferOS non è affiliato a ProtonDB, Valve o agli altri progetti citati.
