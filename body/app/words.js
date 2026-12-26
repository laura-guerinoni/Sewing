// The measurements in three languages: name, and how to take it. Used by the body and by the bodice pattern.
export const W = {
  en: {
    bust: ['Bust', 'Round the fullest part of the bust. Keep the tape level all the way round.'],
    waist: ['Waist', 'Round the narrowest part of your middle. Tie a string there and leave it on, because other measurements start from it.'],
    neck: ['Neck', 'Round the base of the neck, where a short necklace lies. The tape touches the skin but doesn’t press.'],
    shoulder: ['Shoulder length', 'From the side of the neck to the bone at the end of the shoulder.'],
    back: ['Back width', 'Across the back from arm to arm, about halfway between shoulder and armpit.'],
    napeWaist: ['Back length', 'From the bone at the back of the neck straight down to the string at the waist.'],
    napeBust: ['Nape to bust line', 'From the bone at the back of the neck down to the height of the bust. Leave a tape round the bust, so you can see the height from behind.'],
    armscye: ['Armhole depth', 'From the bone at the back of the neck down to armpit height. A ruler held under the arms shows you the height.'],
    shBust: ['Shoulder to bust point', 'From the middle of the shoulder down to the fullest point of the bust.'],
    points: ['Between the bust points', 'Straight across, from one fullest point to the other.'],
    under: ['Underbust', 'Round the ribs, directly under the bust.'],
    high: ['High bust', 'Round the body above the bust, close under the armpits. Keep the tape level.'],
    front: ['Chest width', 'Across the front from arm to arm, above the bust, about halfway between shoulder and armpit.'],
    hip: ['Hip', 'Round the fullest part of the hips and bottom, with your feet together.'],
    waistHip: ['Waist to hip', 'At the side, from the string at the waist down to where you measured the hip.']
  },
  it: {
    bust: ['Torace (seno)', 'Intorno al punto più pieno del seno. Tieni il metro orizzontale tutto intorno.'],
    waist: ['Vita', 'Intorno al punto più stretto del busto. Lega lì uno spago e lascialo: altre misure partono da lì.'],
    neck: ['Collo', 'Intorno alla base del collo, dove si appoggia una collana corta. Il metro tocca la pelle ma non stringe.'],
    shoulder: ['Lunghezza spalla', 'Dal lato del collo fino all’osso in fondo alla spalla.'],
    back: ['Larghezza dietro', 'Sulla schiena da braccio a braccio, circa a metà tra spalla e ascella.'],
    napeWaist: ['Lunghezza dietro', 'Dall’osso alla base della nuca dritto fino allo spago in vita.'],
    napeBust: ['Dalla nuca alla linea del seno', 'Dall’osso alla base della nuca fino all’altezza del seno. Lascia un metro intorno al seno, così da dietro vedi l’altezza.'],
    armscye: ['Profondità del giromanica', 'Dall’osso alla base della nuca fino all’altezza delle ascelle. Un righello tenuto sotto le braccia ti mostra l’altezza.'],
    shBust: ['Dalla spalla al punto seno', 'Da metà spalla fino al punto più sporgente del seno.'],
    points: ['Distanza tra i punti seno', 'In linea retta, da un punto più sporgente all’altro.'],
    under: ['Sottoseno', 'Intorno alle costole, subito sotto il seno.'],
    high: ['Sopra il seno', 'Intorno al busto sopra il seno, bene sotto le ascelle. Tieni il metro orizzontale.'],
    front: ['Larghezza davanti', 'Sul davanti da braccio a braccio, sopra il seno, circa a metà tra spalla e ascella.'],
    hip: ['Fianchi', 'Intorno al punto più largo di fianchi e sedere, a piedi uniti.'],
    waistHip: ['Dalla vita ai fianchi', 'Di lato, dallo spago in vita fino al punto in cui hai misurato i fianchi.']
  },
  de: {
    bust: ['Brustumfang', 'Rund um die stärkste Stelle der Brust. Halte das Maßband rundum waagerecht.'],
    waist: ['Taille', 'Rund um die schmalste Stelle der Körpermitte. Binde dort eine Schnur um und lass sie dran, denn andere Maße beginnen dort.'],
    neck: ['Hals', 'Rund um den Halsansatz, wo eine kurze Kette liegt. Das Maßband berührt die Haut, drückt aber nicht.'],
    shoulder: ['Schulterlänge', 'Von der Seite des Halses bis zum Knochen am Ende der Schulter.'],
    back: ['Rückenbreite', 'Quer über den Rücken von Arm zu Arm, etwa auf halber Höhe zwischen Schulter und Achsel.'],
    napeWaist: ['Rückenlänge', 'Vom Knochen im Nacken gerade hinunter bis zur Schnur in der Taille.'],
    napeBust: ['Nacken bis Brustlinie', 'Vom Knochen im Nacken bis auf Brusthöhe. Lass ein Maßband um die Brust, dann siehst du die Höhe von hinten.'],
    armscye: ['Armlochtiefe', 'Vom Knochen im Nacken bis auf Achselhöhe. Ein Lineal unter den Armen zeigt dir die Höhe.'],
    shBust: ['Schulter bis Brustpunkt', 'Von der Mitte der Schulter bis zum höchsten Punkt der Brust.'],
    points: ['Abstand der Brustpunkte', 'Gerade hinüber, von einem höchsten Punkt zum anderen.'],
    under: ['Unterbrust', 'Rund um die Rippen, direkt unter der Brust.'],
    high: ['Oberbrust', 'Rund um den Körper über der Brust, dicht unter den Achseln. Halte das Maßband waagerecht.'],
    front: ['Vordere Breite', 'Vorne von Arm zu Arm, über der Brust, etwa auf halber Höhe zwischen Schulter und Achsel.'],
    hip: ['Hüfte', 'Rund um die stärkste Stelle von Hüfte und Po, mit geschlossenen Füßen.'],
    waistHip: ['Taille bis Hüfte', 'An der Seite, von der Schnur in der Taille bis dahin, wo du die Hüfte gemessen hast.']
  }
};
export const U = {
  en: { title: 'My body in 3D', lead: 'Add your measurements and the body takes your shape.', no3d: 'This browser can’t show 3D. You can still type your measurements here.', views: { front: 'Front', side: 'Side', back: 'Back', turn: 'Three-quarter' }, mine: 'Your number', guess: 'Estimated', change: 'Change', add: 'Add my number', keep: 'Save', cancel: 'Cancel', was: a => `Your saved number is ${a} cm.`, undo: a => `Put ${a} back`, own: { clear: 'Back to my saved numbers', sure: 'Undo all changes? Tap again' }, again: 'Use the estimate', how: 'How to measure', read: 'Read aloud', readOn: 'Stop reading',
    top: 'Upper body', next: 'Measure these next', nextP: 'They are estimated for now. Hips stay see-through until you add one of the hip numbers.', start: 'Shown in a standard EU 38 until you type your own numbers.', count: (n, a) => `${n} of ${a} numbers are yours`, off: (a, b) => `These numbers don’t quite fit together. On the model this reads ${b} cm, not ${a} cm. Measure it again, or check the numbers near it.`, range: (a, b) => `Type a number from ${a} to ${b} cm.`,
    file: 'Keep your numbers', save: 'Save as a file', open: 'Open a file', clear: 'Start again', sure: 'Delete all your numbers? Tap again', priv: 'Your numbers stay in this browser. Nothing is sent to anyone.', privMine: 'Your own numbers are built into this page. Only you can open it unless you share it.', fail: 'The file didn’t save. Please try again.', bad: 'That file has no measurements in it.', pat: 'Bodice pattern from these numbers', patP: 'The pattern page uses the same measurements.', note: 'A simplified dressmaker’s form. Tape lengths are exact, but posture and arms are not included.', tape: 'Tap a line on the body or a name below.', close: 'Close', cm: 'cm', lang: 'Language', home: 'All sewing resources' },
  it: { title: 'Il mio corpo in 3D', lead: 'Aggiungi le tue misure e il corpo prende la tua forma.', no3d: 'Questo browser non può mostrare il 3D. Puoi comunque scrivere qui le tue misure.', views: { front: 'Davanti', side: 'Di lato', back: 'Dietro', turn: 'Tre quarti' }, mine: 'La tua misura', guess: 'Stimata', change: 'Modifica', add: 'Aggiungi la mia misura', keep: 'Salva', cancel: 'Annulla', was: a => `La tua misura salvata è ${a} cm.`, undo: a => `Rimetti ${a}`, own: { clear: 'Torna alle mie misure salvate', sure: 'Annullare tutte le modifiche? Tocca ancora' }, again: 'Usa la stima', how: 'Come si misura', read: 'Leggi ad alta voce', readOn: 'Ferma la lettura',
    top: 'Parte superiore', next: 'Le prossime da misurare', nextP: 'Per ora sono stimate. I fianchi restano trasparenti finché non aggiungi una delle loro misure.', start: 'Qui vedi una taglia standard EU 38 finché non scrivi le tue misure.', count: (n, a) => `${n} misure su ${a} sono tue`, off: (a, b) => `Queste misure non vanno del tutto d’accordo. Sul modello risultano ${b} cm, non ${a} cm. Misura di nuovo, o controlla le misure vicine.`, range: (a, b) => `Scrivi un numero da ${a} a ${b} cm.`,
    file: 'Conserva le tue misure', save: 'Salva in un file', open: 'Apri un file', clear: 'Ricomincia', sure: 'Cancellare tutte le misure? Tocca ancora', priv: 'Le tue misure restano in questo browser. Non vengono inviate a nessuno.', privMine: 'Le tue misure sono dentro questa pagina. Solo tu puoi aprirla, finché non la condividi.', fail: 'Il file non è stato salvato. Riprova.', bad: 'In questo file non ci sono misure.', pat: 'Cartamodello del corpetto con queste misure', patP: 'La pagina del cartamodello usa le stesse misure.', note: 'Un manichino da sarta semplificato. Le lunghezze del metro sono esatte, ma postura e braccia non ci sono.', tape: 'Tocca una linea sul corpo o un nome qui sotto.', close: 'Chiudi', cm: 'cm', lang: 'Lingua', home: 'Tutte le risorse di cucito' },
  de: { title: 'Mein Körper in 3D', lead: 'Trag deine Maße ein, und der Körper nimmt deine Form an.', no3d: 'Dieser Browser kann kein 3D zeigen. Deine Maße kannst du hier trotzdem eintippen.', views: { front: 'Vorne', side: 'Seite', back: 'Hinten', turn: 'Schräg' }, mine: 'Dein Maß', guess: 'Geschätzt', change: 'Ändern', add: 'Mein Maß eintragen', keep: 'Speichern', cancel: 'Abbrechen', was: a => `Dein gespeichertes Maß ist ${a} cm.`, undo: a => `Zurück auf ${a}`, own: { clear: 'Zurück zu meinen Maßen', sure: 'Alle Änderungen rückgängig machen? Noch mal tippen' }, again: 'Schätzung nehmen', how: 'So misst du', read: 'Vorlesen', readOn: 'Vorlesen stoppen',
    top: 'Oberkörper', next: 'Miss diese als Nächstes', nextP: 'Sie sind vorerst geschätzt. Die Hüfte bleibt durchsichtig, bis du eines der Hüftmaße einträgst.', start: 'Du siehst die Standardgröße EU 38, bis du deine Maße eintippst.', count: (n, a) => `${n} von ${a} Maßen sind deine`, off: (a, b) => `Diese Maße passen nicht ganz zusammen. Am Modell sind es ${b} cm, nicht ${a} cm. Miss noch einmal oder prüf die Maße daneben.`, range: (a, b) => `Tippe eine Zahl von ${a} bis ${b} cm ein.`,
    file: 'Maße aufheben', save: 'Als Datei speichern', open: 'Datei öffnen', clear: 'Neu anfangen', sure: 'Alle Maße löschen? Noch mal tippen', priv: 'Deine Maße bleiben in diesem Browser. Nichts wird verschickt.', privMine: 'Deine Maße stecken in dieser Seite. Nur du kannst sie öffnen, solange du sie nicht teilst.', fail: 'Die Datei wurde nicht gespeichert. Versuch es noch einmal.', bad: 'In dieser Datei stehen keine Maße.', pat: 'Oberteil-Schnitt aus diesen Maßen', patP: 'Die Schnittseite nutzt dieselben Maße.', note: 'Eine vereinfachte Schneiderpuppe. Die Maßbandlängen stimmen, aber Haltung und Arme fehlen.', tape: 'Tippe auf eine Linie am Körper oder unten auf einen Namen.', close: 'Schließen', cm: 'cm', lang: 'Sprache', home: 'Alle Näh-Seiten' }
};
// reading aloud with a woman's voice from this phone or computer
const HER = { en: 'Ava Zoe Allison Susan Samantha Serena Kate Stephanie Martha Karen Matilda Moira Fiona Tessa Nicky Joelle Noelle Sonia Libby Maisie Aria Jenny Michelle Emma Ana Natasha Hazel Zira Catherine Google', it: 'Emma Federica Alice Elsa Isabella Paola Fabiola Fiamma Imelda Irma Palmira Pierina Google', de: 'Petra Anna Helena Katja Amala Seraphina Louisa Klarissa Elke Gisela Majda Tanja Hedda Ingrid Leni Jana Vicki Marlene Google' }, HIM = /\b(Daniel|Oliver|Arthur|Tom|Alex|Fred|Aaron|Ryan|Guy|David|Mark|George|Luca|Cosimo|Diego|Markus|Yannick|Viktor|Martin|Conrad|Stefan|Eddy|Reed|Rocko|Grandpa)\b/i;
export function speak(s, L) { const y = window.speechSynthesis; if (!y) return; y.cancel(); if (!s) return; const rank = v => { const k = HER[L].split(' ').findIndex(n => new RegExp('\\b' + n, 'i').test(v.name)); return (k >= 0 ? 100 - k : 0) + (/premium|natural|neural/i.test(v.name + v.voiceURI) ? 80 : /enhanced/i.test(v.name + v.voiceURI) ? 60 : 0) - (HIM.test(v.name) ? 300 : 0); }, u = new SpeechSynthesisUtterance(s), v = y.getVoices().filter(v => v.lang.toLowerCase().startsWith(L)).sort((a, b) => rank(b) - rank(a))[0]; u.lang = { en: 'en-GB', it: 'it-IT', de: 'de-DE' }[L]; if (v) u.voice = v; u.rate = .95; y.speak(u); return u; }
