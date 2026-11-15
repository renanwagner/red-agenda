"""scripts/popular_dados_iniciais.py: barbeiros e janelas iniciais, repetível e sem clientes."""
from datetime import date, time

from sqlalchemy import func, select

from app.models import Agendamento, Barbeiro, Cliente, JanelaAtendimento, db
from scripts import criar_banco, popular_dados_iniciais


def _contar(modelo):
    return db.session.scalar(select(func.count()).select_from(modelo))


def test_cria_tres_barbeiros_e_janelas_sem_clientes(tmp_path):
    url = f"sqlite:///{tmp_path / 'novo.db'}"
    criar_banco.criar_banco(url)
    app = popular_dados_iniciais.popular(url)
    with app.app_context():
        nomes = list(db.session.scalars(select(Barbeiro.nome).order_by(Barbeiro.id_barbeiro)))
        assert nomes == ["Barbeiro 1", "Barbeiro 2", "Barbeiro 3"]
        assert _contar(JanelaAtendimento) == 3 * 30
        janela = db.session.scalar(select(JanelaAtendimento).where(JanelaAtendimento.data == date(2026, 11, 14)))
        assert (janela.hora_inicio, janela.hora_fim, janela.tipo) == (time(9, 30), time(11, 30), "aberto")
        assert _contar(Cliente) == 0 and _contar(Agendamento) == 0


def test_rodar_duas_vezes_nao_duplica(tmp_path):
    url = f"sqlite:///{tmp_path / 'novo.db'}"
    criar_banco.criar_banco(url)
    popular_dados_iniciais.popular(url)
    app = popular_dados_iniciais.popular(url)
    with app.app_context():
        assert _contar(Barbeiro) == 3
        assert _contar(JanelaAtendimento) == 3 * 30
