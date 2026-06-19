
from app import app, db, Concorrente, Squadra, SquadraConcorrente
from flask import render_template, request, redirect, url_for, flash, jsonify

@app.route('/classifica_extra')
def classifica_extra():
    squadre = Squadra.query.all()
    # Calcola la classifica normale (solo principali)
    classifica = []
    for s in squadre:
        principali_assoc = SquadraConcorrente.query.filter_by(squadra_id=s.id, tipo='principale').all()
        principali = [Concorrente.query.get(sc.concorrente_id) for sc in principali_assoc]
        somma = sum([c.punteggio for c in principali])
        classifica.append({'nome': s.nome, 'punteggio': somma, 'id': s.id})
    classifica.sort(key=lambda x: x['punteggio'], reverse=True)
    # Trova le prime 3 posizioni
    top3 = classifica[:3]
    punteggi_top3 = [s['punteggio'] for s in top3]
    # Trova i gruppi di parità tra le prime 3 posizioni
    gruppi_pari = {}
    for s in classifica:
        if s['punteggio'] in punteggi_top3:
            gruppi_pari.setdefault(s['punteggio'], []).append(s)
    # Prendi solo i gruppi con almeno 2 squadre
    spareggiabili = [g for g in gruppi_pari.values() if len(g) > 1]
    # Prepara la classifica extra
    classifica_extra = []
    for gruppo in spareggiabili:
        # Inizializza punteggi e extra usati
        for s in gruppo:
            sc = Squadra.query.get(s['id'])
            extra_assoc = SquadraConcorrente.query.filter_by(squadra_id=sc.id, tipo='extra').all()
            extra = [Concorrente.query.get(e.concorrente_id) for e in extra_assoc]
            s['extra_aggiunti'] = []
            s['extra_punteggio'] = 0
            s['extra_list'] = extra
        # Spareggio progressivo
        step = 0
        gruppo_corrente = gruppo.copy()
        while len(gruppo_corrente) > 1 and step < max(len(s['extra_list']) for s in gruppo_corrente):
            for s in gruppo_corrente:
                if step < len(s['extra_list']):
                    s['extra_punteggio'] += s['extra_list'][step].punteggio
                    s['extra_aggiunti'].append({'nome': s['extra_list'][step].nome, 'punteggio': s['extra_list'][step].punteggio})
            # Riordina e trova nuovi gruppi di parità
            for s in gruppo_corrente:
                s['totale'] = s['punteggio'] + s['extra_punteggio']
            gruppo_corrente.sort(key=lambda x: x['totale'], reverse=True)
            punteggi_map = {}
            for s in gruppo_corrente:
                punteggi_map.setdefault(s['totale'], []).append(s)
            gruppo_corrente = [s for g in punteggi_map.values() if len(g) > 1 for s in g]
            step += 1
        # Aggiungi risultati finali
        for s in gruppo:
            # Calcola il punteggio totale: principali + extra_punteggio accumulato
            s['totale'] = s['punteggio'] + s['extra_punteggio']
            classifica_extra.append(s)
    # Ordina la classifica extra
    classifica_extra.sort(key=lambda x: x['totale'], reverse=True)
    return render_template('classifica_extra.html', classifica=classifica_extra)

@app.route('/visualizza_squadre')
def visualizza_squadre():
    squadre = Squadra.query.all()
    # Per ogni squadra, aggiungi la lista dei concorrenti extra
    for squadra in squadre:
        # Tutti i concorrenti associati alla squadra
        principali_assoc = SquadraConcorrente.query.filter_by(squadra_id=squadra.id, tipo='principale').all()
        extra_assoc = SquadraConcorrente.query.filter_by(squadra_id=squadra.id, tipo='extra').all()
        squadra.concorrenti = [Concorrente.query.get(sc.concorrente_id) for sc in principali_assoc]
        squadra.extra_concorrenti = [Concorrente.query.get(sc.concorrente_id) for sc in extra_assoc]
    return render_template('visualizza_squadre.html', squadre=squadre)

@app.route('/visualizza_concorrenti')
def visualizza_concorrenti():
    concorrenti = Concorrente.query.all()
    return render_template('visualizza_concorrenti.html', concorrenti=concorrenti)

