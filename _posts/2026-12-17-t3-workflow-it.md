---
title: "Come scelgo a chi affidare un lavoro in T3 Code"
layout: post
date: 2026-12-17 20:30:00 +0100
permalink: /t3-workflow-it/
image: /assets/images/2026/t3/cover.svg
headerImage: true
tag:
- ai
- agents
- building
category: blog
author: jaack
description: "La prima bozza di questo articolo l’ha scritta Claude. Come scelgo fra Codex, Claude, Gemini e Grok e cosa ho imparato da un trattino sbagliato."
published: true
lang: it
translation_key: t3-workflow
---

Ho chiesto a Codex di scrivere un articolo su come uso T3 Code. La prima bozza l’ha scritta Claude.

Avevo chiesto un articolo per questo sito e un paio di diagrammi di flusso. Non avevo nominato né Claude né altri modelli.

Uso T3 Code per lavorare con diversi assistenti di programmazione dalla stessa finestra. Cercavo di sfruttare meglio gli abbonamenti che avevo già e mi ero stancato di scegliere un modello ogni volta che mi mettevo al computer. Così ho messo per iscritto quali lavori avrei affidato a ciascuno e ho aggiunto quelle indicazioni alle istruzioni che legge Codex.

## A chi tocca la prima bozza

In T3 Code ho impostato **GPT-6.1 Terra Medium** per le nuove chat senza progetto e **GPT-6.2 Sol Medium** per i progetti di sviluppo. Le conversazioni già aperte mantengono il loro modello. È lui a coordinare il lavoro.

Se faccio una domanda veloce su questo articolo, può rispondermi direttamente Codex. Se indico un modello o lo strumento con cui voglio usarlo, la mia scelta ha la precedenza. Per i lavori più impegnativi, quando lascio decidere a Codex, la prima cosa che fa è scegliere un ruolo in base al risultato che mi serve.

Qui ha scelto `writing`. È l’unica parola che ha passato a un piccolo script Python che gira in locale su entrambi i miei Mac. Lo script ha letto la mia preferenza e verificato che potessi usare Claude Code con Sonnet 5.5 High.

<figure>
  <img src="{{ '/assets/images/2026/t3/handoff-it.svg' | relative_url }}" width="560" height="488" alt="Alle domande veloci risponde Codex nella stessa chat. Per questo articolo la prima bozza è passata a Claude Code. In entrambi i casi Codex controlla il risultato." loading="lazy">
  <figcaption style="top: 0; padding-inline: 14px">Lo script riceve solo il nome del ruolo. Le istruzioni per il lavoro arrivano al modello che se ne occuperà.</figcaption>
</figure>

A quel punto Codex ha mandato a Claude una breve traccia con i fatti da riportare e i dettagli da lasciare fuori. Ricevuta la bozza in inglese, Codex ha verificato quale modello l’avesse scritta, ricontrollato i numeri e fatto girare i test del sito con entrambe le versioni dell’articolo. Ho potuto seguire tutto dalla conversazione in cui l’avevo chiesto.

## Come divido il lavoro

Lo strumento che fa girare il modello viene spesso chiamato *harness*. Mi interessa sapere quale sto usando perché da lì dipendono sia l’account con cui entro, sia quello a cui il modello ha accesso.

- Con **Codex** faccio buona parte del lavoro quotidiano. Uso Luna per estrarre dati, Terra per le domande di tutti i giorni e le piccole modifiche, Sol per scrivere codice, trovare bug e lavorare con SQL. Ad Astra affido le decisioni in cui tornare indietro costerebbe parecchio.
- Con **Claude Code** uso Sonnet 5.5 per i testi da pubblicare e per una revisione indipendente del codice. Quando voglio un secondo parere chiedo esplicitamente Opus 5.5.
- Con **Antigravity** uso Gemini 4 Hydrogen per confrontare schermate e leggere documenti lunghi.
- Con **Grok Build** uso Grok 4.7 per analizzare le discussioni delle community che gli passo io. In questa configurazione non ha accesso in tempo reale a X.

Se sto già parlando con il modello adatto, il lavoro prosegue lì. Altrimenti Codex lo passa a un solo specialista. Le operazioni che richiedono strumenti a cui ha accesso solo il coordinatore restano a lui.

A volte voglio che qualcun altro rilegga il lavoro. Per esempio, Sol può scrivere una modifica ed eseguire i test. Poi posso chiedere a Sonnet di cercare un caso che i test non coprono.

