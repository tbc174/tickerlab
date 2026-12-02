"""Compras federais nos ZIPs do arquivista, com registros inteiramente sintéticos."""

import hashlib
import io
import zipfile
from datetime import UTC, date, datetime
from pathlib import Path

import pandas as pd
import pytest

from base import porta
from base.dicionario import TABELAS
from src.banco import coletas

TABELA = "cgu_compras_federais"
PASTA = Path(__file__).parent / "arquivos" / "cgu_compras"
COLETA = datetime(2026, 1, 20, 12, tzinfo=UTC)
EMPRESA = "11222333000181"


def _zip(padrao, trocar=None):
    gravado = io.BytesIO()
    with zipfile.ZipFile(gravado, "w", zipfile.ZIP_DEFLATED) as arquivo:
        for csv in sorted(PASTA.glob(padrao)):
            texto = csv.read_text(encoding="utf-8")
            if trocar:
                texto = texto.replace(*trocar)
            arquivo.writestr(csv.name, texto.encode("latin-1"))
    return gravado.getvalue()


def test_contrato_tem_data_publica_e_licenca_do_arquivista():
    from base.contrato import contrato_da_tabela
    from src.banco.coletas import licenca_da_fonte

    assert TABELA in TABELAS
    tabela = TABELAS[TABELA]
    assert tabela.pessoa is False
    assert tabela.datas["publico_em"] == "disponivel_em"
    assert contrato_da_tabela(TABELA, tabela)["licenca"] == licenca_da_fonte(
        "transparencia-compras"
    )


def test_zip_de_compras_devolve_so_o_contratado_com_cnpj_valido():
    from base import cgu_compras

    linhas = cgu_compras.ler(_zip("*Compras.csv"), "transparencia-compras")
    assert [r["cnpj"] for r in linhas] == [EMPRESA]
    assert linhas[0]["valor"] == 1234.56
    assert linhas[0]["publicado_em"] == date(2026, 1, 5)
    assert "MARCADOR" not in str(linhas) and "TEXTO LIVRE" not in str(linhas)


def test_licitacao_liga_datas_pela_ug_modalidade_e_numero_sem_criar_pessoa():
    from base import cgu_compras

    linhas = cgu_compras.ler(_zip("*Licita*.csv"), "transparencia-licitacoes")
    assert len(linhas) == 3 and all(r["cnpj"] == EMPRESA for r in linhas)
    assert {r["papel"] for r in linhas} == {"vencedor", "participante"}
    for linha in linhas:
        assert linha["publicado_em"] == (
            date(2026, 1, 8) if linha["codigo_ug"] == "990001" else None
        )
        assert linha["valor"] == (15.25 if linha["papel"] == "vencedor" else None)


def _guardar(banco, fonte, conteudo, quando):
    url = f"https://example.invalid/{fonte}/202601.zip"
    coletas.com_registro(fonte, lambda _: conteudo)(url)
    with banco.begin() as conexao:
        conexao.execute(
            coletas.coletas.update()
            .where(
                coletas.coletas.c.url == url,
                coletas.coletas.c.sha256 == hashlib.sha256(conteudo).hexdigest(),
            )
            .values(baixado_em=quando)
        )


def test_carga_pela_porta_preserva_versoes_e_publicacao(banco, tmp_path):
    from base import cgu_compras
    from base.arquivo.destinos import DESTINOS
    from scripts.carga_fundos_e_reguladores import MODULOS

    assert cgu_compras in MODULOS
    for fonte in (cgu_compras.COMPRAS, cgu_compras.LICITACOES):
        assert DESTINOS[fonte].tabelas == (TABELA,)
    _guardar(banco, cgu_compras.COMPRAS, _zip("*Compras.csv"), COLETA)
    _guardar(banco, cgu_compras.LICITACOES, _zip("*Licita*.csv"), COLETA)
    depois = COLETA.replace(day=22)
    _guardar(
        banco,
        cgu_compras.COMPRAS,
        _zip("*Compras.csv", ("1.234,56", "2.000,00")),
        depois,
    )
    with banco.connect() as conexao:
        for _ in range(2):
            cgu_compras.montar(conexao, tmp_path, depois, pessoas=set())
    tabela = pd.read_parquet(tmp_path / TABELA / "compras.parquet")
    assert set(tabela) == set(TABELAS[TABELA].colunas)
    assert (
        len(tabela) == 5 and not tabela.duplicated(list(TABELAS[TABELA].chaves)).any()
    )
    assert (
        tabela.loc[tabela["codigo_ug"] == "990003", "disponivel_em"].item()
        == COLETA.date()
    )
    assert tabela.loc[tabela["valor"] == 2000, "disponivel_em"].item() == depois.date()
    with porta.Porta(tmp_path) as p:
        antes = p.ler(TABELA, como_era_em="2026-01-19")
    assert (
        len(antes) == 3
        and antes.loc[antes["papel"] == "contratado", "valor"].item() == 1234.56
    )
    with banco.connect() as conexao:
        cgu_compras.montar(
            conexao, tmp_path, depois
        )  # sem Receita: todas as raízes ficam protegidas
    with porta.Porta(tmp_path) as p:
        assert p.ler(TABELA).empty


def test_layout_desconhecido_falha_sem_expor_campos():
    from base import cgu_compras

    with pytest.raises(ValueError, match="cabeçalho inesperado"):
        cgu_compras.ler(
            _zip("*Compras.csv", ("Código Contratado", "OUTRO")), cgu_compras.COMPRAS
        )


@pytest.mark.parametrize("publicacao", ["", "05/01/26", "31/02/2026"])
def test_data_ausente_ou_ilegivel_usa_o_dia_da_coleta(publicacao, tmp_path, banco):
    from base import cgu_compras

    _guardar(
        banco,
        cgu_compras.COMPRAS,
        _zip("*Compras.csv", ("05/01/2026", publicacao)),
        COLETA,
    )
    with banco.connect() as conexao:
        cgu_compras.montar(conexao, tmp_path, COLETA, pessoas=set())
    tabela = pd.read_parquet(tmp_path / TABELA / "compras.parquet")
    assert tabela["disponivel_em"].item() == COLETA.date()
