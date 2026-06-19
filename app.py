from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///fantabgt.db'
app.config['SECRET_KEY'] = 'supersecretkey'
db = SQLAlchemy(app)

# MODELS
class Concorrente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(50), nullable=False)
    cognome = db.Column(db.String(50), nullable=False)
    foto = db.Column(db.String(100), nullable=True)
    punteggio = db.Column(db.Integer, default=0)

class Squadra(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(50), nullable=False, unique=True)
    concorrenti = db.relationship('Concorrente', secondary='squadra_concorrente', backref='squadre')

class SquadraConcorrente(db.Model):
    __tablename__ = 'squadra_concorrente'
    squadra_id = db.Column(db.Integer, db.ForeignKey('squadra.id'), primary_key=True)
    concorrente_id = db.Column(db.Integer, db.ForeignKey('concorrente.id'), primary_key=True)
    tipo = db.Column(db.String(20), nullable=False)  # 'principale' o 'extra'

# ROUTES
from routes import *

if __name__ == '__main__':
    if not os.path.exists('fantabgt.db'):
        with app.app_context():
            db.create_all()
    app.run(debug=False, port=80, host='0.0.0.0')