## Quando Gemini sembrava disponibile

Sul MacBook, dal terminale, vedevo ancora quanta quota mi restava su Gemini. In T3 però dovevo rifare l’accesso a Google. Nel frattempo lo script aveva messo in pausa entrambi i ruoli di Gemini.

Per questo controllo l’accesso dallo strumento che dovrà eseguire il lavoro. Devono essere disponibili il modello e le impostazioni che ho scelto. Voglio anche un dato sui consumi aggiornato negli ultimi 15 minuti. Se ho già usato il 90% di una delle quote, mi fermo. Faccio un’unica eccezione per Codex, se riesco a verificare che mi restino crediti OpenAI già disponibili.

<figure>
  <img src="{{ '/assets/images/2026/t3/eligibility-it.svg' | relative_url }}" width="560" height="540" alt="Controllo accesso, modello, opzioni e consumi recenti. Dal 90% in su procedo solo con Codex se ho ancora crediti verificati. Negli altri casi mi fermo." loading="lazy">
  <figcaption style="top: 0; padding-inline: 14px">Mi tengo un po’ di margine per i lavori già in corso. Se manca il dato sui consumi, aspetto.</figcaption>
</figure>

Dopo aver rifatto l’accesso, tutti e 14 i ruoli risultavano disponibili su entrambi i Mac. Per verificarlo non è servito inviare 14 richieste ai modelli. Ho escluso il passaggio automatico alla tariffazione a consumo in caso di problemi. Lo script può fermare una richiesta, ma non può mettere un tetto alla spesa sul mio account.

## Quattro punti persi per un trattino

Ho fatto bene a conservare i risultati. Nella prima bozza di questo articolo c’era scritto che al primo giro tutti e quattro i modelli erano arrivati a pari merito a 18. Era vero per la parte automatica. Mancavano gli altri due esercizi.

Avevo chiesto anche di scrivere due brevi messaggi, uno in inglese e uno in italiano. Li ho riletti seguendo le istruzioni che avevo dato, compreso quello che i modelli potevano promettere a nome mio. Contando anche quei due esercizi, Sol è arrivato a 20 su 20, Gemini e Grok a 19 e Sonnet 5 a 18.

Al secondo giro ho preparato cinque lavori più impegnativi, con quattro verifiche ciascuno. Tutti hanno superato le 16 verifiche su una coda di revisione in JavaScript, una query SQL, una ricerca sulle fonti che avevo fornito e un problema di pianificazione. Restavano quattro coppie di schermate. Per prendere il punto bisognava elencare esattamente le modifiche e copiare il codice del ticket.

<figure>
  <img src="{{ '/assets/images/2026/t3/screenshots-it.svg' | relative_url }}" width="560" height="532" alt="Secondo giro su 20 punti. Gemini 4 Hydrogen ne ha fatti 20, Claude Sonnet 5 ne ha fatti 19, Grok 4.7 ne ha fatti 18 e GPT-6.2 Sol ne ha fatti 16. Sol ha sostituito il trattino di ogni codice con una lineetta." loading="lazy">
  <figcaption style="top: 0; padding-inline: 14px">Ogni colonna corrisponde a una coppia di schermate. Nella seconda le immagini erano identiche. Il totale comprende le altre 16 prove.</figcaption>
</figure>

Gemini le ha azzeccate tutte. Sonnet ha segnalato una modifica che non c’era. Grok ha letto male due indicatori di avanzamento. Sol ha trovato tutte e otto le differenze e ha perso lo stesso quattro punti.

Il primo codice era `JN-736`. Sol ha scritto `JN–736`. L’ha fatto con tutti e quattro i codici. A occhio facevo fatica a vedere la differenza, ma uno script che cerca la prima stringa non troverà mai la seconda.

Allora perché ho affidato questo articolo a Claude, se Sol aveva superato entrambe le prove di scrittura? Due messaggi brevi mi dicono poco su come un modello se la cavi con un articolo. E nei test avevo usato Sonnet 5, mentre la bozza l’ha scritta il 5.5. Ho fatto ogni prova una volta sola. Non ho confrontato Terra con Astra e non ho dati omogenei sui costi dei quattro fornitori.

Una cosa però l’ho cambiata subito. A Gemini chiedo cosa è cambiato nella schermata. Per il codice del ticket torno a leggere il testo originale.
