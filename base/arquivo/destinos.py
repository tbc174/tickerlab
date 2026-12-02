"""Destino de cada fonte do arquivista: para onde vai o que ela baixa (ADR 0076, série T).

Toda `Fonte.id` de `base/arquivo/fontes.py` tem uma entrada aqui, e um teste quebra o CI se faltar
(ou sobrar) uma. Assim uma fonte não passa dias sendo baixada sem virar tabela sem que ninguém
veja. Quando uma fonte planejada ganhar a tabela, troque o tipo para `tabela` neste arquivo.

Em `onde` vai só o nome da série e do PR (o repositório é público).
"""

from dataclasses import dataclass

from base.arquivo import (
    lote_acervos,
    lote_atencao,
    lote_brasil2,
    lote_cadastros,
    lote_clima,
    lote_commodities,
    lote_commodities_oficiais,
    lote_cvm,
    lote_documentais,
    lote_eua,
    lote_europa_rba,
    lote_licitacoes,
    lote_nordicos,
    lote_patentes,
    lote_reguladores,
    lote_sec,
    lote_selic,
    lote_setoriais,
    lote_tesouro,
)

TABELA = "tabela"  # vira tabela com contrato no catálogo da base
SO_LIGA = "so_liga"  # hoje só liga nomes (rede de relações), sem tabela própria
SO_PESQUISA = (
    "so_pesquisa"  # cópia de pesquisa fora do catálogo: BDI e barras de 1 minuto da B3
)
VIGIA = "vigia"  # só avisa quando o texto (termos, catálogo) muda
PLANEJADA = "planejada"  # guardada, com tabela prevista em um PR já nomeado

TIPOS = (TABELA, SO_LIGA, SO_PESQUISA, VIGIA, PLANEJADA)


@dataclass(frozen=True)
class Destino:
    tipo: str
    tabelas: tuple[str, ...] = ()  # nomes do catálogo (só no tipo `tabela`)
    onde: str = ""  # série e PR (só na `planejada`), ex. "serie-T/T4"
    porque: str = ""  # uma frase (obrigatória fora de `tabela` e `vigia`)


def _tabela(*tabelas: str) -> Destino:
    return Destino(TABELA, tabelas=tabelas)


def _vigia() -> Destino:
    return Destino(VIGIA)


def _planejada(onde: str, porque: str) -> Destino:
    return Destino(PLANEJADA, onde=onde, porque=porque)


def _pesquisa(porque: str) -> Destino:
    return Destino(SO_PESQUISA, porque=porque)


_SO_LIGA_HOJE = "hoje só liga nomes na rede; a tabela própria está prevista"
_B3_FORA_DO_CATALOGO = (
    "barras de 1 minuto em arquivos, fora do catálogo (licença da B3)"
)
_IBOVESPA_FORA_DO_CATALOGO = (
    "fechamento do Ibovespa para o pregão do dia, fora do catálogo (licença da B3)"
)


def _ids(prefixo: str, *sufixos: str) -> tuple[str, ...]:
    return tuple(f"{prefixo}-{sufixo}" for sufixo in sufixos)


_LOTE_EUROPA_RBA_SO_ARQUIVO = (
    "séries de institutos de estatística europeus e da RBA, guardadas como publicadas; "
    "a carga na base de ML (tabelas, contratos, dicionário) é uma fila própria"
)


_LOTE_ORGANISMOS: dict[str, tuple[str, ...]] = {
    "câmbio, juros, inflação e crédito da zona do euro nas séries do BCE": _ids(
        "bce",
        "cambio-dolar",
        "cambio-real",
        "curva-10a",
        "juro-principal",
        "inflacao-ipch",
        "balanco-bancos",
        "juro-credito",
    ),
    "indicador antecedente composto de 12 países na OCDE (Brasil primeiro)": (
        "ocde-cli",
    ),
    "séries da União Europeia no Eurostat (só países da UE)": _ids(
        "eurostat",
        "confianca",
        "desemprego",
        "ipch",
        "juro-longo",
        "pib",
        "producao-industrial",
    ),
    "câmbio, juros, crédito e imóveis nas séries do BIS (marca não comercial)": _ids(
        "bis",
        "cambio",
        "cambio-efetivo-nominal",
        "cambio-efetivo-real",
        "inflacao-longa",
        "juro-dos-bancos-centrais",
        "lacuna-de-credito",
        "preco-de-imoveis",
    ),
    "câmbio, inflação, reservas e perspectivas do FMI (marca não comercial)": _ids(
        "fmi",
        "cambio",
        "inflacao",
        "reservas-do-mundo",
        "weo-bca_ngdpd",
        "weo-ggxwdg_ngdp",
        "weo-ngdp_rpch",
        "weo-pcpipch",
    ),
    "indicadores do Banco Mundial para o Brasil e para o mundo": _ids(
        "worldbank",
        "brasil",
        "qeds-brasil",
        "mundo-fp-cpi-totl-zg",
        "mundo-ny-gdp-mktp-kd-zg",
        "mundo-sp-pop-totl",
    ),
    "emissores de LEI e autoridades de registro do GLEIF": _ids(
        "gleif", "emissores", "autoridades-de-registro"
    ),
    "clima mensal por ponto de cada região cafeeira na NASA POWER": _ids(
        "nasa-power",
        "alta-paulista",
        "bahia-atlantico",
        "cerrado-mineiro",
        "chapada-de-minas",
        "es-montanhas",
        "es-norte",
        "matas-de-minas",
        "mogiana",
        "norte-do-parana",
        "oeste-da-bahia",
        "planalto-da-bahia",
        "rondonia",
        "sul-de-minas",
    ),
    "índices de teleconexão (NAO, AO, PNA) do NOAA CPC": _ids(
        "noaa", "ao", "nao", "pna", "teleconexoes"
    ),
}

