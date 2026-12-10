import os
import re
from nicegui import ui


def formatar_brl(valor: float) -> str:
  numero = float(valor or 0.0)
  sinal = "-" if numero < 0 else ""
  absoluto = abs(numero)
  parte_inteira, parte_decimal = f"{absoluto:,.2f}".split(".")
  inteira_br = parte_inteira.replace(",", ".")
  return f"{sinal}R$ {inteira_br},{parte_decimal}"


def parsear_brl(texto: str, fallback: float = 0.0) -> float:
  if texto is None:
    return fallback
  limpo = str(texto).strip()
  if not limpo:
    return 0.0
  negativo = limpo.startswith("-") or ("(" in limpo and ")" in limpo)
  limpo = re.sub(r"[^\d,\.]", "", limpo)
  if not limpo:
    return 0.0

  if "," in limpo and "." in limpo:
    if limpo.rfind(",") > limpo.rfind("."):
      limpo = limpo.replace(".", "").replace(",", ".")
    else:
      limpo = limpo.replace(",", "")
  elif "," in limpo:
    limpo = limpo.replace(".", "").replace(",", ".")
  elif "." in limpo:
    if limpo.count(".") > 1:
      limpo = limpo.replace(".", "")

  try:
    val = float(limpo)
    return -abs(val) if negativo else val
  except ValueError:
    return fallback


URL_PASTA_CONTRATOS = (
    "https://drive.google.com/drive/folders/1FMJqRQzOFKmrMQ9sJwlvVY9Z5vtKhcZ_"
)

