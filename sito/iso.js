// La ISO giusta per il PC. La stessa scelta vale nella pagina per scaricare e nella guida, e resta passando dall'una all'altra.
{
  const $ = (id) => document.getElementById(id), it = document.documentElement.lang === 'it', RICORDO = 'neferos-iso'
  const T = it ? {
    vm: 'In una macchina virtuale va bene questa, anche se il tuo PC ha una Nvidia. ',
    fatta: (giorno) => `Fatta il ${giorno}, e provata installandola in un PC virtuale.`, giga: (n) => `${String(n).replace('.', ',')} GB`
  } : {
    vm: 'In a virtual machine this is the right one, even if your PC has an Nvidia card. ',
    fatta: (giorno) => `Made on ${giorno}, and tested by installing it in a virtual PC.`, giga: (n) => `${n} GB`
  }
  const ISO = JSON.parse($('iso').textContent), modulo = $('quale')
  const proponi = () => {
    const { scheda, desktop } = Object.fromEntries(new FormData(modulo)), scelta = scheda !== undefined
    // Nella guida la domanda parte senza risposta: finché non c'è, il pulsante non compare
    if ($('prima')) { $('prima').hidden = scelta; $('ecco').hidden = !scelta; $('per-vm').hidden = scheda !== 'vm' }
    document.documentElement.dataset.desktop = desktop || 'kde'   // la foto accanto alla scelta
    if (!scelta) return
    const nome = ['neferos', desktop, scheda === 'vm' ? '' : scheda].filter(Boolean).join('-'), { giga, da, giorno, sha256 } = ISO[nome]
    $('nome-iso').textContent = nome; $('giga').textContent = T.giga(giga); $('scarica-iso').href = da
    $('nota-iso').textContent = (scheda === 'vm' ? T.vm : '') + T.fatta(giorno)
    const impronta = document.querySelector('#impronta > code'); if (impronta) impronta.textContent = sha256.toUpperCase()
  }
  try {
    const ricordo = JSON.parse(localStorage.getItem(RICORDO)) ?? {}
    for (const r of modulo.elements) if (r.type === 'radio' && r.name in ricordo) r.checked = r.value === ricordo[r.name]
  } catch {}
  modulo.addEventListener('change', () => { proponi(); try { localStorage.setItem(RICORDO, JSON.stringify(Object.fromEntries(new FormData(modulo)))) } catch {} })
  modulo.addEventListener('submit', (e) => e.preventDefault())
  $('scarica-iso').addEventListener('click', () => { const dopo = $('dopo'); if (dopo) dopo.hidden = false })
  proponi()
}
