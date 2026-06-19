# concorrenti (nome, cognome, foto )
from app import db, Concorrente

def inserisci_concorrenti():
    concorrenti = [
        {'nome': 'Noemi Ferrara & Sofia Cirino', 'cognome': ''},
        {'nome': 'Benedetta Lettieri', 'cognome': ''},
        {'nome': 'Gloria Bagnara', 'cognome': ''},
        {'nome': 'Adriano Russo', 'cognome': ''},
        {'nome': 'Annamaria Penna', 'cognome': ''},
        {'nome': 'Angelica Molinari & Carmine Giannattasio', 'cognome': ''},
        {'nome': 'Marialuce Volpe', 'cognome': ''},
        {'nome': 'Mario Maffei', 'cognome': ''},
        {'nome': 'Valentina De Maio & Andrea Del Regno', 'cognome': ''},
        {'nome': 'Loris De Girolamo', 'cognome': ''},
        {'nome': "Andrea D'Amato", 'cognome': ''},
        {'nome': 'Gaetano De Maio & Rosario Pirolo', 'cognome': ''},
        {'nome': 'Mesia Turco & Marika Penna', 'cognome': ''},
    ]
    # Cancella tutti i concorrenti prima di inserirli
    Concorrente.query.delete()
    db.session.commit()
    for c in concorrenti:
        db.session.add(Concorrente(**c))
    db.session.commit()

if __name__ == '__main__':
    from app import app
    with app.app_context():
        inserisci_concorrenti()
        print('Concorrenti inseriti!')