CONTRATOS_INICIAIS = [
    {
        "contrato": "131/2026",
        "processo": "1189/2026",
        "fornecedor": "Consórcio Nova Morato (Makmo / FBS)",
        "secretaria": "Infraestrutura e Obras",
        "modalidade": "Concorrência Eletrônica 002/2026",
        "tipo": "Obra / Contenção e Drenagem",
        "vigencia_meses": 12,
        "execucao_meses": 9,
        "fim_vigencia": "2027-06-15",
        "vl_inicial": 0.0,
        "vl_aditivos": 0.0,
        "vl_executado": 0.0,
        "status_ci": "Amostra Prioritária",
        "url_drive": "https://drive.google.com/open?id=1czHIOodLc59HOSy5DWUSatlrzFVFO6uE",
        "alerta_motivo": (
            "Obra de alta complexidade (R3/R4 - PAC) e valor a confirmar no"
            " PDF/anexos."
        ),
    },
    {
        "contrato": "129/2026",
        "processo": "697/2026",
        "fornecedor": "C.G. Engenharia e Construtora Ltda",
        "secretaria": "Infraestrutura e Obras",
        "modalidade": "Concorrência Eletrônica 003/2026",
        "tipo": "Obra / Pavimentação e Drenagem",
        "vigencia_meses": 12,
        "execucao_meses": 12,
        "fim_vigencia": "2027-05-20",
        "vl_inicial": 0.0,
        "vl_aditivos": 0.0,
        "vl_executado": 0.0,
        "status_ci": "Amostra Prioritária",
        "url_drive": "https://drive.google.com/open?id=15HUpoKiJaFkooG8Jw9JN4zyd4HRoNBhf",
        "alerta_motivo": (
            "Obra de pavimentação/drenagem em múltiplas vias; conferir"
            " planilha orçamentária e medições."
        ),
    },
    {
        "contrato": "128/2026",
        "processo": "11.823/2025",
        "fornecedor": "Stillo Sinal Serviços de Sinalização Ltda",
        "secretaria": "Segurança Cidadã / Mobilidade",
        "modalidade": "Concorrência Eletrônica 005/2025",
        "tipo": "Serviço / Sinalização Viária",
        "vigencia_meses": 6,
        "execucao_meses": 3,
        "fim_vigencia": "2026-12-28",
        "vl_inicial": 0.0,
        "vl_aditivos": 0.0,
        "vl_executado": 0.0,
        "status_ci": "Alerta de Prazo",
        "url_drive": "https://drive.google.com/open?id=1POF5mec4gn_0bFbtUg0HRxdGaGzaYseX",
        "alerta_motivo": (
            "Vigência curta (6 meses) próxima do encerramento; verificar"
            " recebimento provisório/definitivo."
        ),
    },
    {
        "contrato": "001/2026",
        "processo": "A confirmar",
        "fornecedor": "Vargon Comunicação Ltda",
        "secretaria": "A confirmar",
        "modalidade": "Concorrência Pública Presencial",
        "tipo": "Comunicação",
        "vigencia_meses": 12,
        "execucao_meses": 12,
        "fim_vigencia": "2027-03-31",
        "vl_inicial": 0.0,
        "vl_aditivos": 0.0,
        "vl_executado": 0.0,
        "status_ci": "Conferir PDF",
        "url_drive": "https://drive.google.com/open?id=19R6cH-zWVbhV-0JQhqknTpzUf69KVVNJ",
        "alerta_motivo": (
            "Abrir PDF no Drive para conferir objeto completo, valor global e"
            " prazos."
        ),
    },
    {
        "contrato": "105/2026",
        "processo": "1.064/2026",
        "fornecedor": "Phabrica de Produções Serviços de Propaganda e Publicidade Ltda",
        "secretaria": "A confirmar",
        "modalidade": "Dispensa Eletrônica 013/2026",
        "tipo": "Publicação Jornal e DOU",
        "vigencia_meses": 12,
        "execucao_meses": 12,
        "fim_vigencia": "2027-04-30",
        "vl_inicial": 0.0,
        "vl_aditivos": 0.0,
        "vl_executado": 0.0,
        "status_ci": "Dispensa Eletrônica",
        "url_drive": "https://drive.google.com/open?id=1_URjLN7aSv3BkF2fcKtGet92dPPWViOf",
        "alerta_motivo": (
            "Dispensa eletrônica; verificar pesquisa de preços e publicação de"
            " atos."
        ),
    },
    {
        "contrato": "112/2026",
        "processo": "15.782/2025",
        "fornecedor": "Algatech Biotecnologia Ltda",
        "secretaria": "Meio Ambiente / Infraestrutura",
        "modalidade": "Dispensa Eletrônica 012/2026",
        "tipo": "Estudo Hidrológico",
        "vigencia_meses": 6,
        "execucao_meses": 6,
        "fim_vigencia": "2027-01-30",
        "vl_inicial": 0.0,
        "vl_aditivos": 0.0,
        "vl_executado": 0.0,
        "status_ci": "Dispensa Eletrônica",
        "url_drive": "https://drive.google.com/open?id=1vQvkAGGW3PVPSciZCDrLCy-gab7DIpll",
        "alerta_motivo": (
            "Dispensa eletrônica; conferir pesquisa de preços e entrega do"
            " estudo técnico."
        ),
    },
    {
        "contrato": "119/2026",
        "processo": "3307/2026",
        "fornecedor": "Fortunate SM Produções Artísticas Ltda",
        "secretaria": "Cultura e Turismo",
        "modalidade": "Inexigibilidade 031/2026",
        "tipo": "Evento / Contratação Artística",
        "vigencia_meses": 3,
        "execucao_meses": 1,
        "fim_vigencia": "2026-12-20",
        "vl_inicial": 0.0,
        "vl_aditivos": 0.0,
        "vl_executado": 0.0,
        "status_ci": "Inexigibilidade",
        "url_drive": "https://drive.google.com/open?id=1M3Egrj1hRi0GmAp87ZeTgJwC_sJq2X9l",
        "alerta_motivo": (
            "Contratação artística por inexigibilidade; conferir comprovação"
            " de consagração/exclusividade e cachê."
        ),
    },
    {
        "contrato": "134-L/2026",
        "processo": "4286/2026",
        "fornecedor": "Gonçalo Miguel de Carvalho Junior",
        "secretaria": "Administração / Fazenda",
        "modalidade": "Inexigibilidade 042/2026",
        "tipo": "Locação de Imóvel",
        "vigencia_meses": 12,
        "execucao_meses": 12,
        "fim_vigencia": "2027-07-01",
        "vl_inicial": 0.0,
        "vl_aditivos": 0.0,
        "vl_executado": 0.0,
        "status_ci": "Locação / Inexigibilidade",
        "url_drive": "https://drive.google.com/open?id=1CFSuHCgO57KtLMJwNYcax_DmODQ1uS7b",
        "alerta_motivo": (
            "Locação de imóvel por inexigibilidade; verificar laudo de"
            " avaliação, matrícula e finalidade."
        ),
    },
    {
        "contrato": "148/2026",
        "processo": "11.240/2025",
        "fornecedor": "Bloquear Rastreamento Ltda",
        "secretaria": "A confirmar",
        "modalidade": "Dispensa de Licitação 056/2026",
        "tipo": "Rastreadores",
        "vigencia_meses": 12,
        "execucao_meses": 12,
        "fim_vigencia": "2027-06-30",
        "vl_inicial": 0.0,
        "vl_aditivos": 0.0,
        "vl_executado": 0.0,
        "status_ci": "Dispensa de Licitação",
        "url_drive": "https://drive.google.com/open?id=1BIwTuDOHecigDz3Lql7MXC74yTxD6iKv",
        "alerta_motivo": (
            "Dispensa de licitação; conferir justificativa, pesquisa de preços"
            " e instalação."
        ),
    },
    {
        "contrato": "122/2026",
        "processo": "A confirmar",
        "fornecedor": "Conam Consultoria em Administração Municipal Ltda",
        "secretaria": "Administração / Fazenda",
        "modalidade": "Inexigibilidade 019",
        "tipo": "Consultoria em Administração Municipal",
        "vigencia_meses": 12,
        "execucao_meses": 12,
        "fim_vigencia": "2027-06-30",
        "vl_inicial": 0.0,
        "vl_aditivos": 0.0,
        "vl_executado": 0.0,
        "status_ci": "Inexigibilidade",
        "url_drive": "https://drive.google.com/open?id=1ot_ZCOMcfvHW0RFOu1t6sKiO4k-JEjIt",
        "alerta_motivo": (
            "Consultoria por inexigibilidade; verificar singularidade do"
            " serviço e entregas mensais."
        ),
    },
]


