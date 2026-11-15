"""Cria os barbeiros e as janelas de atendimento do ambiente local, sem clientes nem agendamentos.

Mesmos dados de app/repositories/demo.py: Barbeiro 1, 2 e 3 (barbeiroN@exemplo.com) e janela
aberta das 09:30 às 11:30 para cada um, por 30 dias a partir de 14/11/2026.
Repetível: não duplica barbeiro (pelo e-mail) nem janela (barbeiro + data).

Uso: python scripts/popular_dados_iniciais.py [--inicio AAAA-MM-DD] [--dias N]
     (usa DATABASE_URL; rode antes scripts/criar_banco.py)
"""
import argparse
import os
import secrets
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import select  # noqa: E402
from werkzeug.security import generate_password_hash  # noqa: E402

from app import create_app  # noqa: E402
from app.models import Barbeiro, JanelaAtendimento, db  # noqa: E402
from app.repositories.demo import DIAS_DEMO, INICIO_DEMO, JANELA  # noqa: E402


def _barbeiros():
    """Barbeiros 1 a 3; cria só os que faltam. Devolve (barbeiros, quantos criou)."""
    barbeiros, criados = [], 0
    for n in (1, 2, 3):
        email = f"barbeiro{n}@exemplo.com"
        b = db.session.scalar(select(Barbeiro).where(Barbeiro.email == email))
        if b is None:
            # Senha aleatória descartável: ninguém entra no painel com estes usuários
            b = Barbeiro(nome=f"Barbeiro {n}", email=email, papel="barbeiro",
                         senha_hash=generate_password_hash(secrets.token_urlsafe(16)))
            db.session.add(b)
            criados += 1
        barbeiros.append(b)
    db.session.flush()
    return barbeiros, criados


def _janelas(barbeiros, inicio, dias):
    """Janela aberta por barbeiro e dia, só onde o barbeiro ainda não tem janela na data."""
    criadas = 0
    for d in range(dias):
        dia = inicio + timedelta(days=d)
        for b in barbeiros:
            ja_tem = db.session.scalar(select(JanelaAtendimento.id_janela).where(
                JanelaAtendimento.barbeiro_id == b.id_barbeiro, JanelaAtendimento.data == dia))
            if ja_tem is None:
                db.session.add(JanelaAtendimento(barbeiro_id=b.id_barbeiro, data=dia, tipo="aberto",
                                                 hora_inicio=JANELA[0], hora_fim=JANELA[1]))
                criadas += 1
    return criadas


def popular(url=None, inicio=INICIO_DEMO, dias=DIAS_DEMO):
    config = {"SECRET_KEY": os.environ.get("SECRET_KEY") or secrets.token_hex(16)}  # o script não atende requisições
    if url:
        config["SQLALCHEMY_DATABASE_URI"] = url
    app = create_app(config)
    with app.app_context():
        barbeiros, n_barbeiros = _barbeiros()
        n_janelas = _janelas(barbeiros, inicio, dias)
        db.session.commit()
    print(f"Barbeiros criados agora: {n_barbeiros}. Janelas criadas agora: {n_janelas}.")
    return app


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # acentos no terminal do Windows
    parser = argparse.ArgumentParser(description="Cria barbeiros e janelas de atendimento iniciais.")
    parser.add_argument("--inicio", type=date.fromisoformat, default=INICIO_DEMO, help="primeiro dia (AAAA-MM-DD)")
    parser.add_argument("--dias", type=int, default=DIAS_DEMO, help="quantidade de dias com janela")
    args = parser.parse_args()
    popular(inicio=args.inicio, dias=args.dias)
