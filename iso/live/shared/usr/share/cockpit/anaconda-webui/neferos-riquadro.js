/* Il riquadro in fondo all'installatore: che cosa sta facendo, quanto manca, e la console con tutto quello che succede.
   I dati arrivano una riga alla volta da /usr/libexec/neferos-installazione, che guarda e non tocca niente. */
"use strict";

const RIGHE = 2000;
const pezzo = (nome) => document.getElementById(nome);
// Quello che legge neferos-stato.js, dalla pagina dell'installatore
window.neferos = { vivo: false, grande: false, chiudi: false, guasto: "" };

// La lingua e' quella scelta nella prima pagina dell'installatore: italiano, e per tutte le altre inglese
const italiano = /^it/.test(localStorage.getItem("cockpit.lang") || parent.document.documentElement.lang);
const dico = (frase, inglese) => italiano ? frase : inglese;
document.documentElement.lang = dico("it", "en");
for (const scritta of document.querySelectorAll("[data-en]"))
    scritta.textContent = dico(scritta.textContent, scritta.dataset.en);
for (const [nome, frase, inglese] of [
    ["barra", "Avanzamento", "Progress"],
    ["righe", "Tutto quello che l'installatore sta facendo", "Everything the installer is doing"],
])
    pezzo(nome).setAttribute("aria-label", dico(frase, inglese));
if (!italiano)
    Object.assign(document.querySelector("#guida img"), { src: "neferos-guida-en.svg", alt: "QR code of the NeferOS guide" });

let ultimo = Date.now();
let dati = {};

// La console segue l'ultima riga, finche' non si torna indietro a leggere
let segue = true;
const infondo = () => { if (segue) pezzo("righe").scrollTop = pezzo("righe").scrollHeight };
pezzo("righe").addEventListener("scroll", () => {
    const { scrollHeight, scrollTop, clientHeight } = pezzo("righe");
    segue = scrollHeight - scrollTop - clientHeight < 30;
});
new ResizeObserver(infondo).observe(pezzo("righe"));

function aggiungi(righe) {
    const console = pezzo("righe");
    for (const [ora, tipo, testo] of righe) {
        const riga = document.createElement("div");
        const quando = document.createElement("time");
        quando.textContent = ora;
        riga.className = tipo;
        riga.append(quando, testo);
        console.append(riga);
    }
    while (console.childElementCount > RIGHE)
        console.firstElementChild.remove();
    infondo();
}

function mostra(nuovi) {
    dati = { ...dati, ...nuovi };
    ultimo = Date.now();
    for (const nome of ["titolo", "spiega", "resta", "numeri", "orario"])
        pezzo(nome).textContent = dati[nome] ?? "";
    // Si puo' rompere la finestra dell'installatore mentre l'installazione, sotto, continua: si dice com'e'
    const finita = dati.stato === "errore" || dati.stato === "fatto";
    if (window.neferos.guasto && !finita)
        pezzo("spiega").textContent = dico("La finestra dell'installatore ha avuto un problema, ma l'installazione continua. Lasciala finire.",
                                          "The installer window had a problem, but the installation is still running. Let it finish.");
    pezzo("fondo").hidden = !(window.neferos.guasto && finita);
    const quanto = Math.max(0, Math.min(100, dati.percento ?? 0));
    pezzo("percento").textContent = dati.stato === "errore" ? "" : `${Math.floor(quanto)}%`;
    pezzo("barra").firstElementChild.style.inlineSize = `${quanto}%`;
    pezzo("barra").setAttribute("aria-valuenow", Math.floor(quanto));
    document.body.dataset.stato = dati.stato ?? "corso";
    document.body.dataset.avviso = Boolean(dati.avviso);
    const passi = dati.passi ?? [];
    pezzo("passi").hidden = !passi.length;
    pezzo("passi").replaceChildren(...passi.map((testo) => {
        const voce = document.createElement("li");
        voce.textContent = testo;
        return voce;
    }));
    pezzo("guida").hidden = !dati.guida;
    pezzo("salta").hidden = !dati.salta;
    // Quando il programma riparte racconta tutto dall'inizio
    if (nuovi.primo)
        pezzo("righe").replaceChildren();
    if (nuovi.righe?.length)
        aggiungi(nuovi.righe);
    window.neferos.vivo = true;
}

pezzo("copia").addEventListener("click", async () => {
    const tasto = pezzo("copia");
    const testo = [...pezzo("righe").children].map((riga) => `${riga.firstChild.textContent} ${riga.lastChild.textContent}`).join("\n");
    try {
        await navigator.clipboard.writeText(testo);
        tasto.textContent = dico("Copiato", "Copied");
    } catch {
        getSelection().selectAllChildren(pezzo("righe"));
        tasto.textContent = document.execCommand("copy") ? dico("Copiato", "Copied") : dico("Premi Ctrl+C", "Press Ctrl+C");
    }
    setTimeout(() => { tasto.textContent = dico("Copia tutto", "Copy all") }, 2500);
});

pezzo("grande").addEventListener("click", () => {
    window.neferos.grande = !window.neferos.grande;
    pezzo("grande").textContent = window.neferos.grande ? dico("Riduci", "Shrink") : dico("Ingrandisci", "Expand");
});

pezzo("chiudi").addEventListener("click", () => { window.neferos.chiudi = true });
// Lo legge neferos-aggiorna
pezzo("salta").addEventListener("click", () => { cockpit.spawn(["touch", "/run/neferos-aggiorna.salta"]) });

function ascolta() {
    let avanzo = "";
    const programma = cockpit.spawn(["/usr/libexec/neferos-installazione"], { err: "ignore", environ: [`LANGUAGE=${dico("it", "en")}`] });
    programma.stream((testo) => {
        const righe = (avanzo + testo).split("\n");
        avanzo = righe.pop();
        for (const riga of righe) {
            try {
                mostra(JSON.parse(riga));
            } catch (errore) {
                console.warn("Riga che non capisco", errore);
            }
        }
    });
    // Se si ferma prima della fine si riprova. Se non risponde piu' nessuno, si riapre tutto il riquadro
    const ancora = () => Date.now() - ultimo > 15000 ? location.reload() : setTimeout(ascolta, 3000);
    programma.then(ancora, ancora);
}

setInterval(() => {
    if (Date.now() - ultimo > 20000)
        window.neferos.vivo = false;
}, 1000);

// Mentre si installa il PC puo' rispondere tardi: la linea non va chiusa per questo
cockpit.transport.wait(() => cockpit.hint("ignore_transport_health_check", { data: true }));
ascolta();
