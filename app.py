
import random

from flask import Flask, redirect, render_template, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///strunfo.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# MODELO DO BANCO DE DADOS
class Card(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    img = db.Column(db.String(100), nullable=False)
    raridade = db.Column(db.String(20), nullable=False)
    força = db.Column(db.Integer, nullable=False)
    habilidades_poderes = db.Column(db.Integer, nullable=False)
    defesa_vida = db.Column(db.Integer, nullable=False)
    velocidade = db.Column(db.Integer, nullable=False)

    def __repr__(self):
        return f"<Card {self.id}: {self.nome}>"


# CARTAS INICIAIS
cartas = {
    "Jotaro": {
        "nome": "Jotaro Kujo",
        "img": "jotaro.jpg",
        "raridade": "epica",
        "força": 90,
        "habilidades_poderes": 85,
        "defesa_vida": 80,
        "velocidade": 40,
    },

    "Dio": {
        "nome": "Dio Brando",
        "img": "dio.jpeg",
        "raridade": "lendaria",
        "força": 60,
        "habilidades_poderes": 95,
        "defesa_vida": 60,
        "velocidade": 80,
    },

    "Joseph": {
        "nome": "Joseph Joestar",
        "img": "joseph.jpeg",
        "raridade": "rara",
        "força": 65,
        "habilidades_poderes": 95,
        "defesa_vida": 80,
        "velocidade": 60,
    },
}


# CRIAR BANCO E INSERIR CARTAS INICIAIS
with app.app_context():
    db.create_all()

    if Card.query.count() == 0:
        for carta in cartas.values():
            nova = Card(**carta)
            db.session.add(nova)

        db.session.commit()


# PÁGINA INICIAL
@app.route("/")
def index():
    filtro = request.args.get("raridade", "todas")

    if filtro == "todas":
        cartas = Card.query.all()
    else:
        cartas = Card.query.filter_by(raridade=filtro).all()

    return render_template("index.html", cartas=cartas, filtro=filtro)


# REGRAS
@app.route("/regras")
def regras():
    return render_template("regras.html")


# PACOTINHO
@app.route("/pacotinho")
def pacotinho():
    cartas_disponiveis = Card.query.all()

    if not cartas_disponiveis:
        return redirect("/")

    carta = random.choice(cartas_disponiveis)

    return redirect(f"/duelo/{carta.id}")


# ESCOLHER ATRIBUTO
@app.route("/duelo/<int:id>")
def escolher_atributo(id):
    minha = db.get_or_404(Card, id)

    return render_template(
        "atributo.html",
        carta=id,
        minha=minha
    )


# RESULTADO DO DUELO
@app.route("/duelo/<int:id>/<atributo>")
def resultado(id, atributo):
    minha = db.get_or_404(Card, id)

    atributos = [
        "força",
        "habilidades_poderes",
        "defesa_vida",
        "velocidade"
    ]

    if atributo not in atributos:
        return redirect(f"/duelo/{id}")

    outras = Card.query.filter(Card.id != id).all()

    if not outras:
        outras = [minha]

    adversaria = random.choice(outras)

    valor_minha = getattr(minha, atributo)
    valor_adversaria = getattr(adversaria, atributo)

    if valor_minha > valor_adversaria:
        resultado = "Você venceu!"

    elif valor_minha < valor_adversaria:
        resultado = "Você perdeu!"

    else:
        resultado = "Empate!"

    poder_total = (
        minha.força
        + minha.habilidades_poderes
        + minha.defesa_vida
        + minha.velocidade
    )

    return render_template(
        "resultado.html",
        atributo=atributo,
        minha=minha,
        adversaria=adversaria,
        resultado=resultado,
        poder_total=poder_total
    )


# PÁGINA DE CRIAÇÃO
@app.route("/criar")
def criar():
    return render_template("criar.html")


# SALVAR CARTA CRIADA
@app.route("/carta_criada", methods=["POST"])
def carta_criada():
    nome = request.form["nome"]
    imagem = request.form["imagem"]
    raridade = request.form["raridade"]

    try:
        força = int(request.form["força"])
        habilidades_poderes = int(request.form["habilidades_poderes"])
        defesa_vida = int(request.form["defesa_vida"])
        velocidade = int(request.form["velocidade"])
    except (ValueError, KeyError):
        return "Valores dos atributos inválidos!", 400

    nova = Card(
        nome=nome,
        img=imagem,
        raridade=raridade,
        força=força,
        habilidades_poderes=habilidades_poderes,
        defesa_vida=defesa_vida,
        velocidade=velocidade
    )

    db.session.add(nova)
    db.session.commit()

    poder_total = força + habilidades_poderes + defesa_vida + velocidade

    return render_template(
        "carta_criada.html",
        chave=nova.id,
        nome=nome,
        imagem=imagem,
        raridade=raridade,
        força=força,
        habilidades_poderes=habilidades_poderes,
        defesa_vida=defesa_vida,
        velocidade=velocidade,
        poder_total=poder_total
    )


if __name__ == "__main__":
    app.run(debug=True)