_LOTE_NORDICOS_SO_ARQUIVO = (
    "juros e câmbio dos bancos centrais nórdicos guardados como a fonte publica; a tabela com contrato "
    "no catálogo ainda não existe"
)

_LOTE_EUA_SO_ARQUIVO = (
    "dado público do governo dos EUA guardado como publicado; a tabela com contrato no catálogo "
    "ainda não existe (sem pessoa física nas tabelas derivadas)"
)

_LOTE_SEC_SO_ARQUIVO = (
    "dado público da SEC guardado como publicado; a tabela com contrato no catálogo ainda não existe "
    "(sem pessoa física nas tabelas derivadas)"
)

_LOTE_ATENCAO_SO_ARQUIVO = (
    "atenção e texto guardados já filtrados (contagem, tema, tom e índice; nunca pessoa nem texto de "
    "terceiros); a tabela com contrato no catálogo ainda não existe"
)
_LOTE_CADASTROS_SO_ARQUIVO = (
    "cadastro ou lista de sanções guardado como publicado, só pessoa jurídica (a firma individual e a "
    "pessoa física saem antes de guardar); a tabela com contrato no catálogo ainda não existe"
)

_LOTE_SETORIAIS_SO_ARQUIVO = (
    "dado aberto de órgão público brasileiro guardado como publicado; a tabela com contrato no "
    "catálogo ainda não existe (INPI só com os arquivos sem pessoa física)"
)

_LOTE_LICITACOES_SO_ARQUIVO = (
    "licitação e contrato públicos guardados só com pessoa jurídica (LGPD, ADR 0088); a tabela com "
    "contrato no catálogo ainda não existe"
)

_LOTE_CLIMA_SO_ARQUIVO = (
    "clima, fogo e emissões guardados como o órgão publica (chave do FIRMS só no ambiente); a tabela "
    "com contrato no catálogo ainda não existe"
)

_LOTE_ACERVOS_SO_ARQUIVO = (
    "série histórica guardada como a fonte publica (COTAHIST anual, BCB, IBGE, Tesouro, IPEADATA); a "
    "tabela com contrato no catálogo ainda não existe, é uma linha da fila"
)
_LOTE_PATENTES_SO_ARQUIVO = (
    "patentes, marcas e desenhos guardados como o órgão publica (INPI sem pessoa física: só titular "
    "CNPJ e contagens); a tabela com contrato no catálogo ainda não existe"
)

_LOTE_BRASIL2_SO_ARQUIVO = (
    "dado aberto de órgão público brasileiro guardado como publicado, só CNPJ e agregados (a pessoa "
    "física sai antes de guardar, ADR 0088); a tabela com contrato no catálogo ainda não existe"
)

_LOTE_TESOURO_SO_ARQUIVO = (
    "dado aberto do Tesouro Nacional (ODbL) guardado como publicado, só União, entes e títulos (nada por "
    "investidor, ADR 0088); a tabela com contrato no catálogo ainda não existe"
)

_LOTE_REGULADORES_SO_ARQUIVO = (
    "dado aberto de regulador ou operador do setor guardado como publicado, só pessoa jurídica e "
    "agregados (nada por titular ou beneficiário, ADR 0088); a tabela com contrato no catálogo ainda "
    "não existe"
)

_LOTE_COMMODITIES_OFICIAIS_SO_ARQUIVO = (
    "preço de commodity de órgão público guardado como o órgão publica (Comissão Europeia, citando a fonte e "
    "indicando as mudanças); o leitor com tabela no catálogo ainda não existe"
)