def botao_abrir_contrato(url: str, texto: str = "Abrir Contrato no Drive"):
  destino = (url or URL_PASTA_CONTRATOS).strip()
  return ui.link(texto, target=destino, new_tab=True).classes(
      "q-btn q-btn-item non-selectable no-outline q-btn--standard"
      " q-btn--rectangle bg-primary text-white q-px-md q-py-xs text-caption"
      " font-bold"
  ).style("text-decoration: none;")


def calcular_score_risco(item: dict) -> int:
  score = 20
  mod = str(item.get("modalidade", "")).lower()
  tipo = str(item.get("tipo", "")).lower()
  vl_total = float(item.get("vl_inicial", 0.0)) + float(
      item.get("vl_aditivos", 0.0)
  )

  if "dispensa" in mod or "inexigibilidade" in mod:
    score += 30
  if "obra" in tipo or "locação" in tipo or "ti" in tipo or "evento" in tipo:
    score += 20
  if vl_total >= 200000:
    score += 20
  elif vl_total == 0:
    score += 10
  if float(item.get("vl_aditivos", 0.0)) > 0:
    score += 10
  return min(score, 100)


@ui.page("/")
def pagina_contratos():
  contratos = [dict(c) for c in CONTRATOS_INICIAIS]

  with ui.row().classes("w-full justify-between items-center"):
    ui.label(
        "Controle Interno — Monitoramento e Amostragem de Contratos (Francisco"
        " Morato)"
    ).classes("text-h5 font-bold")
    ui.link(
        "Abrir Pasta Completa (CONTRATOS 2026)",
        target=URL_PASTA_CONTRATOS,
        new_tab=True,
    ).classes("text-primary font-bold")

  ui.label(
      "Cada contrato possui botão direto para abrir o PDF no Google Drive —"
      " valores em padrão monetário (R$ 1.234,56) e alertas em vermelho."
  ).classes("text-caption text-grey-7 mb-2")

  with ui.tabs().classes("w-full") as abas:
    aba_painel = ui.tab("Visão Geral e Alertas")
    aba_amostra = ui.tab("Atuação Amostral")
    aba_cadastro = ui.tab("Lançar / Ajustar Contrato")

  container_painel = ui.column().classes("w-full")
  container_amostra = ui.column().classes("w-full")
  container_cadastro = ui.column().classes("w-full")

  filtro_modalidade = ui.input(
      label="Filtrar por modalidade ou palavra-chave (ex.: Inexigibilidade,"
      " Obra, Dispensa)"
  ).classes("w-full md:w-1/2 mb-2")

  def renderizar_tudo(_=None):
    termo = (filtro_modalidade.value or "").strip().lower()
    filtrados = []
    for c in contratos:
      texto_busca = (
          f"{c['contrato']} {c['processo']} {c['fornecedor']} "
          f"{c['secretaria']} {c['modalidade']} {c['tipo']} "
          f"{c['alerta_motivo']}"
      ).lower()
      if not termo or termo in texto_busca:
        copia = dict(c)
        copia["vl_atualizado"] = float(c["vl_inicial"]) + float(c["vl_aditivos"])
        copia["saldo_restante"] = copia["vl_atualizado"] - float(
            c["vl_executado"]
        )
        copia["score_risco"] = calcular_score_risco(c)
        filtrados.append(copia)

    total_inicial = sum(x["vl_inicial"] for x in filtrados)
    total_aditivos = sum(x["vl_aditivos"] for x in filtrados)
    total_atualizado = sum(x["vl_atualizado"] for x in filtrados)
    total_executado = sum(x["vl_executado"] for x in filtrados)
    total_saldo = sum(x["saldo_restante"] for x in filtrados)

    container_painel.clear()
    with container_painel:
      with ui.row().classes("w-full gap-4 my-2"):
        with ui.card().classes("p-3 bg-grey-1"):
          ui.label("Valor Inicial").classes("text-caption text-grey-7")
          ui.label(formatar_brl(total_inicial)).classes(
              "text-subtitle1 font-bold"
          )
        with ui.card().classes("p-3 bg-grey-1"):
          ui.label("Aditivos").classes("text-caption text-grey-7")
          ui.label(formatar_brl(total_aditivos)).classes(
              "text-subtitle1 font-bold"
          )
        with ui.card().classes("p-3 bg-grey-1"):
          ui.label("Valor Atualizado").classes("text-caption text-grey-7")
          ui.label(formatar_brl(total_atualizado)).classes(
              "text-subtitle1 font-bold"
          )
        with ui.card().classes("p-3 bg-grey-1"):
          ui.label("Executado").classes("text-caption text-grey-7")
          ui.label(formatar_brl(total_executado)).classes(
              "text-subtitle1 font-bold"
          )
        with ui.card().classes("p-3 bg-grey-1"):
          ui.label("Saldo a Executar").classes("text-caption text-grey-7")
          ui.label(formatar_brl(total_saldo)).classes(
              "text-subtitle1 font-bold"
          )

      alertas_criticos = [
          x
          for x in filtrados
          if x["score_risco"] >= 60 or x["vl_atualizado"] == 0.0
      ]
      if alertas_criticos:
        with ui.card().classes("w-full p-3 bg-red-1 mb-3"):
          ui.label(
              f"Alertas de Controle Interno ({len(alertas_criticos)} itens"
              " prioritários)"
          ).classes("font-bold text-red-700 mb-1")
          for a in alertas_criticos:
            with ui.row().classes("w-full justify-between items-center my-1"):
              ui.label(
                  f"• Contrato {a['contrato']} ({a['fornecedor']}) — Risco"
                  f" {a['score_risco']}/100 | Valor:"
                  f" {formatar_brl(a['vl_atualizado'])} — {a['alerta_motivo']}"
              ).classes("text-red-700 text-body2")
              botao_abrir_contrato(a.get("url_drive", ""), "Abrir PDF")

      for item in filtrados:
        with ui.card().classes("w-full p-3 mb-2 bg-grey-1"):
          with ui.row().classes("w-full justify-between items-center"):
            ui.label(
                f"Contrato {item['contrato']} | Proc. {item['processo']} —"
                f" {item['fornecedor']}"
            ).classes("font-bold text-subtitle1")
            with ui.row().classes("items-center gap-2"):
              ui.badge(
                  f"Risco {item['score_risco']}/100",
                  color="red" if item["score_risco"] >= 60 else "primary",
              )
              botao_abrir_contrato(
                  item.get("url_drive", ""), "Abrir Contrato"
              )
          ui.label(
              f"Secretaria: {item['secretaria']} | Modalidade:"
              f" {item['modalidade']} | Tipo: {item['tipo']}"
          ).classes("text-caption text-grey-8")
          ui.label(
              f"Vigência: {item['vigencia_meses']}m (Execução:"
              f" {item['execucao_meses']}m) | Término: {item['fim_vigencia']} |"
              f" Status CI: {item['status_ci']}"
          ).classes("text-caption text-grey-8")
          ui.label(
              f"Inicial: {formatar_brl(item['vl_inicial'])} | Aditivos:"
              f" {formatar_brl(item['vl_aditivos'])} | Atualizado:"
              f" {formatar_brl(item['vl_atualizado'])} | Executado:"
              f" {formatar_brl(item['vl_executado'])} | Saldo:"
              f" {formatar_brl(item['saldo_restante'])}"
          ).classes("font-bold mt-1")
          ui.label(f"Ponto de atenção: {item['alerta_motivo']}").classes(
              "text-red-700 font-bold text-caption mt-1"
          )

    container_amostra.clear()
    with container_amostra:
      ordenada = sorted(
          filtrados, key=lambda x: x["score_risco"], reverse=True
      )
      ui.label(
          "Fila de Atuação Amostral (ordenada por pontuação de risco)"
      ).classes("text-subtitle1 font-bold mt-2")
      ui.label(
          "Critério: contratações diretas (Dispensa/Inexigibilidade), obras,"
          " locações, TI/eventos, maior valor ou valor zerado pendente de"
          " conferência."
      ).classes("text-caption text-grey-7 mb-2")

      for idx, item in enumerate(ordenada, start=1):
        with ui.card().classes("w-full p-3 mb-2 bg-grey-1"):
          with ui.row().classes("w-full justify-between items-center"):
            ui.label(
                f"{idx}º da Amostra — Contrato {item['contrato']}"
                f" ({item['fornecedor']}) | Score {item['score_risco']}/100"
            ).classes("font-bold text-red-700")
            botao_abrir_contrato(item.get("url_drive", ""), "Abrir Contrato")
          ui.label(
              "Checklist amostral: (1) Justificativa e pesquisa de preços;"
              " (2) Dotação/empenho; (3) Fiscal designado e atesto de"
              " medição/entrega; (4) Aditivos, prazos e retenções."
          ).classes("text-body2 mt-1")
          ui.label(f"Motivo: {item['alerta_motivo']}").classes(
              "text-caption text-grey-8 mt-1"
          )

    container_cadastro.clear()
    with container_cadastro:
      ui.label(
          "Adicionar ou Atualizar Contrato na Carteira de Monitoramento"
      ).classes("text-subtitle1 font-bold mt-2")
      with ui.row().classes("w-full gap-4"):
        inp_contrato = ui.input(
            label="Nº do Contrato (ex.: 154/2026)"
        ).classes("w-full md:w-1/3")
        inp_fornecedor = ui.input(
            label="Fornecedor / Credor"
        ).classes("w-full md:w-1/3")
        inp_modalidade = ui.input(
            label="Modalidade / Processo"
        ).classes("w-full md:w-1/3")

      with ui.row().classes("w-full gap-4 mt-2"):
        inp_vl_ini = ui.input(
            label="Valor Inicial (R$)", value=formatar_brl(0.0)
        ).classes("w-full md:w-1/3")
        inp_vl_adit = ui.input(
            label="Valor Aditivos (R$)", value=formatar_brl(0.0)
        ).classes("w-full md:w-1/3")
        inp_vl_exec = ui.input(
            label="Valor Executado (R$)", value=formatar_brl(0.0)
        ).classes("w-full md:w-1/3")

      inp_url = ui.input(
          label="Link do Contrato no Google Drive (opcional)",
          value=URL_PASTA_CONTRATOS,
      ).classes("w-full mt-2")

      inp_obs = ui.input(
          label="Observação / Ponto de Atenção do Controle Interno"
      ).classes("w-full mt-2")

      def salvar_contrato():
        num = (inp_contrato.value or "").strip()
        if not num:
          ui.notify("Informe o número do contrato.", type="warning")
          return
        novo = {
            "contrato": num,
            "processo": "A informar",
            "fornecedor": (
                inp_fornecedor.value or "Fornecedor não informado"
            ).strip(),
            "secretaria": "A confirmar",
            "modalidade": (inp_modalidade.value or "Não informada").strip(),
            "tipo": "Contrato Municipal",
            "vigencia_meses": 12,
            "execucao_meses": 12,
            "fim_vigencia": "2027-12-31",
            "vl_inicial": parsear_brl(inp_vl_ini.value, 0.0),
            "vl_aditivos": parsear_brl(inp_vl_adit.value, 0.0),
            "vl_executado": parsear_brl(inp_vl_exec.value, 0.0),
            "status_ci": "Registrado pelo CI",
            "url_drive": (inp_url.value or URL_PASTA_CONTRATOS).strip(),
            "alerta_motivo": (
                inp_obs.value or "Conferir cláusulas, empenho e fiscalização."
            ).strip(),
        }
        contratos.insert(0, novo)
        ui.notify(f"Contrato {num} adicionado à carteira.", type="positive")
        renderizar_tudo()

      ui.button("Salvar Contrato na Carteira", on_click=salvar_contrato).classes(
          "mt-3"
      )

  filtro_modalidade.on("update:model-value", renderizar_tudo)

  with ui.tab_panels(abas, value=aba_painel).classes("w-full"):
    with ui.tab_panel(aba_painel):
      container_painel
    with ui.tab_panel(aba_amostra):
      container_amostra
    with ui.tab_panel(aba_cadastro):
      container_cadastro

  renderizar_tudo()


ui.run(
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 8080)),
    reload=False,
    show=False,
)
