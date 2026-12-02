"""Contratados, vencedores e participantes nos ZIPs mensais da CGU guardados no acervo."""

import csv
import io
import re
import zipfile
from collections.abc import Collection, Iterator
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import sqlalchemy as sa

from base import cadastros_em_retrato as cadastros
from base import cnpj as cnpjs
from base import retratos
from base.arquivo.lote_brasil2 import (
    CODIFICACAO_DOS_CSV,
    LIMITE_DO_CAMPO,
    SEPARADOR,
    tem_cpf_no_texto,
)
from base.parquet import LINHAGEM, gravar_se_mudou
from base.pgfn import pessoas_pela_receita
from src.versao_do_codigo import versao_do_codigo

TABELA = "cgu_compras_federais"
COMPRAS = "transparencia-compras"
LICITACOES = "transparencia-licitacoes"
CERTAME = ("Código UG", "Código Modalidade Compra", "Número Licitação")
ITEM = "Código Item Compra"
CHAVE = ["papel", "codigo_ug", "modalidade", "numero", "item", "cnpj"]
COLUNAS = [*CHAVE, "cnpj_basico", "aconteceu_em", "publicado_em", "valor"]
CAMPOS_CONTRATO = (
    "Código UG",
    "Número do Contrato",
    "Código Contratado",
    "Data Assinatura Contrato",
    "Data Início Vigência",
    "Data Publicação DOU",
    "Valor Inicial Compra",
)


def _linhas(
    arquivo: zipfile.ZipFile, membro: str, campos: tuple[str, ...]
) -> Iterator[dict[str, str]]:
    nomes = [
        n
        for n in arquivo.namelist()
        if re.fullmatch(r"[0-9]{6}_.+\.csv", n)
        and retratos.nome_da_coluna(n[7:-4]) == membro
    ]
    if len(nomes) != 1:
        raise ValueError(f"CGU: esperado um CSV de {membro} no ZIP")
    with (
        arquivo.open(nomes[0]) as bruto,
        io.TextIOWrapper(bruto, encoding=CODIFICACAO_DOS_CSV, newline="") as texto,
    ):
        leitor = csv.reader(texto, delimiter=SEPARADOR)
        cabecalho = next(leitor, [])
        if not all(cabecalho.count(c) == 1 for c in campos):
            raise ValueError(f"CGU: cabeçalho inesperado em {membro}")
        indices = [cabecalho.index(c) for c in campos]
        for valores in leitor:
            if len(valores) != len(cabecalho):
                raise ValueError(f"CGU: linha incompleta em {membro}")
            yield {
                campo: valores[i].strip()
                for campo, i in zip(campos, indices, strict=True)
            }


def _cnpj(documento: str) -> str | None:
    cnpj = cnpjs.completo(documento)
    if not cnpj or not cnpj.isdigit() or not cnpjs.dv_confere(cnpj):
        return None
    if cnpj.startswith("000") and cnpjs.cpf_confere(cnpj[3:]):
        return None
    return cnpj


def _data(texto: str) -> date | None:
    if not re.fullmatch(r"[0-9]{2}/[0-9]{2}/[0-9]{4}", texto):
        return None
    try:
        dia, mes, ano = texto.split("/")
        return date(int(ano), int(mes), int(dia))
    except ValueError:
        return None


def _valor(texto: str) -> float | None:
    if not re.fullmatch(r"-?(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+)(?:,[0-9]+)?", texto):
        return None
    return float(texto.replace(".", "").replace(",", "."))


def _numero(texto: str) -> bool:
    """Aceita números administrativos simples ou com ano separado; exclui documento pessoal."""
    return bool(
        re.fullmatch(r"[0-9]+(?:[/.-][0-9]+)*", texto)
    ) and not tem_cpf_no_texto((texto,))


def _contratos(arquivo: zipfile.ZipFile) -> Iterator[dict]:
    for r in _linhas(arquivo, "COMPRAS", CAMPOS_CONTRATO):
        cnpj = _cnpj(r["Código Contratado"])
        if (
            not cnpj
            or not re.fullmatch(r"[0-9]{1,6}", r["Código UG"])
            or not _numero(r["Número do Contrato"])
        ):
            continue
        yield {
            "papel": "contratado",
            "codigo_ug": r["Código UG"],
            "modalidade": "",
            "numero": r["Número do Contrato"],
            "item": "",
            "cnpj": cnpj,
            "cnpj_basico": cnpj[:8],
            "valor": _valor(r["Valor Inicial Compra"]),
            "aconteceu_em": _data(r["Data Assinatura Contrato"])
            or _data(r["Data Início Vigência"]),
            "publicado_em": _data(r["Data Publicação DOU"]),
        }


def _chave_certame(r: dict[str, str]) -> tuple[str, str, str]:
    return r["Código UG"], r["Código Modalidade Compra"], r["Número Licitação"]


