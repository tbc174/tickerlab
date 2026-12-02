from pathlib import Path
from unittest.mock import Mock

import pytest

from base import anp_lubrificantes as leitor
from base.arquivo.coleta import Cliente, Resposta

RECORTE = Path(__file__).with_name("arquivos") / "anp_lubrificantes.csv"


def test_baixa_o_csv_e_preserva_os_dois_registros_do_detentor():
    cliente = Mock(spec=Cliente)
    cliente.ler.return_value = Resposta(leitor.URL, RECORTE.read_bytes(), {})

    tabela = leitor.baixar_e_ler(cliente)

    cliente.ler.assert_called_once_with(leitor.URL)
    assert tabela["cnpj"].tolist() == ["09876543000141"] * 2
    assert tabela["registro"].tolist() == ["0007", "0008"]
    assert tabela["tipo_do_produto"].tolist() == ["Óleo", "Graxa"]
    assert tabela["situacao"].tolist() == ["Ativo", "Cancelado"]
    assert tabela["iso"].tolist() == ["68", ""]
    assert set(tabela) == {
        "cnpj",
        "registro",
        "situacao",
        "processo",
        "ano",
        "tipo_da_empresa",
        "tipo_do_produto",
        "finalidade",
        "aplicacao",
        "origem",
        "sae",
        "iso",
        "nlgi",
        "nd",
        "composicao",
        "acondicionamento",
    }


@pytest.mark.parametrize(
    ("documento", "tipo"),
    [
        ("DOCUMENTO SUPRIMIDO", "Pessoa Física"),
        ("09.876.543/0001-41", " pessoa física "),
        ("09.876.543/0001-41", "PF"),
        ("", "Produtor"),
        ("09.876.543/0001-49", "Produtor"),
        ("9876543000141", "Produtor"),
    ],
)
def test_exclui_pessoa_fisica_e_documento_invalido(documento, tipo):
    cabecalho, linha, controle = RECORTE.read_text(encoding="utf-8").splitlines()
    linha = linha.replace("09.876.543/0001-41;Produtor;", f"{documento};{tipo};")
    csv = f"{cabecalho}\n{linha}\n{controle}".encode("utf-8-sig")

    assert leitor.ler(csv)["registro"].tolist() == ["0008"]


def test_recusa_cabecalho_sem_documento_do_detentor():
    conteudo = RECORTE.read_bytes().replace(b"CNPJ_DETENTOR", b"OUTRO_CAMPO")
    with pytest.raises(ValueError, match="CNPJ_DETENTOR"):
        leitor.ler(conteudo)


def test_arquivo_so_com_cabecalho_preserva_as_colunas():
    tabela = leitor.ler(RECORTE.read_bytes().splitlines()[0])
    assert tabela.empty
    assert {"cnpj", "registro", "tipo_do_produto"} <= set(tabela)
