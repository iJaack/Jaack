---
title: "Due team e una sola chat in T3 Code"
layout: post
date: 2026-12-18 11:30:00 +0100
permalink: /t3-teams-it/
image: /assets/images/2026/t3-teams/cover.svg
headerImage: true
tag:
- ai
- agents
- building
category: blog
author: jaack
description: "Volevo che i bot si passassero il lavoro in T3 Code. Una chat di troppo e otto secondi per annullare un’archiviazione mi hanno aiutato a capire dove intervenire."
lang: it
translation_key: t3-teams
---

Ho chiesto un team di sviluppo dentro T3 Code. La prima cosa che ho fatto togliere è stata la casella per scrivergli.

<figure>
  <div style="border:6px solid #162539;border-radius:14px;overflow:hidden;background:#162539;box-sizing:border-box"><div aria-hidden="true" style="color:#61ddc1;font:14px/23px system-ui;letter-spacing:3px;padding:0 6px 4px">●●●</div><img src="{{ '/assets/images/2026/t3-teams/teams-darkchat.png' | relative_url }}" width="1160" height="800" alt="La prima versione di T3 Teams. In alto la casella per il team, in basso quella della chat." loading="lazy" style="display:block;width:100%;height:auto;"></div>
  <figcaption style="top:0;padding:12px 16px;box-sizing:border-box;line-height:1.55">La prima versione. In alto ho già chiesto di aggiungere Annulla. In basso c’è ancora la casella vuota della chat.</figcaption>
</figure>

Uso T3 Code per lavorare con diversi assistenti di programmazione dalla stessa finestra. Avevo chiesto se si potessero avere anche lì dei bot come quelli che avevo visto su Hermes, OpenClaw o Grok. Al secondo messaggio sono riuscito a spiegarmi un po’ meglio.

«i want a dev team basically»

[Nell’ultimo articolo](/t3-workflow-it/) ho raccontato come scelgo a quale modello affidare un lavoro. Mettiamo che ne abbia usato uno per scrivere il codice e un altro per rivederlo. Dalla revisione saltano fuori tre cose da sistemare. Chi le riporta al primo? E una volta sistemate, chi torna dal secondo per fargli ricontrollare il codice?

A rileggere le domande, avevo descritto piuttosto bene la parte che facevo io.

## La designer mi serviva due volte

Dopo qualche messaggio mi sono accorto che avevo lasciato fuori la designer. Poi mi sono reso conto che mi sarebbe servita di nuovo alla fine.

Mettiamo che io approvi una schermata con un pulsante Annulla di fianco al messaggio che mi avvisa che ho archiviato una conversazione. Sul Mac c’è spazio in abbondanza per entrambi. Stringo la finestra, il messaggio va a capo. Annulla si vede ancora? Vorrei che chi mi ha proposto quella schermata aprisse quella che abbiamo realizzato e me le facesse vedere una di fianco all’altra.

Così a Luna, la designer, ho dato tre cose da fare. Mostrarmi le schermate, realizzare la versione che approvo e tornare a controllarla. Lo scrivo una volta nelle sue istruzioni, insieme alle skill da usare. Posso anche scegliere con quale strumento farla lavorare, per esempio Codex o Claude Code, e quale modello usare. Se cambio modello, il lavoro di Luna rimane lo stesso.

Di queste istruzioni volevo tenere due versioni, una per quello che faccio in Team1 e una per i miei progetti personali. Ho chiamato i due team Team1 e Indie. Posso cambiare le istruzioni di Luna in uno e lasciare in pace l’altro.

## Dove scrivo?

Quando ho visto la prima versione ho risposto così.

«why did u put another chat on the top? can't it be blended in the main chat somehow?»

I messaggi finivano già tutti nella stessa conversazione. Però ogni volta dovevo scegliere in quale delle due caselle scrivere.

Abbiamo spostato Teams in basso, accanto al menu da cui scelgo il modello. Potevo scrivere `@luna` e farle una domanda. Fin qui tutto bene. Poi mi sono accorto che per far lavorare il team avrei dovuto ricordarmi ogni volta di chiamarlo.

Se so già quale team si occupa di un progetto, perché glielo devo ridire tutte le mattine?

<figure>
  <img src="{{ '/assets/images/2026/t3-teams/routing-it.svg' | relative_url }}" width="560" height="476" alt="Posso usare Team1 come nel resto del progetto, scegliere Indie per la chat o disattivare il team. Normal chat once vale per un solo messaggio." loading="lazy" style="display:block;width:100%;height:auto;">
  <figcaption style="top:0;padding:12px 16px;box-sizing:border-box;line-height:1.55">Posso cambiare idea su una conversazione e lasciare le altre come sono.</figcaption>
</figure>

Posso assegnare un team a tutto il progetto, comprese le conversazioni già iniziate. In una singola chat posso sceglierne un altro o disattivarlo con **No team**. Se voglio fare un’eccezione per un messaggio solo, scelgo **Normal chat once**.

