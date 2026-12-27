/* Mentre si installa mette in fondo alla pagina il riquadro con lo stato e la console, che e' neferos-stato.html.
   Sta in una cornice sua: se li' si rompe qualcosa l'installatore non se ne accorge, e la pagina resta quella di sempre. */
setInterval(() => {
    try {
        const rotta = document.getElementById("critical-error-bz-report-modal");
        let cornice = document.getElementById("neferos-stato");
        if (!cornice) {
            if (!document.querySelector(".anaconda-screen-progress-status"))
                return;
            cornice = document.createElement("iframe");
            cornice.id = "neferos-stato";
            cornice.title = "Stato dell'installazione";
            cornice.src = "neferos-stato.html";
            document.body.append(cornice);
        }
        const dentro = cornice.contentWindow.neferos;
        const vivo = Boolean(dentro?.vivo);
        document.body.classList.toggle("neferos-stato", vivo);
        document.body.classList.toggle("neferos-grande", vivo && (dentro.grande || Boolean(rotta)));
        if (!vivo)
            return;
        // Se l'installatore si ferma, la spiegazione e' quella del riquadro. Il pulsante per uscire resta il suo
        dentro.guasto = rotta ? document.getElementById("critical-error-bz-report-modal-details")?.innerText || "?" : "";
        if (dentro.chiudi && rotta) {
            dentro.chiudi = false;
            rotta.querySelector("footer button:last-of-type").click();
        }
    } catch {
        document.body.classList.remove("neferos-stato", "neferos-grande");
    }
}, 400);