_LOTE_COMMODITIES_SO_ARQUIVO = (
    "série de café, commodities ou clima guardada como a fonte publica (USDA, FAO, OIC, CONAB, CFTC, CHC, "
    "INMET e MapBiomas, citando a fonte); o leitor com tabela no catálogo ainda não existe"
)

# GSF e repasse do risco hidrológico: a linha que mais muda o resultado das hidrelétricas; DEC, FEC e
# autos entram na ficha das distribuidoras
_REGULADORES_PLANEJADAS = {
    "ccee-risco-hidrologico": _planejada(
        "hidreletricas/gsf", "GSF e repasse do risco hidrológico por usina e mês"
    ),
    # dos indicadores gerenciais (INDGER), só os comerciais viram tabela (linha 904); os técnicos
    # (subestações, linhas, alimentadores) seguem só no acervo. Os autos de infração (CPF ou CNPJ na mesma
    # coluna: só a linha de CNPJ entra) e os termos de notificação viram tabela no lote 2
    "aneel-fiscalizacao": _tabela(
        "aneel_indicadores_comerciais",
        "aneel_autos_de_infracao",
        "aneel_termos_de_notificacao",
    ),
    "aneel-agentes": _tabela("aneel_agentes"),
    # lote 3 das 300 tabelas pelo CNPJ (linha 904): cadastros do Banco Central e da ANTT, só pessoa jurídica
    "bcb-supervisionadas": _tabela("bcb_supervisionadas"),
    "bcb-cooperativas": _tabela("bcb_cooperativas"),
    "bcb-correspondentes": _tabela("bcb_correspondentes"),
    "bcb-filiais-de-consorcio": _tabela("bcb_filiais_de_consorcio"),
    "bcb-regimes-especiais": _tabela("bcb_regimes_especiais"),
    "antt-operadores-multimodais": _tabela("antt_operadores_multimodais"),
    "antt-seguro-de-responsabilidade-civil": _tabela("antt_seguros_de_transportadores"),
    # conferência de 14/11 (linha 904): ECF por forma de tributação, PAT, TAH, PADOs, homologados e tancagem
    "rfb-renuncias-regime-presumido": _tabela("receita_regime_tributario"),
    "rfb-renuncias-regime-real": _tabela("receita_regime_tributario"),
    "rfb-renuncias-regime-arbitrado": _tabela("receita_regime_tributario"),
    "rfb-renuncias-regime-imunes": _tabela("receita_regime_tributario"),
    "mte-pat-beneficiarias": _tabela("mte_pat"),
    "mte-pat-facilitadoras": _tabela("mte_pat"),
    "mte-pat-fornecedoras": _tabela("mte_pat"),
    "anm-tah": _tabela("anm_tah"),
    "anatel-pados": _tabela("anatel_pados"),
    "anatel-homologados": _tabela("anatel_produtos_homologados"),
    "anp-tancagem": _tabela("anp_tancagem"),
    # conferência de 19/11 (base/cadastros_conferidos_19_11.py)
    "comprasgov-sicaf-ativos": _tabela("comprasgov_sicaf"),
    "comprasgov-sicaf-inativos": _tabela("comprasgov_sicaf"),
    "bps": _tabela("bps_compras"),
    "aneel-inadimplencia": _tabela("aneel_inadimplencia"),
    # das pastas da ANS no lote, as penalidades e o IDSS viram tabela; o resto (sem CNPJ) segue só no acervo
    "ans-qualidade": _tabela("ans_penalidades", "ans_idss"),
    # linha 770: das três pastas da ANS que o lote guarda, as características dos planos viram tabela, ligada
    # ao CNPJ pelo registro da operadora; taxa de cobertura e produtos e prestadores seguem só no acervo
    "ans-cobertura-e-produtos": _tabela("ans_produtos"),
}

# o que o Research vai usar: macro fiscal (RTN, receitas e despesas da União) e dividendos das estatais
_TESOURO_PLANEJADAS = {
    "tesouro-br-rtn": _planejada(
        "tesouro/macro-fiscal",
        "resultado primário mensal, junto com a dívida/PIB do BCB",
    ),
    "tesouro-br-receitas": _planejada(
        "tesouro/macro-fiscal", "receita orçamentária da União por natureza"
    ),
    "tesouro-br-despesas": _planejada(
        "tesouro/macro-fiscal", "despesa paga mensal da União por órgão e função"
    ),
    "tesouro-br-dividendos-estatais": _planejada(
        "tesouro/dividendos-estatais", "dividendos e JCP que cada estatal paga à União"
    ),
}

_LOTE_CVM_SO_ARQUIVO = (
    "dado aberto da CVM (ODbL) guardado como publicado, só fundo, CNPJ e agregado (sem cadastro de "
    "pessoa, ADR 0088); a tabela com contrato no catálogo ainda não existe"
)