@app.route('/reset', methods=['POST', 'GET'])
def reset():
    # Elimina tutte le squadre
    SquadraConcorrente.query.delete()
    Squadra.query.delete()
    # Azzera tutti i punteggi dei concorrenti
    for c in Concorrente.query.all():
        c.punteggio = 0
    db.session.commit()
    flash('Squadre eliminate e punteggi azzerati!')
    return redirect(url_for('home'))

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/aggiungi_squadra', methods=['GET', 'POST'])
def aggiungi_squadra():
    concorrenti = Concorrente.query.all()
    concorrenti_dict = [{'id': c.id, 'nome': c.nome} for c in concorrenti]
    extra_concorrenti = []
    scelti_ids = []
    if request.method == 'POST':
        nome_squadra = request.form.get('nome_squadra')
        scelti_ids = request.form.getlist('concorrenti')
        scelti_ids = [int(i) for i in scelti_ids if i.isdigit()]
        if not nome_squadra or len(scelti_ids) != 3:
            flash('Devi inserire il nome della squadra e selezionare esattamente 3 concorrenti!')
            extra_concorrenti = [c for c in concorrenti if c.id not in scelti_ids]
            return render_template('aggiungi_squadra.html', concorrenti=concorrenti, concorrenti_dict=concorrenti_dict, extra_concorrenti=extra_concorrenti)
        # Salva la squadra
        nuova_squadra = Squadra(nome=nome_squadra)
        db.session.add(nuova_squadra)
        db.session.commit()
        # Associa i concorrenti principali
        for cid in scelti_ids:
            db.session.add(SquadraConcorrente(squadra_id=nuova_squadra.id, concorrente_id=cid, tipo='principale'))
        # Associa i concorrenti extra (se presenti nel form)
        extra_ids = request.form.getlist('extra_concorrenti')
        for eid in extra_ids:
            if eid.isdigit():
                db.session.add(SquadraConcorrente(squadra_id=nuova_squadra.id, concorrente_id=int(eid), tipo='extra'))
        db.session.commit()
        flash('Squadra aggiunta con successo!')
        return redirect(url_for('home'))
    # GET: mostra solo la selezione iniziale
    return render_template('aggiungi_squadra.html', concorrenti=concorrenti, concorrenti_dict=concorrenti_dict, extra_concorrenti=[])

@app.route('/gestione_punteggi', methods=['GET', 'POST'])
def gestione_punteggi():
    concorrenti = Concorrente.query.all()
    if request.method == 'POST':
        for c in concorrenti:
            nuovo_punteggio = request.form.get(f'punteggio_{c.id}')
            if nuovo_punteggio is not None:
                try:
                    c.punteggio = int(nuovo_punteggio)
                except ValueError:
                    pass
        db.session.commit()
        flash('Punteggi aggiornati!')
        return redirect(url_for('gestione_punteggi'))
    return render_template('gestione_punteggi.html', concorrenti=concorrenti)

@app.route('/aggiorna_punteggio/<int:cid>/<delta>', methods=['POST'])
def aggiorna_punteggio(cid, delta):
    try:
        delta = int(delta)
    except ValueError:
        return jsonify({'success': False, 'error': 'Delta non valido'}), 400
    c = Concorrente.query.get(cid)
    if c:
        c.punteggio += delta
        db.session.commit()
        return jsonify({'success': True, 'punteggio': c.punteggio})
    return jsonify({'success': False}), 404

@app.route('/classifica')
def classifica():
    squadre = Squadra.query.all()
    classifica = []
    for s in squadre:
        # Prendi solo i concorrenti associati come principali
        principali_assoc = SquadraConcorrente.query.filter_by(squadra_id=s.id, tipo='principale').all()
        principali = [Concorrente.query.get(sc.concorrente_id) for sc in principali_assoc]
        somma = sum([c.punteggio for c in principali])
        classifica.append({'nome': s.nome, 'punteggio': somma})
    classifica.sort(key=lambda x: x['punteggio'], reverse=True)
    # Calcola se ci sono punteggi doppi
    punteggi = [s['punteggio'] for s in classifica]
    has_pari = len(punteggi) != len(set(punteggi))
    return render_template('classifica.html', classifica=classifica, has_pari=has_pari)
