// Il sito di NeferOS: la ricerca dei giochi con l'anello intorno all'eclisse, il campo dei mille rombi e la scelta della ISO.
// Senza JavaScript la pagina si legge lo stesso, e le ISO si trovano dalla guida.
{
  const $ = (id) => document.getElementById(id), it = document.documentElement.lang === 'it', su = document.currentScript.dataset.su
  const T = it ? {
    stati: ['Gira', 'Con un accorgimento', 'Fa i capricci', 'Di solito non gira', "Bloccato dall'anti-cheat", 'Da soli sì, online no', "L'online non dovrebbe andare", 'Giocabile da poco', 'Se ne sa poco'],
    quasi: 'Gira quasi sempre', con: 'Con ', funziona: (s, t) => s ? `Funziona a ${s} giocator${s === 1 ? 'e' : 'i'} su ${t}.` : `Non funziona a nessuno dei ${t} che l'hanno provato.`,
    niente: 'Non devi toccare niente.', linux: 'Su Linux funziona.', colpo: 'Non sempre al primo colpo.', serve: (p) => `Gli serve ${p}, e in NeferOS lo mette il pulsante Prepara.`,
    chiede: "Gli serve un'impostazione, e la guida di NeferOS ti dice quale.", tentativi: 'Preparati a qualche tentativo.',
    blocco: 'Il suo anti-cheat non accetta Linux, e nessuna impostazione lo cambia.', solo: "Da soli si gioca. L'online lo blocca il suo anti-cheat.",
    online: 'Il suo anti-cheat su Linux non funziona. Se ha una parte da giocare da soli, quella può andare.', nuovo: "Valve l'ha sistemato da poco.",
    pochi: "L'hanno provato in pochi.", nessuno: "Nessuno ha raccontato com'è su Linux. La maggior parte dei giochi parte da sola.",
    cerco: 'Carico i giochi.', vuoto: (q) => `Nessun gioco si chiama «${q}». Prova con una parola sola.`, rete: 'I giochi non si sono caricati. Controlla la rete e riprova.',
    vm: 'In una macchina virtuale va bene questa, anche se il tuo PC ha una Nvidia.', punto: ',',
    github: 'Per ora sta su GitHub, e per scaricarla serve un account.', fatta: (g) => `Fatta il ${g}, e provata installandola in un PC virtuale.`
  } : {
    stati: ['Runs', 'With a tweak', 'Acts up', "Usually doesn't run", 'Blocked by its anti-cheat', 'Alone yes, online no', "Online shouldn't work", 'Playable since recently', 'Little is known'],
    quasi: 'Runs almost always', con: 'With ', funziona: (s, t) => s ? `Works for ${s} player${s === 1 ? '' : 's'} out of ${t}.` : `Works for none of the ${t} who tried it.`,
    niente: "You don't have to touch anything.", linux: 'It works on Linux.', colpo: 'Not always at the first attempt.', serve: (p) => `It needs ${p}, and in NeferOS the Set up button takes care of it.`,
    chiede: 'It needs a setting, and the NeferOS guide tells you which.', tentativi: 'Be ready for a few attempts.',
    blocco: "Its anti-cheat doesn't accept Linux, and no setting changes that.", solo: 'You can play alone. Its anti-cheat blocks online play.',
    online: "Its anti-cheat doesn't work on Linux. If there is a part to play alone, that may work.", nuovo: 'Valve fixed it recently.',
    pochi: 'Only a few have tried it.', nessuno: 'Nobody has told what it is like on Linux. Most games start without any help.',
    cerco: 'Loading the games.', vuoto: (q) => `No game is called "${q}". Try a single word.`, rete: "The games didn't load. Check your connection and try again.",
    vm: 'In a virtual machine this is the right one, even if your PC has an Nvidia card.', punto: '.',
    github: "For now it's on GitHub, and you need an account to download it.", fatta: (g) => `Made on ${g}, and tested by installing it in a virtual PC.`
  }
  const PROTON = ['', 'GE-Proton', 'Proton Experimental', 'DW-Proton', it ? 'un Proton più vecchio' : 'an older Proton']
  const [BENE, MANO, CAPRICCI, NO, BLOCCO, SOLO, ONLINE, NUOVO] = [0, 1, 2, 3, 4, 5, 6, 7]   // l'ultimo, 8, vuol dire che se ne sa poco

  const breve = ([, stato, , , come]) => stato !== MANO ? T.stati[stato] : PROTON[come] ? T.con + PROTON[come] : come === 6 ? T.stati[MANO] : T.quasi
  const lungo = ([, stato, si, tutti, come]) => {
    const conti = tutti ? T.funziona(si, tutti) + ' ' : ''
    switch (stato) {
      case BENE: return tutti ? conti + T.niente : T.linux
      case MANO: return conti + (PROTON[come] ? T.serve(PROTON[come]) : come === 6 ? T.chiede : T.colpo)
      case CAPRICCI: return conti + T.tentativi
      case NO: return conti.trim()
      case BLOCCO: return T.blocco
      case SOLO: return T.solo
      case ONLINE: return T.online
      case NUOVO: return T.nuovo
      default: return tutti ? conti + T.pochi : T.nessuno
    }
  }
  // Pieno se gira, a metà se vuole una mano, vuoto se no: sono i tre pulsanti delle finestre di NeferOS
  const quanto = (stato) => stato === BENE ? 1 : stato === MANO || stato === NUOVO ? .5 : 0
  const rombo = (stato) => {
    const pieno = quanto(stato), colore = !pieno ? '#7f8cc4' : '#ffc470', s = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
    s.setAttribute('viewBox', '-10 -10 20 20'); s.setAttribute('aria-hidden', 'true')
    for (const [forma, riempi] of [['M0-8 8 0 0 8-8 0Z', pieno === 1 ? colore : 'none'], ['M8 0 0 8-8 0Z', pieno === .5 ? colore : 'none']]) {
      const p = document.createElementNS(s.namespaceURI, 'path'); p.setAttribute('d', forma); p.setAttribute('fill', riempi)
      if (forma.startsWith('M0')) { p.setAttribute('stroke', colore); p.setAttribute('stroke-width', '2') }
      s.append(p)
    }
    return s
  }

  // --- L'anello: 72 rombi, come quelli che all'accensione contano i secondi. Qui dicono a quanti giocatori funziona
  const TACCHE = 72, anello = $('anello'), sole = anello.parentElement, tacche = []
  for (let n = 0; n < TACCHE; n++) {
    const p = document.createElementNS('http://www.w3.org/2000/svg', 'path')
    p.setAttribute('d', 'M0-15 8 0 0 15-8 0Z'); p.setAttribute('transform', `translate(1080 1080) rotate(${n * 360 / TACCHE}) translate(0 -566)`)
    anello.append(p); tacche.push(p)
  }
  const accendi = ([, stato, si, tutti]) => {
    const quante = stato === BLOCCO || stato === ONLINE ? 0 : tutti ? Math.round(si / tutti * TACCHE) : stato === BENE ? TACCHE : 0
    tacche.forEach((p, n) => { p.style.transitionDelay = `${Math.abs(n - (tacche.accese ?? 0)) * 6}ms`; p.classList.toggle('acceso', n < quante) })
    tacche.accese = quante
    sole.classList.toggle('spento', stato === BLOCCO || stato === ONLINE)
  }

  // --- La ricerca, con le stesse regole del Gaming Center
  const casella = $('gioco'), elenco = $('elenco'), dettaglio = $('dettaglio'), ALIAS = JSON.parse($('alias').textContent), ESEMPI = JSON.parse($('esempi').textContent)
  let giochi, arrivano, trovati = ESEMPI, scelto = 0
  const semplice = (t) => t.replace(/'/g, '').normalize('NFKD').replace(/[^\x00-\x7f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim()
  const carica = () => arrivano ??= fetch(su + 'giochi.json').then((r) => { if (!r.ok) throw r.status; return r.json() }).then((righe) => { giochi = righe.map((g) => [` ${semplice(g[0])} `, g]) })
    .catch((errore) => { arrivano = undefined; throw errore })
  const cerca = (testo) => {
    testo = semplice(testo); testo = ALIAS[testo] ?? testo.split(' ').map((p) => ALIAS[p] ?? p).join(' ')
    if (testo.length < 2) return ESEMPI
    const parole = testo.split(' '), buoni = []
    for (const [nome, g] of giochi) if (parole.every((p) => nome.includes(p))) {
      const peso = nome.startsWith(` ${testo} `) ? 8 : nome.startsWith(` ${testo}`) ? 4 : nome.includes(` ${testo} `) ? 2 : parole.every((p) => nome.includes(` ${p}`)) ? 1 : .05
      buoni.push([nome === ` ${testo} ` ? 1e9 : (g[5] + 1) * peso, g])
    }
    return buoni.sort((a, b) => b[0] - a[0]).slice(0, 5).map(([, g]) => g)
  }
  const scegli = (n) => {
    scelto = n
    for (const [i, voce] of [...elenco.children].entries()) voce.setAttribute('aria-selected', i === n)
    casella.setAttribute('aria-activedescendant', `voce-${n}`)
    dettaglio.textContent = lungo(trovati[n]); accendi(trovati[n])
  }
  const mostra = (quali) => {
    trovati = quali
    elenco.replaceChildren(...quali.map((g, n) => {
      const voce = document.createElement('li'), nome = document.createElement('b'), stato = document.createElement('span')
      nome.textContent = g[0]; stato.textContent = breve(g); voce.id = `voce-${n}`; voce.role = 'option'
      voce.append(rombo(g[1]), nome, stato); voce.onclick = () => scegli(n)
      return voce
    }))
    casella.setAttribute('aria-expanded', quali.length > 0)
    if (quali.length) return scegli(0)
    casella.removeAttribute('aria-activedescendant'); dettaglio.textContent = T.vuoto(casella.value.trim())
  }
  const rispondi = async () => {
    if (!giochi) dettaglio.textContent = T.cerco
    try { await carica(); mostra(cerca(casella.value)) } catch { dettaglio.textContent = T.rete }
  }
  casella.addEventListener('focus', () => carica().catch(() => {}), { once: true })
  casella.addEventListener('input', rispondi)
  casella.addEventListener('keydown', (e) => {
    const passo = { ArrowDown: 1, ArrowUp: -1 }[e.key]
    if (passo && trovati.length) { e.preventDefault(); scegli((scelto + passo + trovati.length) % trovati.length) }
  })
  mostra(ESEMPI)
  if (casella.value) rispondi()

  // --- Mille giochi, un rombo ciascuno
  const campo = $('campo'), chi = $('chi'), penna = campo.getContext('2d')
  let mille = [], colonne = 50, lato = 20, sopra = -1
  const disegna = () => {
    const largo = campo.clientWidth, denso = Math.min(devicePixelRatio || 1, 2)
    colonne = largo >= 900 ? 50 : largo >= 520 ? 40 : 25; lato = largo / colonne
    const righe = 1000 / colonne
    campo.width = largo * denso; campo.height = righe * lato * denso; campo.style.height = `${righe * lato}px`
    penna.scale(denso, denso)
    mille.forEach(([, stato], n) => {
      const x = (n % colonne + .5) * lato, y = (Math.floor(n / colonne) + .5) * lato, r = lato * (n === sopra ? .46 : .3), gira = stato === BENE || stato === MANO || stato === NUOVO
      const forma = (alto) => { penna.beginPath(); if (alto) penna.moveTo(x, y - r); else penna.moveTo(x + r, y); penna.lineTo(x + r, y); penna.lineTo(x, y + r); penna.lineTo(x - r, y); penna.closePath() }
      penna.strokeStyle = penna.fillStyle = n === sopra ? '#fff3d6' : gira ? '#ffc470' : '#7f8cc4'; penna.lineWidth = 1.3
      forma(true); if (stato === BENE) penna.fill(); else { penna.stroke(); if (gira) { forma(false); penna.fill() } }
    })
  }
  const indica = (e) => {
    const q = campo.getBoundingClientRect(), n = Math.floor((e.clientY - q.top) / lato) * colonne + Math.floor((e.clientX - q.left) / lato)
    if (n === sopra || !mille[n]) return
    sopra = n; disegna(); chi.textContent = `${mille[n][0]}: ${T.stati[mille[n][1]].toLowerCase()}`
  }
  campo.addEventListener('pointermove', indica); campo.addEventListener('pointerdown', indica)
  campo.addEventListener('pointerleave', () => { sopra = -1; disegna(); chi.textContent = '' })
  const misura = new ResizeObserver(disegna); misura.observe(campo)
  fetch(su + 'mille.json').then((r) => r.json()).then((righe) => { mille = righe; disegna() }).catch(() => { campo.hidden = true })

  // --- Quale ISO
  const ISO = JSON.parse($('iso').textContent), modulo = $('quale'), impronta = $('impronta')
  const proponi = () => {
    const { scheda, desktop } = Object.fromEntries(new FormData(modulo)), nome = ['neferos', desktop, scheda === 'vm' ? '' : scheda].filter(Boolean).join('-'), { giga, da, giorno, sha256 } = ISO[nome]
    $('nome-iso').textContent = nome; $('giga').textContent = `${String(giga).replace('.', T.punto)} GB`
    $('scarica-iso').href = da; impronta.hidden = !sha256; impronta.querySelector('details > code').textContent = (sha256 || '').toUpperCase()
    $('nota-iso').textContent = [scheda === 'vm' && T.vm, giorno ? T.fatta(giorno) : T.github].filter(Boolean).join(' ')
  }
  modulo.addEventListener('change', proponi); modulo.addEventListener('submit', (e) => e.preventDefault()); proponi()
}
