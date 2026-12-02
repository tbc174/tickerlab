"""Registro de óleos e graxas lubrificantes da ANP por CNPJ do detentor."""

from io import BytesIO

import pandas as pd

from base.aneel_indicadores import documentos
from base.arquivo.coleta import Cliente

URL = (
    "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/"
    "arquivos-registro/dados-abertos-registro-produtos.csv"
)
# Só a identificação do registro e os atributos técnicos. A fonte também traz
# nomes do detentor e do produtor, marca comercial e observação livre.
COLUNAS = {
    "CNPJ_DETENTOR": "cnpj",
    "REG": "registro",
    "SITUACAO": "situacao",
    "PROCESSO": "processo",
    "ANO": "ano",
    "TIPO_EMPRESA": "tipo_da_empresa",
    "TIPO_PRODUTO": "tipo_do_produto",
    "FINALIDADE": "finalidade",
    "APLICACAO": "aplicacao",
    "ORIGEM": "origem",
    "SAE": "sae",
    "ISO": "iso",
    "NLGI": "nlgi",
    "ND": "nd",
    "COMPOSICAO": "composicao",
    "ACONDICIONAMENTO": "acondicionamento",
}


def ler(conteudo: bytes) -> pd.DataFrame:
    """Lê os registros de produtos de detentores com CNPJ numérico."""
    tabela = pd.read_csv(
        BytesIO(conteudo),
        sep=";",
        encoding="utf-8-sig",
        usecols=list(COLUNAS),
        dtype=str,
        keep_default_na=False,
    ).rename(columns=COLUNAS)
    tipo = tabela["tipo_da_empresa"].str.strip().str.casefold()
    pessoa_fisica = tipo.isin(["f", "pf", "pessoa física", "pessoa fisica"])
    cnpj, _ = documentos(tabela["cnpj"])
    # A regra comum também aceita CNPJ alfanumérico. Este leitor entrega só dígitos.
    incluir = ~pessoa_fisica & cnpj.astype("string").str.fullmatch(
        r"[0-9]{14}", na=False
    )
    return (
        tabela.assign(cnpj=cnpj)
        .loc[incluir, list(COLUNAS.values())]
        .reset_index(drop=True)
    )


def baixar_e_ler(cliente: Cliente) -> pd.DataFrame:
    """Baixa o CSV oficial da ANP e devolve os registros por CNPJ do detentor."""
    return ler(cliente.ler(URL).conteudo)