def _licitacoes(arquivo: zipfile.ZipFile) -> Iterator[dict]:
    datas = {}
    for r in _linhas(
        arquivo, "LICITACAO", (*CERTAME, "Data Abertura", "Data Resultado Compra")
    ):
        chave = _chave_certame(r)
        par = (_data(r["Data Abertura"]), _data(r["Data Resultado Compra"]))
        # Datas conflitantes não identificam uma publicação segura para o item.
        datas[chave] = par if datas.get(chave, par) == par else (None, None)
    for papel, membro, documento, valores in (
        ("vencedor", "ITEMLICITACAO", "Código Vencedor", ("Valor Item",)),
        ("participante", "PARTICIPANTESLICITACAO", "Código Participante", ()),
    ):
        for r in _linhas(arquivo, membro, (*CERTAME, ITEM, documento, *valores)):
            cnpj = _cnpj(r[documento])
            ug, modalidade, numero = chave = _chave_certame(r)
            if not (
                cnpj
                and re.fullmatch(r"[0-9]{1,6}", ug)
                and re.fullmatch(r"[0-9]{1,3}", modalidade)
                and _numero(numero)
                and (not r[ITEM] or _numero(r[ITEM]))
            ):
                continue
            abertura, resultado = datas.get(chave, (None, None))
            yield {
                "papel": papel,
                "codigo_ug": ug,
                "modalidade": modalidade,
                "numero": numero,
                "item": r[ITEM],
                "cnpj": cnpj,
                "cnpj_basico": cnpj[:8],
                "valor": _valor(r.get("Valor Item", "")),
                "aconteceu_em": abertura or resultado,
                "publicado_em": resultado,
            }


def ler(conteudo: bytes, fonte: str) -> list[dict]:
    """Devolve apenas os campos estruturados dos registros com CNPJ numérico válido."""
    # Os textos de objeto podem superar o limite padrão do CSV mesmo quando não são projetados.
    csv.field_size_limit(LIMITE_DO_CAMPO)
    with zipfile.ZipFile(io.BytesIO(conteudo)) as arquivo:
        if fonte == COMPRAS:
            return list(_contratos(arquivo))
        if fonte == LICITACOES:
            return list(_licitacoes(arquivo))
    raise ValueError("CGU: fonte desconhecida")


def _versoes(arquivos: list[tuple[str, retratos.Retrato]]) -> pd.DataFrame:
    anteriores: dict[tuple, tuple[dict, datetime]] = {}
    urls_vistas: set[str] = set()
    linhas = []
    for fonte, retrato in arquivos:
        for linha in ler(retratos.original(retrato.caminho), fonte):
            chave = tuple(linha[c] for c in CHAVE)
            anterior = anteriores.get(chave)
            if anterior and anterior[0] == linha:
                continue
            if anterior and anterior[1] == retrato.baixado_em:
                raise ValueError(
                    "CGU: mesma chave com valores diferentes na mesma coleta"
                )
            data_publica = linha["publicado_em"] or retrato.dia
            if anterior or retrato.url in urls_vistas:
                data_publica = max(data_publica, retrato.dia)
            anteriores[chave] = (linha, retrato.baixado_em)
            linhas.append(
                {
                    **linha,
                    "disponivel_em": data_publica,
                    "visto_em": retrato.baixado_em.isoformat(),
                    "origem_sha256": retrato.sha256,
                    "origem_coletada_em": retrato.baixado_em.isoformat(),
                }
            )
        urls_vistas.add(retrato.url)
    tabela = pd.DataFrame(linhas, columns=[*COLUNAS, *retratos.CARIMBOS])
    return tabela.astype(
        {**dict.fromkeys([*CHAVE, "cnpj_basico"], "string"), "valor": "Float64"}
    )


def montar(
    conexao: sa.Connection,
    pasta: Path,
    agora: datetime,
    pessoas: Collection[str] | np.ndarray | None = None,
    refazer: bool = False,
) -> dict[str, dict[str, int]]:
    """Reconstrói as versões observadas e confere a classificação atual da Receita a cada carga."""
    arquivos = sorted(
        (
            (f, r)
            for f in (COMPRAS, LICITACOES)
            for r in retratos.retratos(conexao, f, com_voltas=True)
        ),
        key=lambda par: (par[1].baixado_em, par[1].url),
    )
    if not arquivos:
        return {}
    tabela = _versoes(arquivos)
    raizes = cnpjs.ordenados(cnpjs.raizes_em_numeros(tabela["cnpj_basico"]))
    restritas = (
        pessoas_pela_receita(conexao, raizes)
        if pessoas is None
        else cadastros.como_numeros(pessoas)
    )
    tabela = tabela.assign(
        trata_como_pessoa=cadastros.de_pessoa(tabela, restritas),
        montado_em=agora.isoformat(),
        versao_do_codigo=versao_do_codigo(),
    )
    origens = [{"url": r.url, "sha256": r.sha256} for _, r in arquivos]
    gravar_se_mudou(
        tabela,
        pasta / TABELA / "compras",
        origens,
        [*CHAVE, "visto_em"],
        carimbos=LINHAGEM,
    )
    return {TABELA: {"arquivos": len(arquivos), "na_tabela": len(tabela)}}
