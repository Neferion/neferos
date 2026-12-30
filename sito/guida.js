// La guida: copia i comandi, dice dove sei, e nell'installazione tiene il conto delle cose fatte.
// Ogni cosa da fare è un rombo dell'anello, come all'accensione di NeferOS: quando l'anello è chiuso, sei arrivato.
{
  const $ = (id) => document.getElementById(id), tutti = (cosa, dove = document) => [...dove.querySelectorAll(cosa)], it = document.documentElement.lang === 'it'
  const T = it ? {
    copia: 'Copia', copiato: 'Copiato', di: (n) => `di ${n}`, passo: (n, m) => `Passo ${n} di ${m}`, fatte: (n, m) => n === m ? 'Fatto tutto.' : n ? `${n === 1 ? 'Una cosa fatta' : `${n} cose fatte`} su ${m}.` : `${m} cose da fare, una alla volta.`, riprendi: 'Riprendi'
  } : {
    copia: 'Copy', copiato: 'Copied', di: (n) => `of ${n}`, passo: (n, m) => `Step ${n} of ${m}`, fatte: (n, m) => n === m ? 'All done.' : n ? `${n === 1 ? 'One thing done' : `${n} things done`} out of ${m}.` : `${m} things to do, one at a time.`, riprendi: 'Continue'
  }

  document.documentElement.classList.add('vivo')

  // --- I comandi si copiano con un pulsante
  if (navigator.clipboard) for (const blocco of tutti('.comando')) {
    const tasto = Object.assign(document.createElement('button'), { type: 'button', textContent: T.copia })
    tasto.addEventListener('click', async () => {
      await navigator.clipboard.writeText(blocco.querySelector('code').textContent.trimEnd())
      tasto.textContent = T.copiato; setTimeout(() => { tasto.textContent = T.copia }, 1600)
    })
    blocco.append(tasto)
  }

  // --- L'indice: a che punto sei. Sul telefono è una striscia in basso, che si apre
  const indice = $('indice'), adesso = document.querySelector('.adesso'), voci = new Map(tutti('a', indice).map((a) => [a.hash.slice(1), a]))
  const parti = tutti('main h2').filter((h) => voci.has(h.id)), passi = tutti('.passo')
  let qui = null
  const apri = (aperto) => { adesso.setAttribute('aria-expanded', aperto); indice.classList.toggle('aperto', aperto) }
  adesso.addEventListener('click', () => apri(adesso.getAttribute('aria-expanded') !== 'true'))
  indice.addEventListener('click', (e) => { if (e.target.closest('a')) apri(false) })
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') apri(false) })
  const guarda = () => {
    const in_fondo = innerHeight + scrollY >= document.documentElement.scrollHeight - 2, questa = in_fondo ? parti.at(-1) : parti.findLast((h) => h.getBoundingClientRect().top < innerHeight * .38)
    if (questa === qui) return
    voci.get(qui?.id)?.removeAttribute('aria-current'); qui = questa
    const voce = voci.get(qui?.id); voce?.setAttribute('aria-current', 'true')
    adesso.querySelector('b').textContent = (voce ?? voci.get(parti[0].id)).textContent
    if (passi.length) racconta()
  }

  // --- L'installazione
  const luna = document.querySelector('.luna'), RICORDO = 'neferos-guida'
  let ricordo = {}
  try { ricordo = JSON.parse(localStorage.getItem(RICORDO)) ?? {} } catch {}
  const fatte = new Set(ricordo.fatte), ricorda = () => { try { localStorage.setItem(RICORDO, JSON.stringify({ windows: ricordo.windows, fatte: [...fatte] })) } catch {} }
  // Le cose da fare di un passo, con il loro nome: «5/3» è la terza del quinto. Un passo senza elenco è una cosa sola
  const cose = passi.map((passo) => {
    const n = passo.dataset.passo, voci = tutti('.cose > li', passo)
    return voci.length ? voci.map((voce, i) => ({ nome: `${n}/${i + 1}`, voce, casella: voce.querySelector('input') })) : [{ nome: `${n}/0`, voce: passo }]
  })
  const servono = (n) => cose[n].filter(({ voce }) => !voce.closest('[data-se][hidden]') && !(voce === passi[n] && passi[n].classList.contains('niente')))
  const finite = (n) => servono(n).filter(({ nome }) => fatte.has(nome)).length

  const disegna = () => {
    // Un rombo per ogni cosa da fare, e un po' di vuoto fra un passo e l'altro
    const svg = luna.querySelector('svg'), gruppi = passi.map((_, n) => servono(n)).filter((g) => g.length), totale = gruppi.flat().length, giro = 360 / (totale + gruppi.length * .8)
    let dove = giro * .9, pronte = 0
    svg.replaceChildren(...gruppi.flatMap((gruppo) => {
      const rombi = gruppo.map(({ nome }) => {
        const p = document.createElementNS('http://www.w3.org/2000/svg', 'path')
        p.setAttribute('d', 'M0-34 19 0 0 34-19 0Z'); p.setAttribute('transform', `translate(1080 1080) rotate(${dove}) translate(0 -572)`)
        if (fatte.has(nome)) { p.classList.add('acceso'); pronte++ }
        dove += giro
        return p
      })
      dove += giro * .8
      return rombi
    }))
    luna.style.setProperty('--luce', .34 + .66 * pronte / totale); luna.classList.toggle('intera', pronte === totale)
    document.querySelector('.fatte').textContent = T.fatte(pronte, totale)
    const prima = cose.flatMap((_, n) => servono(n)).find(({ nome }) => !fatte.has(nome))
    cose.flat().forEach(({ nome, voce, casella }) => {
      if (casella) casella.checked = fatte.has(nome)
      voce.classList.toggle('fatta', fatte.has(nome)); voce.classList.toggle('ora', nome === prima?.nome && !!casella)
    })
    passi.forEach((passo, n) => {
      const quante = servono(n).length, ora = finite(n), segno = voci.get(passo.querySelector('h2').id).querySelector('i')
      segno.className = ora === quante ? 'pieno' : ora ? 'mezzo' : ''
    })
    const riprendi = $('riprendi')
    riprendi.hidden = !pronte || !prima
    if (prima) riprendi.onclick = (e) => { e.preventDefault(); apri(false); (prima.casella ? prima.voce : prima.voce.querySelector('h2')).scrollIntoView({ block: prima.casella ? 'center' : 'start' }) }
  }
  const racconta = () => {
    const n = passi.findIndex((p) => p.contains(qui)), [numero, totale] = luna.querySelectorAll('p > *')
    luna.classList.toggle('fuori', n < 0)
    numero.textContent = n < 0 ? '' : n + 1; totale.textContent = n < 0 ? '' : T.di(passi.length)
    adesso.querySelector('small').textContent = n < 0 ? adesso.dataset.nome : T.passo(n + 1, passi.length)
  }
  if (passi.length) {
    adesso.dataset.nome = adesso.querySelector('small').textContent
    const riprendi = Object.assign(document.createElement('a'), { id: 'riprendi', href: '#', textContent: T.riprendi, hidden: true })
    document.querySelector('.fatte').after(riprendi)
    const domanda = $('windows'), VALE = { windows: ['due', 'uno'], 'due dischi': ['due'], 'un disco': ['uno'], 'senza windows': ['no'] }
    const filtra = () => {
      const scelta = ricordo.windows
      for (const pezzo of tutti('[data-se]')) pezzo.hidden = !!scelta && !VALE[pezzo.dataset.se].includes(scelta)
      $('senza').hidden = scelta !== 'no'
      disegna()
    }
    for (const r of domanda.elements) if (r.type === 'radio') r.checked = r.value === ricordo.windows
    domanda.addEventListener('change', () => { ricordo.windows = new FormData(domanda).get('windows'); ricorda(); filtra() })
    domanda.addEventListener('submit', (e) => e.preventDefault())
    passi.forEach((passo, n) => {
      for (const { nome, casella } of cose[n]) casella?.addEventListener('change', () => { fatte[casella.checked ? 'add' : 'delete'](nome); ricorda(); disegna() })
      passo.querySelector('.avanti').addEventListener('click', () => {
        for (const { nome } of servono(n)) fatte.add(nome)
        ricorda(); disegna();
        const dopo = passi[n + 1]?.querySelector('h2') ?? $('arrivo')
        dopo.tabIndex = -1; dopo.focus({ preventScroll: true }); dopo.scrollIntoView({ block: 'start' })
      })
    })
    filtra()
  }
  // Sul telefono i capitoli non ci stanno tutti: quello aperto si deve vedere
  const capitoli = document.querySelector('.capitoli'), questo = capitoli.querySelector('[aria-current]')
  capitoli.scrollLeft = questo.offsetLeft - (capitoli.clientWidth - questo.offsetWidth) / 2
  addEventListener('scroll', guarda, { passive: true }); addEventListener('resize', guarda); guarda()
}