# informe mensal de CRI, CRA e OTS (série 6, PR 1): as três fontes juntas nas mesmas duas tabelas
_INFORME_DE_SECURITIZACAO = (
    "securitizacao_certificados",
    "securitizacao_cedente_devedor",
)

DESTINOS: dict[str, Destino] = {
    # CVM
    "cvm-hist-dfp": _tabela("demonstracoes_como_era", "dmpl_como_era", "pareceres_dfp"),
    "cvm-hist-itr": _tabela("demonstracoes_como_era", "dmpl_como_era", "pareceres_itr"),
    "cvm-hist-fre": _tabela(
        "fre_comites",
        "fre_conselho",
        "fre_diversidade",
        "fre_capital_social",
        "fre_empregados",
        "fre_acionistas",
        "fre_acionistas_por_classe",
        "fre_distribuicao_capital",
        "fre_distribuicao_capital_por_classe",
        "fre_partes_relacionadas",
        "fre_eventos_de_capital",
        "fre_proventos",
        "fre_remuneracao",
        "controladas",
    ),
    "cvm-hist-fca": _tabela(
        "fca_geral", "valores_mobiliarios", "emissores", "auditores", "tickers_no_tempo"
    ),
    "cvm-hist-ipe": _tabela(
        "eventos",
        "insolvencia",
        "ma_candidatos",
        "noticias_fatos",
        "noticias_numeros",
        "release_x_oficial",
    ),
    "cvm-hist-vlmo": _tabela("negociacoes"),
    "cvm-hist-cda": _tabela(
        "carteiras_dos_fundos", "carteiras_bloco_8", "cda_cotas", "painel_dos_fundos"
    ),
    "cvm-cda-recente": _tabela(
        "carteiras_dos_fundos", "carteiras_bloco_8", "cda_cotas", "painel_dos_fundos"
    ),
    "cvm-fidc": _tabela("fidc_informe"),
    "cvm-fidc-recente": _tabela("fidc_informe"),
    "cvm-ofertas": _tabela(
        "ofertas_antigas", "ofertas_resolucao_160", "ofertas_cnpj_dos_devedores"
    ),
    "cvm-cadastros": _tabela("cadastro_das_companhias", "cadastro_de_fundos"),
    "cvm-cri": _tabela(*_INFORME_DE_SECURITIZACAO),
    "cvm-cra": _tabela(*_INFORME_DE_SECURITIZACAO),
    "cvm-fiagro": _tabela("cvm_fiagro"),
    "cvm-sancionador": _planejada(
        "serie-T/T4", "processos sancionadores (só PJ e a função)"
    ),
    "cvm-recompra": _planejada("serie-T/T4", "programas de recompra de ações"),
    "cvm-cgvn": _planejada(
        "serie-T/T4", "informe do código de governança, por item e ano"
    ),
    # Banco Central, Tesouro e Receita
    "bcb-scr": _tabela("scr_credito"),
    "bcb-pix-chaves": _planejada("serie-T/T9", _SO_LIGA_HOJE + " (ISPB ao banco)"),
    "tesouro-br-direto": _tabela("curva_juros"),
    "tesouro-br-leiloes": _tabela("curva_juros"),
    # lote BCB e SICONFI da rodada 1 (linha 242 da fila): guardados; a carga na base é a linha seguinte
    "bcb-mercado-imobiliario": _planejada(
        "rodada-1/lote-bcb", "crédito imobiliário do Banco Central, por tipo e região"
    ),
    "bcb-str": _planejada(
        "rodada-1/lote-bcb", "giro, TED e portabilidade de crédito no STR, por dia"
    ),
    "bcb-consorcios": _planejada(
        "rodada-1/lote-bcb", "panorama trimestral dos consórcios, com o dicionário"
    ),
    "bcb-leiloes-selic": _planejada(
        "rodada-1/lote-bcb", "leilões de títulos públicos e de swap cambial do BC"
    ),
    "bcb-tarifas-instituicao": _planejada(
        "rodada-1/lote-bcb", "tarifas de cada banco listado"
    ),
    "bcb-cosif": _planejada(
        "rodada-1/lote-bcb", "balancete mensal (4010) de cada banco listado"
    ),
    "tesouro-br-siconfi-entes": _planejada(
        "rodada-1/lote-bcb", "estados e municípios do SICONFI, com o CNPJ do ente"
    ),
    "tesouro-br-siconfi-entregas": _planejada(
        "rodada-1/lote-bcb", "o que cada estado e capital entregou ao SICONFI"
    ),
    "tesouro-br-siconfi-rreo": _planejada(
        "rodada-1/lote-bcb", "RREO de estados e capitais, por bimestre"
    ),
    "tesouro-br-siconfi-rgf": _planejada(
        "rodada-1/lote-bcb", "RGF do Executivo de estados e capitais, por quadrimestre"
    ),
    "tesouro-br-siconfi-dca": _planejada(
        "rodada-1/lote-bcb", "balanço anual (DCA) de estados e capitais"
    ),
    "tesouro-br-divida": _planejada(
        "serie-T/T7", "estoque e emissões da dívida federal, CAPAG e dívida dos estados"
    ),
    "rfb-cnpj": _tabela(
        "cnpj_situacao_especial",
        "cnpj_situacao_cadastral",
        "cnpj_simples_historico",
        "cnpj_empresas_historico",
        "cnpj_empresas_pj",
        "cnpj_estabelecimentos_pj",
        "cnpj_nomes_pj",
    ),
    "pgfn-divida": _tabela("pgfn_divida"),
    # setoriais
    "anp-vendas-distribuidora": _tabela("anp_vendas"),
    "anp-producao-poco": _planejada("serie-5/PR3", "produção por poço, com o operador"),
    "anp-concessionarios": _tabela("anp_concessionarios"),
    "anp-revendedores": _tabela("anp_revendedores"),
    "anp-revendedores-api": _tabela("anp_revendedores_produtos"),
    "ons-geracao-usina": _tabela("ons_geracao"),
    "ons-capacidade-geracao": _tabela("ons_capacidade"),
    "ons-restricao-eolica-solar": _tabela("ons_restricao"),
    "ccee-pld": _tabela("ccee_pld"),
    "aneel-samp": _tabela("aneel_samp"),
    "anatel-acessos": _tabela("anatel_acessos"),
    "anac-estatistico": _tabela("anac_estatistico"),
    "ans-beneficiarios": _tabela("ans_beneficiarios"),
    "ans-beneficiarios-operadora": _tabela("ans_beneficiarios"),
    "ans-operadoras": _tabela("ans_operadoras"),
    "susep-ses": _tabela("susep_seguros"),
    "susep-cadastro": _tabela("susep_cadastro"),
    "antt-pedagio": _planejada("serie-5/PR1", "praças de pedágio e tráfego"),
    "antt-siade": _tabela("antt_siade"),
    "comexstat": _tabela("comex_cafe", "comex_preco_medio", "comex_urf", "comex_via"),
    # governo, sanções e identificadores
    "cgu-ceis": _tabela("sancoes_cgu"),
    "cgu-cnep": _tabela("sancoes_cgu"),
    "cgu-cepim": _tabela("sancoes_cgu"),
    "cgu-leniencia": _tabela("sancoes_cgu"),
    "djen-partes": _tabela("processos_comunicacoes", "processos_partes", "processos"),
    "djen-processos": _tabela(
        "processos_comunicacoes", "processos_partes", "processos"
    ),
    "cnj-tpu": _tabela("processos"),
    # só uso interno (`coletas.FONTES_SO_INTERNAS`): a tabela nunca sai em tela, API nem exportação
    "datajud-processos": _tabela("processos_datajud", "processos_datajud_movimentos"),
    "antt-autos-de-transito": _planejada(
        "ficha-clara/sinais", "autos de infração de trânsito por CNPJ (espera o layout)"
    ),
    # Ficha Clara, licenças e registros (`base/licencas.py`)
    "anvisa-empresas": _tabela("anvisa_registros"),
    "anvisa-produtos": _tabela("anvisa_registros"),
    "anvisa-cmed": _tabela("cmed_precos"),
    "antt-rntrc": _tabela("antt_rntrc"),
    "mapa-sipeagro": _tabela("mapa_sipeagro"),
    "anatel-outorgas": _tabela("anatel_outorgas"),
    "anm-cadastro-mineiro": _tabela("anm_titulos"),
    "ancine-agentes": _tabela("ancine_agentes"),
    # Ficha Clara, incentivos (`base/incentivos.py`)
    "mme-reidi": _tabela("mme_reidi"),
    "aneel-cde": _tabela("aneel_cde"),
    "bcb-rde-ied": _tabela("bcb_rde_ied"),
    "sefazpe-beneficios": _tabela(
        "sefaz_pe_beneficios"
    ),  # incentivo estadual (linha 578)
    "sefazpe-ordem-cronologica": _tabela("sefaz_pe_ordem_cronologica"),
    "esdados-ordem-cronologica": _tabela("es_ordem_cronologica"),
    # linha 1075: contratos, sanções e fornecedores do SIGA do RJ
    "govrj-contratos": _tabela("rj_contratos"),
    "govrj-sancoes": _tabela("rj_sancoes_fornecedores"),
    "govrj-fornecedores": _tabela("rj_fornecedores"),
    "govrj-compras-diretas": _tabela("rj_compras_diretas"),
    "esdados-contratos": _tabela("es_contratos"),
    "esdados-empenhos": _tabela("es_empenhos"),
    "sefapr-divida-ativa": _tabela(
        "sefa_pr_divida_ativa"
    ),  # dívida ativa do Paraná (linha 755)
    "sefmg-divida-ativa": _tabela(
        "sef_mg_divida_ativa", "sef_mg_parcelamentos"
    ),  # dívida ativa de Minas Gerais (linha 755)
    # financiamentos por CNPJ (`base/financiamentos.py`; o BNDES vem do lote Brasil 2, abaixo)
    "finep-contratacao": _tabela("financiamentos_finep"),
    **{f.id: _tabela("bcb_selic_focus") for f in lote_selic.fontes()},
    # fontes pouco visíveis (ADR 0124): os fatos aprovados viram as tabelas do PR B
    **{
        f.id: _planejada(
            "fontes-pouco-visiveis/PR-B",
            "fatos de dívida e de fundos regionais com página e prova",
        )
        for f in lote_documentais.fontes()
    },
    "tce-pr-pit": _planejada(
        "sinais/PR1-3", "contratos e licitações dos municípios do Paraná"
    ),
    "tce-pr-despesa": _planejada(
        "sinais/PR2-3", "empenhos, liquidações e pagamentos dos municípios do Paraná"
    ),
    "ibama-autos": _planejada("serie-T/T5", "autos de infração ambiental por CNPJ"),
    "ibama-embargos": _tabela("ibama_embargos"),
    # linha 1074 (PR 1): relatórios do RAPP do IBAMA, só pessoa jurídica
    "ibama-rapp-emissoes-atmosfericas": _tabela("ibama_rapp_emissoes_atmosfericas"),
    "ibama-rapp-efluentes-liquidos": _tabela("ibama_rapp_efluentes_liquidos"),
    "ibama-rapp-fontes-energeticas": _tabela("ibama_rapp_fontes_de_energia"),
    "ibama-rapp-residuos-destinador": _tabela("ibama_rapp_residuos_destinados"),
    "ibama-rapp-residuos-transportador": _tabela("ibama_rapp_residuos_transportados"),
    "ibama-rapp-residuos-armazenador": _tabela("ibama_rapp_residuos_armazenados"),
    "mte-lista-suja": _tabela("mte_lista_suja"),
    "gleif-br": _tabela("gleif_ponte"),
    # M&A e intradiários
    "assessoria-igc": _tabela(
        "ma_assessorias", "ma_datas", "ma_negocios", "ma_partes", "ma_regua"
    ),
    "wayback-igc": _tabela(
        "ma_assessorias", "ma_datas", "ma_negocios", "ma_partes", "ma_regua"
    ),
    "b3-negocios": _pesquisa(_B3_FORA_DO_CATALOGO),
    "b3-boletim-pr": _pesquisa(_B3_FORA_DO_CATALOGO),
    "b3-cotahist-dia": _pesquisa(_B3_FORA_DO_CATALOGO),
    "b3-ibov-diario": _pesquisa(_IBOVESPA_FORA_DO_CATALOGO),
    "conab-cafe-safra": _tabela("conab_cafe"),
    "conab-cafe-publicacao": _tabela("conab_cafe"),
    # balanço mundial do café (PR 4)
    "usda-psd-cafe": _tabela("usda_psd_cafe"),
    "faostat-cafe": _tabela("faostat_cafe"),
    "ico-relatorio-mensal": _planejada(
        "cafe/PR4",
        "balanço mundial do café a partir do relatório mensal da ICO em PDF; marca 'não comercial' "
        "registrada, coleta e uso citando a ICO e a data (ADR 0102)",
    ),
    # clima por região cafeeira (plano do café, PR 8): `base/commodities/clima_regiao.py`
    "inmet-bdmep": _tabela("clima_regiao_cafe"),
    "chirps-mensal": _tabela("clima_regiao_cafe"),
    "chirps-historico": _tabela("clima_regiao_cafe"),
    "chirps3-rnl-mensal": _tabela("clima_regiao_cafe"),
    "chirps3-rnl-historico": _tabela("clima_regiao_cafe"),
    "ibge-malha-municipal": _tabela("clima_regiao_cafe"),
    # área de café por município (plano do café, PR 8): `base/commodities/area_municipio.py`
    "mapbiomas-cafe": _tabela("area_cafe_municipio"),
    # lote organismos (dados escondidos, rodada 1): guardado no acervo, tabelas ainda não escritas
    **{
        id_: _planejada("dados-escondidos/rodada-1", porque)
        for porque, ids in _LOTE_ORGANISMOS.items()
        for id_ in ids
    },
    # lote setoriais Brasil (linha 245 da fila, 22/10/2026): guardado no acervo, tabelas ainda não escritas
    **{
        f.id: _planejada("dados-escondidos/rodada-1", _LOTE_SETORIAIS_SO_ARQUIVO)
        for f in lote_setoriais.fontes()
    },
    # lote licitações e contratos (linha 288 da fila, rodada 4): guardado no acervo, tabelas ainda não escritas
    **{
        f.id: _planejada("dados-escondidos/rodada-4", _LOTE_LICITACOES_SO_ARQUIVO)
        for f in lote_licitacoes.fontes()
    },
    "pncp-contratos": _tabela("pncp_contratos"),
    "pncp-contratos-atualizados": _tabela("pncp_contratos"),
    # lote Brasil segunda camada (linhas 259, 260 e 262 da fila, 23/10/2026): guardado no acervo, tabelas ainda não escritas
    **{
        f.id: _planejada("dados-escondidos/brasil-camada-2", _LOTE_BRASIL2_SO_ARQUIVO)
        for f in lote_brasil2.fontes()
    },
    "transparencia-compras": _tabela("cgu_compras_federais"),
    "transparencia-licitacoes": _tabela("cgu_compras_federais"),
    # das operações do BNDES, o arquivo das não automáticas já vira tabela (linha 469)
    "bndes-operacoes": _tabela("financiamentos_bndes"),
    # lote cadastros globais (rodada 4, linha 287): guardado no acervo, tabelas ainda não escritas
    **{
        f.id: _planejada("dados-escondidos/rodada-4", _LOTE_CADASTROS_SO_ARQUIVO)
        for f in lote_cadastros.fontes()
    },
    # menos as sanções de fora, que já viram tabela (`base/sancoes_de_fora.py`)
    **{
        id_: _tabela("sancoes_de_fora")
        for id_ in ("ofac-sdn", "eufsf-sancoes", "ofsi-conlist")
    },
    # lote atenção e texto (rodada 4, linha 289): guardado no acervo, tabelas ainda não escritas
    **{
        f.id: _planejada("dados-escondidos/rodada-4", _LOTE_ATENCAO_SO_ARQUIVO)
        for f in lote_atencao.fontes()
    },
    # lote clima e fogo (rodada 4, linha 290): guardado no acervo, tabelas ainda não escritas
    **{
        f.id: _planejada("dados-escondidos/rodada-4", _LOTE_CLIMA_SO_ARQUIVO)
        for f in lote_clima.fontes()
    },
    # lote patentes e marcas (rodada 4, linha 291): guardado no acervo, tabelas ainda não escritas
    **{
        f.id: _planejada("dados-escondidos/rodada-4", _LOTE_PATENTES_SO_ARQUIVO)
        for f in lote_patentes.fontes()
    },
    # linha 904 (lote 2): depois dos lotes acima, que também listam estas fontes como "só arquivo"
    "inpi-marcas": _tabela("inpi_marcas_titulares"),
    "inpi-patentes-partes": _tabela("inpi_patentes_depositantes"),
    "inpi-desenhos": _tabela("inpi_desenhos_depositantes"),
    "inpi-programas": _tabela("inpi_programas_titulares"),
    # lote acervos históricos (rodada 4, linha 292): guardado no acervo, tabelas ainda não escritas
    **{
        f.id: _planejada("dados-escondidos/rodada-4", _LOTE_ACERVOS_SO_ARQUIVO)
        for f in lote_acervos.fontes()
    },
    # lote CVM (linha 200 da fila, 23/10/2026): guardado no acervo; as tabelas são o lote 2
    **{
        f.id: _planejada("cvm-lote-2/tabelas", _LOTE_CVM_SO_ARQUIVO)
        for f in lote_cvm.fontes()
    },
    "cvm-securitizadoras-ots": _tabela(*_INFORME_DE_SECURITIZACAO),
    # linha 904 (lote 1 das 300 pelo CNPJ): `base/cvm_fip_fii.py`
    "cvm-fip-trimestral": _tabela("fip_informe"),
    "cvm-fip-quadrimestral": _tabela("fip_informe"),
    "cvm-fii-administradores": _tabela("fii_administradores"),
    "cvm-fundos-informe-diario": _planejada(
        "cvm-lote-2/cota-por-fundo",
        "cota, patrimônio e captação diária de cada fundo 555",
    ),
    "cvm-fii-mensal": _tabela("fii_informe_mensal"),
    # do informe trimestral, só os ativos viram tabela: a parte geral repete o mensal, e imóveis e
    # terrenos trazem endereço
    "cvm-fii-trimestral": _tabela("fii_ativos"),
    "cvm-fii-anual": _planejada("cvm-lote-2/tela-de-fii", "informe anual dos FII"),
    "cvm-fii-demonstracoes": _planejada(
        "cvm-lote-2/tela-de-fii", "demonstrações dos FII"
    ),
    # vigias (avisam quando o texto muda)
    **{
        id_: _vigia()
        for id_ in (
            "termos-b3-politica",
            "termos-b3-distribuidores",
            "termos-b3-coleta-automatizada",
            "termos-finra",
            "termos-fred",
            "termos-datajud",
            "termos-sec",
            "termos-ibge",
            "termos-fnc-colombia",
            "termos-igc-robots",
            "termos-igc-privacidade",
            "catalogo-cvm",
            "catalogo-bc",
            "catalogo-tesouro",
            "catalogo-ibama",
            "termos-cecafe-robots",
            "termos-inmet",
            "termos-cnpj-licenca",
            "termos-bce",
            "termos-eurostat",
            "termos-bis",
            "termos-nasa-power",
            "termos-noaa",
            "termos-kraken",
            "termos-yahoo",
            "termos-gdelt",
            "termos-gleif",
            "termos-faostat",
            "termos-chirps",
            "termos-mapbiomas",
            "termos-iex",
            "termos-banco-mundial",
            *lote_eua.termos(),
            *lote_europa_rba.termos(),
            *lote_nordicos.termos(),
            *lote_cadastros.termos(),
            *lote_atencao.termos(),
            *lote_clima.termos(),
            *lote_patentes.termos(),
            *lote_commodities_oficiais.termos(),
        )
    },
    # lote nórdico (linha 511, 05/11/2026): guardado no acervo, tabelas ainda não escritas
    **{
        f.id: _planejada("dados-escondidos/nordicos", _LOTE_NORDICOS_SO_ARQUIVO)
        for f in lote_nordicos.fontes()
    },
    # lote EUA (rodada 1 da pesquisa de dados escondidos, 22/10/2026): guardado como as agências
    # publicam; a carga na base de ML (tabelas, contratos, dicionário) é uma fila própria
    **{
        f.id: _planejada("lote-eua/carga", _LOTE_EUA_SO_ARQUIVO)
        for f in lote_eua.fontes()
    },
    # lote Europa e RBA (linha 512, 05/11/2026): guardado no acervo, tabelas ainda não escritas
    **{
        f.id: _planejada("lote-europa-rba/carga", _LOTE_EUROPA_RBA_SO_ARQUIVO)
        for f in lote_europa_rba.fontes()
    },
    # lote SEC (rodada 4, 23/10/2026): idem, a carga na base de ML é uma fila própria
    **{
        f.id: _planejada("lote-sec/carga", _LOTE_SEC_SO_ARQUIVO)
        for f in lote_sec.fontes()
    },
    # lote Tesouro (linha 202 da fila, 23/10/2026): guardado no acervo; as tabelas ficam para depois
    **{
        f.id: _pesquisa(_LOTE_TESOURO_SO_ARQUIVO)
        for f in lote_tesouro.fontes()
        if f.id not in _TESOURO_PLANEJADAS and f.id != "pgfn-divida-historico"
    },
    **_TESOURO_PLANEJADAS,
    "pgfn-divida-historico": _planejada(
        "pgfn/historico",
        "dívida ativa de todos os trimestres anteriores; `base/pgfn.py` lê só o último retrato, a tabela da "
        "evolução por CNPJ é uma linha da fila",
    ),
    # lote reguladores (linha 203 da fila, 23/10/2026): guardado no acervo; as tabelas ficam para depois
    **{
        f.id: _pesquisa(_LOTE_REGULADORES_SO_ARQUIVO)
        for f in lote_reguladores.fontes()
        if f.id not in _REGULADORES_PLANEJADAS
    },
    **_REGULADORES_PLANEJADAS,
    # commodities: posição dos fundos no café e nos outros agro (CFTC, domínio público)
    "cftc-cot-disaggregated": _tabela("cftc_cot_agro"),
    # lote café, commodities e clima (linha 204 da fila, 03/11/2026): guardado no acervo; leitores depois
    **{
        f.id: _pesquisa(_LOTE_COMMODITIES_SO_ARQUIVO) for f in lote_commodities.fontes()
    },
    # lote commodities oficiais (linha 396 da fila, 05/11/2026): guardado no acervo; leitores depois
    **{
        f.id: _pesquisa(_LOTE_COMMODITIES_OFICIAIS_SO_ARQUIVO)
        for f in lote_commodities_oficiais.fontes()
    },
    # ficha das contrapartes do café (PR 12): a prova dos fatos de `base/conferidas/contrapartes_cafe.csv`
    "contrapartes-cafe": _tabela("contraparte_cafe"),
}


def placar() -> dict[str, int]:
    """Quantas fontes há em cada tipo de destino (todos os tipos aparecem, mesmo com zero)."""
    contagem = dict.fromkeys(TIPOS, 0)
    for destino in DESTINOS.values():
        contagem[destino.tipo] += 1
    return contagem