<figure>
  <div style="display:flex;flex-wrap:wrap;justify-content:center;align-items:end;gap:14px;padding:18px 12px;background:#dae2ea;border-radius:12px"><div style="flex:1 1 270px;max-width:390px"><div style="width:100%;max-width:390px;background:#151e30;border:5px solid #151e30;box-sizing:border-box;border-radius:16px;overflow:hidden"><div style="padding:6px 12px 9px;color:#fbf6e8;font:600 14px/1.4 system-ui">01   ·   Scelgo il team</div><div style="aspect-ratio:390/366;overflow:hidden;position:relative"><img src="{{ '/assets/images/2026/t3-teams/assign-thread-dark-menu.png' | relative_url }}" width="390" height="844" alt="Team1 per il progetto e Indie per questa chat nel menu Team assignments." loading="lazy" style="display:block;width:100%;height:auto;position:absolute;bottom:0;left:0;max-height:none;"></div></div></div><div style="flex:1 1 270px;max-width:390px"><div style="width:100%;max-width:390px;background:#151e30;border:5px solid #151e30;box-sizing:border-box;border-radius:16px;overflow:hidden"><div style="padding:6px 12px 9px;color:#fbf6e8;font:600 14px/1.4 system-ui">02   ·   Scrivo dove scrivo sempre</div><div style="aspect-ratio:390/163;overflow:hidden;position:relative"><img src="{{ '/assets/images/2026/t3-teams/assign-thread-dark-typed.png' | relative_url }}" width="390" height="844" alt="La richiesta Add undo after archiving e il nome Indie accanto al modello." loading="lazy" style="display:block;width:100%;height:auto;position:absolute;bottom:0;left:0;max-height:none;"></div></div></div></div>
  <figcaption style="top:0;padding:12px 16px;box-sizing:border-box;line-height:1.55">La stessa chat di prova con il menu aperto e chiuso. La scritta Indie mi dice a chi arriverà il messaggio.</figcaption>
</figure>

## Otto secondi

«Add undo after archiving.»

La richiesta che abbiamo usato per la prova finisce qui. Quattro parole per chiedere di poter annullare un’archiviazione. Il progetto è assegnato a Team1, ma per questa conversazione ho scelto Indie. Il messaggio arriva quindi ad Atlas, che coordina Indie. Se gli faccio una domanda a cui sa rispondere da solo, finisce lì. Qui chiama Luna.

<figure>
  <div style="display:flex;justify-content:center;padding:18px 12px;background:#dae2ea;border-radius:12px"><div style="width:100%;max-width:390px;background:#151e30;border:5px solid #151e30;box-sizing:border-box;border-radius:16px;overflow:hidden"><div style="padding:6px 12px 9px;color:#fbf6e8;font:600 14px/1.4 system-ui">03   ·   Tocca a me</div><div style="aspect-ratio:390/744;overflow:hidden;position:relative"><img src="{{ '/assets/images/2026/t3-teams/assign-thread-dark-approve.png' | relative_url }}" width="390" height="844" alt="Atlas chiama Luna, che propone otto secondi. Posso approvare e farle realizzare la proposta, chiedere modifiche o fermare il lavoro." loading="lazy" style="display:block;width:100%;height:auto;position:absolute;bottom:0;left:0;max-height:none;"></div></div></div>
  <figcaption style="top:0;padding:12px 16px;box-sizing:border-box;line-height:1.55">La proposta di Luna nella prova. I pulsanti per decidere cosa fare sono sopra la casella in cui ho scritto la richiesta.</figcaption>
</figure>

Le risposte che si vedono nelle schermate sono simulate. Ho usato l’interfaccia vera per verificare a chi arrivasse la richiesta e dove si fermasse il lavoro. È quel <code>[team:route:luna]</code> in fondo alla risposta di Atlas a dire al frontend che tocca a Luna. Se il frontend non riesce a verificare chi ha svolto il lavoro o a interpretare la risposta, si ferma.

Gli otto secondi li abbiamo messi nella prova. Io non avevo ancora deciso per quanto tempo dovesse rimanere visibile Annulla.

A pensarci, è un ottimo punto in cui fermarsi. Otto secondi da quando clicco su Archivia o da quando il server mi conferma che ha archiviato la conversazione? Se ci mette cinque secondi a rispondermi, cambia parecchio.

Posso chiedere a Luna di rivedere la proposta direttamente nella chat. Se la approvo, Luna realizza l’interfaccia. Forge la collega al resto dell’app e Sage controlla il codice. Se Sage trova un problema, il lavoro torna a Forge e poi di nuovo a Sage. Ecco, questo è il giro che volevo evitare di fare io.

<figure>
  <img src="{{ '/assets/images/2026/t3-teams/loop-it.svg' | relative_url }}" width="560" height="694" alt="Dopo il mio via libera Luna realizza la schermata e Forge la integra. Sage può rimandare il lavoro a Forge. Luna ricontrolla, Echo fa i test e Atlas mi aggiorna." loading="lazy" style="display:block;width:100%;height:auto;">
  <figcaption style="top:0;padding:12px 16px;box-sizing:border-box;line-height:1.55">Uno dei percorsi possibili per una modifica all’interfaccia. Dopo dodici incarichi il lavoro si ferma per un controllo, anche se la revisione continua a tornare indietro.</figcaption>
</figure>

Luna ricontrolla la schermata prima che Echo provi il tutto. Una prova che farei fare a Echo è archiviare due conversazioni di fila e premere Annulla una volta sola. Quale delle due ricompare? E in che posizione?

Ho installato il frontend personalizzato di T3 Code sul MacBook e sul Mac mini. I due Mac si scambiano i profili dei bot e le assegnazioni. Devo ancora tenere aperta la conversazione sul Mac da cui ho avviato il lavoro. È il frontend a passare il lavoro da un bot all’altro. Se chiudo la chat, il bot successivo non parte.

Non so ancora quanto spesso mi servirà il team al completo. So però quale messaggio vorrei ricevere. Se dalla revisione saltano fuori tre cose da sistemare, possono arrivare tutte e tre a Forge. A me fate arrivare quello in cui mi chiedete da quando partono gli otto secondi.
