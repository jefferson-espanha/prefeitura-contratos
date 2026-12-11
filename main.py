import json
import os
import re
from nicegui import ui
import psycopg2
from psycopg2.extras import RealDictCursor

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    (
        "postgresql://neondb_owner:npg_r62gaZAlmQqs@ep-icy-waterfall-be5qlixb-pooler.c-9.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
    ),
)

LIMITE_PRIORITARIO = 1_000_000.00

PERGUNTAS_CHECKLIST = [
    (
        "interesse_publico",
        (
            "Interesse público e necessidade: o objeto atende a uma demanda"
            " concreta da população/serviço público, com justificativa,"
            " quantitativos e adequação técnica compatíveis?"
        ),
    ),
    (
        "riscos_e_precos",
        (
            "Riscos e economicidade: a modalidade, pesquisa de preços,"
            " matriz de riscos, garantias e eventuais aditivos/reequilíbrios"
            " estão devidamente fundamentados e sem indícios de"
            " sobrepreço/fracionamento?"
        ),
    ),
    (
        "gestor_e_fiscal",
        (
            "Gestor e fiscal designados: existem portaria/ato formal de"
            " nomeação de Gestor e Fiscal do contrato, com ciência e"
            " segregação de funções?"
        ),
    ),
    (
        "fiscalizacao_e_atesto",
        (
            "Execução e atesto: há medições, relatórios, diários/ordens de"
            " serviço e atesto efetivo do fiscal antes da liquidação e do"
            " pagamento?"
        ),
    ),
    (
        "clausulas_e_obrigacoes",
        (
            "Cumprimento das cláusulas: prazos, vigência, padrões de"
            " qualidade, retenções tributárias/previdenciárias e obrigações"
            " trabalhistas/legais estão sendo cumpridos?"
        ),
    ),
]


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


def novo_checklist_padrao() -> dict:
  return {chave: False for chave, _ in PERGUNTAS_CHECKLIST}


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
        "gestor_contrato": "A confirmar",
        "fiscal_contrato": "A confirmar",
        "status_ci": "Aguardar > R$ 1 mi",
        "url_drive": "https://drive.google.com/open?id=1czHIOodLc59HOSy5DWUSatlrzFVFO6uE",
        "alerta_motivo": (
            "Obra de contenção/drenagem (PAC); informar valor acima de"
            " R$ 1.000.000,00 para entrar como prioritário."
        ),
        "checklist": novo_checklist_padrao(),
        "parecer_ci": "",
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
        "gestor_contrato": "A confirmar",
        "fiscal_contrato": "A confirmar",
        "status_ci": "Aguardar > R$ 1 mi",
        "url_drive": "https://drive.google.com/open?id=15HUpoKiJaFkooG8Jw9JN4zyd4HRoNBhf",
        "alerta_motivo": (
            "Obra de pavimentação e drenagem; informar valor acima de"
            " R$ 1.000.000,00 para entrar como prioritário."
        ),
        "checklist": novo_checklist_padrao(),
        "parecer_ci": "",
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
        "gestor_contrato": "A confirmar",
        "fiscal_contrato": "A confirmar",
        "status_ci": "Abaixo de R$ 1 mi",
        "url_drive": "https://drive.google.com/open?id=1POF5mec4gn_0bFbtUg0HRxdGaGzaYseX",
        "alerta_motivo": (
            "Entra como prioritário apenas se o valor atualizado ultrapassar"
            " R$ 1.000.000,00."
        ),
        "checklist": novo_checklist_padrao(),
        "parecer_ci": "",
    },
    {
        "contrato": "107/2024",
        "processo": "10.232/2024",
        "fornecedor": "Softplan Planejamento e Sistemas S/A",
        "secretaria": "Finanças e Gestão / Procuradoria",
        "modalidade": "Inexigibilidade 015/2024",
        "tipo": "TI / SAJ Procuradorias",
        "vigencia_meses": 12,
        "execucao_meses": 12,
        "fim_vigencia": "2026-11-14",
        "vl_inicial": 244449.54,
        "vl_aditivos": 0.0,
        "vl_executado": 244449.54,
        "gestor_contrato": "A confirmar",
        "fiscal_contrato": "A confirmar",
        "status_ci": "Abaixo de R$ 1 mi",
        "url_drive": "",
        "alerta_motivo": (
            "Valor atual de R$ 244.449,54 (abaixo do corte de"
            " R$ 1.000.000,00 para prioridade)."
        ),
        "checklist": novo_checklist_padrao(),
        "parecer_ci": "",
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
        "gestor_contrato": "A confirmar",
        "fiscal_contrato": "A confirmar",
        "status_ci": "Abaixo de R$ 1 mi",
        "url_drive": "https://drive.google.com/open?id=19R6cH-zWVbhV-0JQhqknTpzUf69KVVNJ",
        "alerta_motivo": (
            "Entra como prioritário apenas se o valor atualizado ultrapassar"
            " R$ 1.000.000,00."
        ),
        "checklist": novo_checklist_padrao(),
        "parecer_ci": "",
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
        "gestor_contrato": "A confirmar",
        "fiscal_contrato": "A confirmar",
        "status_ci": "Abaixo de R$ 1 mi",
        "url_drive": "https://drive.google.com/open?id=1CFSuHCgO57KtLMJwNYcax_DmODQ1uS7b",
        "alerta_motivo": (
            "Entra como prioritário apenas se o valor atualizado ultrapassar"
            " R$ 1.000.000,00."
        ),
        "checklist": novo_checklist_padrao(),
        "parecer_ci": "",
    },
]


def _conectar():
  return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)


def inicializar_banco() -> None:
  with _conectar() as conn:
    with conn.cursor() as cur:
      cur.execute("""
          CREATE TABLE IF NOT EXISTS contratos_ci (
              id SERIAL PRIMARY KEY,
              contrato TEXT UNIQUE NOT NULL,
              processo TEXT NOT NULL DEFAULT '',
              fornecedor TEXT NOT NULL DEFAULT '',
              secretaria TEXT NOT NULL DEFAULT '',
              modalidade TEXT NOT NULL DEFAULT '',
              tipo TEXT NOT NULL DEFAULT '',
              vigencia_meses INTEGER NOT NULL DEFAULT 12,
              execucao_meses INTEGER NOT NULL DEFAULT 12,
              fim_vigencia TEXT NOT NULL DEFAULT '',
              vl_inicial NUMERIC(15, 2) NOT NULL DEFAULT 0.00,
              vl_aditivos NUMERIC(15, 2) NOT NULL DEFAULT 0.00,
              vl_executado NUMERIC(15, 2) NOT NULL DEFAULT 0.00,
              gestor_contrato TEXT NOT NULL DEFAULT 'A confirmar',
              fiscal_contrato TEXT NOT NULL DEFAULT 'A confirmar',
              status_ci TEXT NOT NULL DEFAULT '',
              url_drive TEXT NOT NULL DEFAULT '',
              alerta_motivo TEXT NOT NULL DEFAULT '',
              checklist_json JSONB NOT NULL DEFAULT '{}'::jsonb,
              parecer_ci TEXT NOT NULL DEFAULT '',
              atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
          );
          """)
      cur.execute("SELECT COUNT(*) AS qtd FROM contratos_ci;")
      row = cur.fetchone()
      if row and int(row["qtd"]) == 0:
        for idx, item in enumerate(CONTRATOS_INICIAIS):
          chk = dict(item.get("checklist") or novo_checklist_padrao())
          cur.execute(
              """
              INSERT INTO contratos_ci (
                  id, contrato, processo, fornecedor, secretaria, modalidade,
                  tipo, vigencia_meses, execucao_meses, fim_vigencia,
                  vl_inicial, vl_aditivos, vl_executado, gestor_contrato,
                  fiscal_contrato, status_ci, url_drive, alerta_motivo,
                  checklist_json, parecer_ci
              ) VALUES (
                  %s, %s, %s, %s, %s, %s,
                  %s, %s, %s, %s,
                  %s, %s, %s, %s,
                  %s, %s, %s, %s,
                  %s::jsonb, %s
              )
              ON CONFLICT (contrato) DO NOTHING;
              """,
              (
                  idx + 1,
                  item["contrato"],
                  item.get("processo", ""),
                  item.get("fornecedor", ""),
                  item.get("secretaria", ""),
                  item.get("modalidade", ""),
                  item.get("tipo", ""),
                  int(item.get("vigencia_meses", 12) or 12),
                  int(item.get("execucao_meses", 12) or 12),
                  item.get("fim_vigencia", ""),
                  float(item.get("vl_inicial", 0.0) or 0.0),
                  float(item.get("vl_aditivos", 0.0) or 0.0),
                  float(item.get("vl_executado", 0.0) or 0.0),
                  item.get("gestor_contrato", "A confirmar"),
                  item.get("fiscal_contrato", "A confirmar"),
                  item.get("status_ci", ""),
                  item.get("url_drive", ""),
                  item.get("alerta_motivo", ""),
                  json.dumps(chk),
                  item.get("parecer_ci", ""),
              ),
          )
        cur.execute(
            "SELECT setval(pg_get_serial_sequence('contratos_ci', 'id'),"
            " COALESCE((SELECT MAX(id) FROM contratos_ci), 1));"
        )
    conn.commit()


def carregar_contratos_do_banco() -> list[dict]:
  inicializar_banco()
  with _conectar() as conn:
    with conn.cursor() as cur:
      cur.execute("SELECT * FROM contratos_ci ORDER BY id ASC;")
      rows = cur.fetchall()

  resultado = []
  for r in rows:
    raw_chk = r.get("checklist_json") or {}
    if isinstance(raw_chk, str):
      try:
        raw_chk = json.loads(raw_chk)
      except Exception:
        raw_chk = {}
    chk = novo_checklist_padrao()
    if isinstance(raw_chk, dict):
      for k in chk:
        chk[k] = bool(raw_chk.get(k, False))

    resultado.append({
        "id": r["id"],
        "contrato": r["contrato"],
        "processo": r["processo"] or "",
        "fornecedor": r["fornecedor"] or "",
        "secretaria": r["secretaria"] or "",
        "modalidade": r["modalidade"] or "",
        "tipo": r["tipo"] or "",
        "vigencia_meses": int(r["vigencia_meses"] or 0),
        "execucao_meses": int(r["execucao_meses"] or 0),
        "fim_vigencia": r["fim_vigencia"] or "",
        "vl_inicial": float(r["vl_inicial"] or 0.0),
        "vl_aditivos": float(r["vl_aditivos"] or 0.0),
        "vl_executado": float(r["vl_executado"] or 0.0),
        "gestor_contrato": r["gestor_contrato"] or "A confirmar",
        "fiscal_contrato": r["fiscal_contrato"] or "A confirmar",
        "status_ci": r["status_ci"] or "",
        "url_drive": r["url_drive"] or "",
        "alerta_motivo": r["alerta_motivo"] or "",
        "checklist": chk,
        "parecer_ci": r["parecer_ci"] or "",
    })
  return resultado


def salvar_contrato_no_banco(item: dict, contrato_anterior: str | None = None) -> int:
  chk = novo_checklist_padrao()
  if isinstance(item.get("checklist"), dict):
    for k in chk:
      chk[k] = bool(item["checklist"].get(k, False))

  params = (
      item["contrato"],
      item.get("processo", ""),
      item.get("fornecedor", ""),
      item.get("secretaria", ""),
      item.get("modalidade", ""),
      item.get("tipo", ""),
      int(item.get("vigencia_meses", 0) or 0),
      int(item.get("execucao_meses", 0) or 0),
      item.get("fim_vigencia", ""),
      float(item.get("vl_inicial", 0.0) or 0.0),
      float(item.get("vl_aditivos", 0.0) or 0.0),
      float(item.get("vl_executado", 0.0) or 0.0),
      item.get("gestor_contrato", "A confirmar"),
      item.get("fiscal_contrato", "A confirmar"),
      item.get("status_ci", ""),
      item.get("url_drive", ""),
      item.get("alerta_motivo", ""),
      json.dumps(chk),
      item.get("parecer_ci", ""),
  )

  with _conectar() as conn:
    with conn.cursor() as cur:
      if contrato_anterior and contrato_anterior != item["contrato"]:
        cur.execute(
            """
            UPDATE contratos_ci
            SET contrato = %s, processo = %s, fornecedor = %s, secretaria = %s,
                modalidade = %s, tipo = %s, vigencia_meses = %s,
                execucao_meses = %s, fim_vigencia = %s, vl_inicial = %s,
                vl_aditivos = %s, vl_executado = %s, gestor_contrato = %s,
                fiscal_contrato = %s, status_ci = %s, url_drive = %s,
                alerta_motivo = %s, checklist_json = %s::jsonb,
                parecer_ci = %s, atualizado_em = NOW()
            WHERE contrato = %s
            RETURNING id;
            """,
            params + (contrato_anterior,),
        )
        updated = cur.fetchone()
        if updated:
          conn.commit()
          return int(updated["id"])

      cur.execute(
          """
          INSERT INTO contratos_ci (
              contrato, processo, fornecedor, secretaria, modalidade, tipo,
              vigencia_meses, execucao_meses, fim_vigencia, vl_inicial,
              vl_aditivos, vl_executado, gestor_contrato, fiscal_contrato,
              status_ci, url_drive, alerta_motivo, checklist_json, parecer_ci
          ) VALUES (
              %s, %s, %s, %s, %s, %s,
              %s, %s, %s, %s,
              %s, %s, %s, %s,
              %s, %s, %s, %s::jsonb, %s
          )
          ON CONFLICT (contrato) DO UPDATE SET
              processo = EXCLUDED.processo,
              fornecedor = EXCLUDED.fornecedor,
              secretaria = EXCLUDED.secretaria,
              modalidade = EXCLUDED.modalidade,
              tipo = EXCLUDED.tipo,
              vigencia_meses = EXCLUDED.vigencia_meses,
              execucao_meses = EXCLUDED.execucao_meses,
              fim_vigencia = EXCLUDED.fim_vigencia,
              vl_inicial = EXCLUDED.vl_inicial,
              vl_aditivos = EXCLUDED.vl_aditivos,
              vl_executado = EXCLUDED.vl_executado,
              gestor_contrato = EXCLUDED.gestor_contrato,
              fiscal_contrato = EXCLUDED.fiscal_contrato,
              status_ci = EXCLUDED.status_ci,
              url_drive = EXCLUDED.url_drive,
              alerta_motivo = EXCLUDED.alerta_motivo,
              checklist_json = EXCLUDED.checklist_json,
              parecer_ci = EXCLUDED.parecer_ci,
              atualizado_em = NOW()
          RETURNING id;
          """,
          params,
      )
      saved = cur.fetchone()
    conn.commit()
  return int(saved["id"]) if saved else 0


def botao_abrir_contrato(url: str, texto: str = "Abrir Contrato"):
  destino = (url or URL_PASTA_CONTRATOS).strip()
  return (
      ui.link(texto, target=destino, new_tab=True)
      .classes(
          "q-btn q-btn-item non-selectable no-outline q-btn--standard"
          " q-btn--rectangle bg-primary text-white q-px-md q-py-xs text-caption"
          " font-bold"
      )
      .style("text-decoration: none;")
  )


@ui.page("/")
def pagina_contratos():
  try:
    contratos = carregar_contratos_do_banco()
    erro_banco = None
  except Exception as exc:
    contratos = []
    for c in CONTRATOS_INICIAIS:
      copia = dict(c)
      copia["checklist"] = dict(c.get("checklist") or novo_checklist_padrao())
      contratos.append(copia)
    erro_banco = str(exc)

  with ui.row().classes("w-full justify-between items-center"):
    ui.label(
        "Controle Interno — Monitoramento e Amostragem de Contratos (Francisco"
        " Morato)"
    ).classes("text-h5 font-bold")
    with ui.row().classes("items-center gap-3"):
      def recarregar_do_banco():
        nonlocal contratos, erro_banco
        try:
          contratos = carregar_contratos_do_banco()
          erro_banco = None
          ui.notify(
              f"Recarregado do Neon ({len(contratos)} contratos).",
              type="positive",
          )
        except Exception as exc:
          erro_banco = str(exc)
          ui.notify(f"Falha ao conectar no Neon: {exc}", type="negative")
        renderizar_tudo()

      ui.button("Recarregar do Neon", on_click=recarregar_do_banco).props(
          "outline dense"
      )
      ui.link(
          "Abrir Pasta Completa (CONTRATOS 2026)",
          target=URL_PASTA_CONTRATOS,
          new_tab=True,
      ).classes("text-primary font-bold")

  status_conexao = ui.label().classes("text-caption font-bold mb-1")

  ui.label(
      f"Regra de prioridade: apenas contratos acima de {formatar_brl(LIMITE_PRIORITARIO)}. "
      "Clique no card para editar valores e informações no modal."
  ).classes("text-caption text-grey-7 mb-2")

  with ui.tabs().classes("w-full") as abas:
    aba_painel = ui.tab("Visão Geral e Alertas")
    aba_amostra = ui.tab("Atuação Amostral")

  container_painel = ui.column().classes("w-full")
  container_amostra = ui.column().classes("w-full")

  filtro_modalidade = ui.input(
      label="Filtrar por contrato, fornecedor, secretaria ou modalidade"
  ).classes("w-full md:w-1/2 mb-2")

  dialogo_edicao = ui.dialog()
  with dialogo_edicao, ui.card().classes("w-full max-w-2xl p-4"):
    lbl_titulo_modal = ui.label("Editar Contrato").classes(
        "text-h6 font-bold text-primary"
    )
    with ui.row().classes("w-full gap-3"):
      ed_contrato = ui.input(label="Nº do Contrato").classes("w-full md:w-1/3")
      ed_processo = ui.input(label="Nº do Processo").classes("w-full md:w-1/3")
      ed_status = ui.input(label="Status Controle Interno").classes(
          "w-full md:w-1/3"
      )

    with ui.row().classes("w-full gap-3 mt-2"):
      ed_fornecedor = ui.input(label="Fornecedor / Credor").classes(
          "w-full md:w-1/2"
      )
      ed_secretaria = ui.input(label="Secretaria / Órgão").classes(
          "w-full md:w-1/2"
      )

    with ui.row().classes("w-full gap-3 mt-2"):
      ed_gestor = ui.input(label="Gestor do Contrato").classes(
          "w-full md:w-1/2"
      )
      ed_fiscal = ui.input(label="Fiscal do Contrato").classes(
          "w-full md:w-1/2"
      )

    with ui.row().classes("w-full gap-3 mt-2"):
      ed_modalidade = ui.input(label="Modalidade").classes("w-full md:w-1/2")
      ed_tipo = ui.input(label="Tipo / Objeto").classes("w-full md:w-1/2")

    with ui.row().classes("w-full gap-3 mt-2"):
      ed_vigencia = ui.number(
          label="Vigência (meses)", value=12, format="%d"
      ).classes("w-full md:w-1/3")
      ed_execucao = ui.number(
          label="Execução (meses)", value=12, format="%d"
      ).classes("w-full md:w-1/3")
      ed_fim = ui.input(label="Término Vigência (AAAA-MM-DD)").classes(
          "w-full md:w-1/3"
      )

    with ui.row().classes("w-full gap-3 mt-2"):
      ed_vl_ini = ui.input(label="Valor Inicial (R$)").classes(
          "w-full md:w-1/3"
      )
      ed_vl_adit = ui.input(label="Valor Aditivos (R$)").classes(
          "w-full md:w-1/3"
      )
      ed_vl_exec = ui.input(label="Valor Executado (R$)").classes(
          "w-full md:w-1/3"
      )

    ed_url = ui.input(label="Link do Contrato no Google Drive").classes(
        "w-full mt-2"
    )
    ed_alerta = ui.input(
        label="Ponto de Atenção / Observação do Controle Interno"
    ).classes("w-full mt-2")

    alvo_edicao = {"ref": None, "contrato_original": None}

    def abrir_editor(contrato_ref: dict):
      alvo_edicao["ref"] = contrato_ref
      alvo_edicao["contrato_original"] = contrato_ref.get("contrato", "")
      lbl_titulo_modal.text = (
          f"Editar Contrato {contrato_ref.get('contrato', '')}"
      )
      ed_contrato.value = contrato_ref.get("contrato", "")
      ed_processo.value = contrato_ref.get("processo", "")
      ed_status.value = contrato_ref.get("status_ci", "")
      ed_fornecedor.value = contrato_ref.get("fornecedor", "")
      ed_secretaria.value = contrato_ref.get("secretaria", "")
      ed_gestor.value = contrato_ref.get("gestor_contrato", "")
      ed_fiscal.value = contrato_ref.get("fiscal_contrato", "")
      ed_modalidade.value = contrato_ref.get("modalidade", "")
      ed_tipo.value = contrato_ref.get("tipo", "")
      ed_vigencia.value = int(contrato_ref.get("vigencia_meses", 12) or 12)
      ed_execucao.value = int(contrato_ref.get("execucao_meses", 12) or 12)
      ed_fim.value = contrato_ref.get("fim_vigencia", "")
      ed_vl_ini.value = formatar_brl(contrato_ref.get("vl_inicial", 0.0))
      ed_vl_adit.value = formatar_brl(contrato_ref.get("vl_aditivos", 0.0))
      ed_vl_exec.value = formatar_brl(contrato_ref.get("vl_executado", 0.0))
      ed_url.value = contrato_ref.get("url_drive", URL_PASTA_CONTRATOS)
      ed_alerta.value = contrato_ref.get("alerta_motivo", "")
      dialogo_edicao.open()

    def ao_sair_moeda_modal(campo):
      val = parsear_brl(campo.value, fallback=0.0)
      campo.value = formatar_brl(val)

    ed_vl_ini.on("blur", lambda _=None: ao_sair_moeda_modal(ed_vl_ini))
    ed_vl_adit.on("blur", lambda _=None: ao_sair_moeda_modal(ed_vl_adit))
    ed_vl_exec.on("blur", lambda _=None: ao_sair_moeda_modal(ed_vl_exec))

    def salvar_edicao():
      nonlocal erro_banco
      ref = alvo_edicao["ref"]
      if ref is None:
        return
      contrato_ant = alvo_edicao["contrato_original"]
      ref["contrato"] = (ed_contrato.value or ref.get("contrato", "")).strip()
      ref["processo"] = (ed_processo.value or "").strip()
      ref["status_ci"] = (ed_status.value or "").strip()
      ref["fornecedor"] = (ed_fornecedor.value or "").strip()
      ref["secretaria"] = (ed_secretaria.value or "").strip()
      ref["gestor_contrato"] = (ed_gestor.value or "").strip()
      ref["fiscal_contrato"] = (ed_fiscal.value or "").strip()
      ref["modalidade"] = (ed_modalidade.value or "").strip()
      ref["tipo"] = (ed_tipo.value or "").strip()
      ref["vigencia_meses"] = int(ed_vigencia.value or 0)
      ref["execucao_meses"] = int(ed_execucao.value or 0)
      ref["fim_vigencia"] = (ed_fim.value or "").strip()
      ref["vl_inicial"] = parsear_brl(
          ed_vl_ini.value, fallback=ref.get("vl_inicial", 0.0)
      )
      ref["vl_aditivos"] = parsear_brl(
          ed_vl_adit.value, fallback=ref.get("vl_aditivos", 0.0)
      )
      ref["vl_executado"] = parsear_brl(
          ed_vl_exec.value, fallback=ref.get("vl_executado", 0.0)
      )
      ref["url_drive"] = (ed_url.value or URL_PASTA_CONTRATOS).strip()
      ref["alerta_motivo"] = (ed_alerta.value or "").strip()

      try:
        ref["id"] = salvar_contrato_no_banco(ref, contrato_anterior=contrato_ant)
        erro_banco = None
        ui.notify(
            f"Contrato {ref['contrato']} salvo na tabela contratos_ci (Neon).",
            type="positive",
        )
      except Exception as exc:
        erro_banco = str(exc)
        ui.notify(
            f"Erro ao salvar no Neon: {exc}",
            type="negative",
        )

      dialogo_edicao.close()
      renderizar_tudo()

    with ui.row().classes("w-full justify-end gap-2 mt-4"):
      ui.button("Cancelar", on_click=dialogo_edicao.close).props("flat")
      ui.button("Salvar Alterações", on_click=salvar_edicao).classes(
          "bg-primary text-white"
      )

  def persistir_contrato(ref: dict, avisar: bool = False):
    nonlocal erro_banco
    try:
      ref["id"] = salvar_contrato_no_banco(ref)
      erro_banco = None
      if avisar:
        ui.notify(
            f"Contrato {ref['contrato']} salvo no Neon.", type="positive"
        )
    except Exception as exc:
      erro_banco = str(exc)
      ui.notify(f"Erro ao salvar no Neon: {exc}", type="negative")
    atualizar_status_conexao()

  def atualizar_status_conexao():
    if erro_banco:
      status_conexao.text = (
          f"Sem conexão com PostgreSQL (Neon): {erro_banco}"
      )
      status_conexao.classes(
          replace="text-caption font-bold mb-1 text-red-700"
      )
    else:
      status_conexao.text = (
          "Conectado ao PostgreSQL (Neon / psycopg2) — tabela contratos_ci"
          " ativa."
      )
      status_conexao.classes(
          replace="text-caption font-bold mb-1 text-positive"
      )

  def renderizar_tudo(_=None):
    atualizar_status_conexao()
    termo = (filtro_modalidade.value or "").strip().lower()
    filtrados = []
    for c in contratos:
      texto_busca = (
          f"{c['contrato']} {c['processo']} {c['fornecedor']} "
          f"{c['secretaria']} {c['modalidade']} {c['tipo']} "
          f"{c.get('gestor_contrato', '')} {c.get('fiscal_contrato', '')} "
          f"{c['alerta_motivo']}"
      ).lower()
      if not termo or termo in texto_busca:
        vl_atualizado = float(c["vl_inicial"]) + float(c["vl_aditivos"])
        saldo_restante = vl_atualizado - float(c["vl_executado"])
        prioritario = vl_atualizado > LIMITE_PRIORITARIO
        filtrados.append({
            "ref": c,
            "vl_atualizado": vl_atualizado,
            "saldo_restante": saldo_restante,
            "prioritario": prioritario,
        })

    total_inicial = sum(float(x["ref"]["vl_inicial"]) for x in filtrados)
    total_aditivos = sum(float(x["ref"]["vl_aditivos"]) for x in filtrados)
    total_atualizado = sum(x["vl_atualizado"] for x in filtrados)
    total_executado = sum(float(x["ref"]["vl_executado"]) for x in filtrados)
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

      alertas_criticos = [x for x in filtrados if x["prioritario"]]
      if alertas_criticos:
        with ui.card().classes("w-full p-3 bg-red-1 mb-3"):
          ui.label(
              f"Processos Prioritários (> {formatar_brl(LIMITE_PRIORITARIO)}):"
              f" {len(alertas_criticos)} contrato(s)"
          ).classes("font-bold text-red-700 mb-1")
          for a in alertas_criticos:
            ref_a = a["ref"]
            with ui.row().classes("w-full justify-between items-center my-1"):
              ui.label(
                  f"• Contrato {ref_a['contrato']} ({ref_a['fornecedor']}) —"
                  f" Valor Atualizado: {formatar_brl(a['vl_atualizado'])} |"
                  f" Gestor: {ref_a.get('gestor_contrato', 'A confirmar')} |"
                  f" Fiscal: {ref_a.get('fiscal_contrato', 'A confirmar')}"
              ).classes("text-red-700 text-body2 cursor-pointer").on(
                  "click", lambda _, r=ref_a: abrir_editor(r)
              )
              botao_abrir_contrato(ref_a.get("url_drive", ""), "Abrir PDF")

      for entry in filtrados:
        item = entry["ref"]
        with ui.card().classes(
            "w-full p-3 mb-2 bg-grey-1 cursor-pointer hover:bg-grey-2"
        ).on("click", lambda _, r=item: abrir_editor(r)):
          with ui.row().classes("w-full justify-between items-center"):
            ui.label(
                f"Contrato {item['contrato']} | Proc. {item['processo']} —"
                f" {item['fornecedor']}"
            ).classes("font-bold text-subtitle1")
            with ui.row().classes("items-center gap-2"):
              if entry["prioritario"]:
                ui.badge("Prioritário (> R$ 1 mi)", color="red")
              else:
                ui.badge("Abaixo de R$ 1 mi", color="grey")
              ui.button(
                  "Editar",
                  on_click=lambda _, r=item: abrir_editor(r),
              ).props("flat dense").classes("text-primary font-bold")
              botao_abrir_contrato(
                  item.get("url_drive", ""), "Abrir Contrato"
              )
          ui.label(
              f"Secretaria: {item['secretaria']} | Modalidade:"
              f" {item['modalidade']} | Tipo: {item['tipo']}"
          ).classes("text-caption text-grey-8")
          ui.label(
              f"Gestor: {item.get('gestor_contrato', 'A confirmar')} | Fiscal:"
              f" {item.get('fiscal_contrato', 'A confirmar')} | Término:"
              f" {item['fim_vigencia']}"
          ).classes("text-caption text-grey-8")
          ui.label(
              f"Inicial: {formatar_brl(item['vl_inicial'])} | Aditivos:"
              f" {formatar_brl(item['vl_aditivos'])} | Atualizado:"
              f" {formatar_brl(entry['vl_atualizado'])} | Executado:"
              f" {formatar_brl(item['vl_executado'])} | Saldo:"
              f" {formatar_brl(entry['saldo_restante'])}"
          ).classes("font-bold mt-1")
          if entry["prioritario"]:
            ui.label(f"Ponto de atenção: {item['alerta_motivo']}").classes(
                "text-red-700 font-bold text-caption mt-1"
            )
          else:
            ui.label(f"Observação: {item['alerta_motivo']}").classes(
                "text-grey-7 text-caption mt-1"
            )

    container_amostra.clear()
    with container_amostra:
      ordenada = sorted(
          filtrados,
          key=lambda x: (x["prioritario"], x["vl_atualizado"]),
          reverse=True,
      )
      ui.label(
          "Atuação Amostral — Checklist de Verificação do Controle Interno"
      ).classes("text-subtitle1 font-bold mt-2")
      ui.label(
          f"Apenas contratos acima de {formatar_brl(LIMITE_PRIORITARIO)} aparecem"
          " como prioritários em vermelho. Clique em 'Salvar Checklist e"
          " Parecer' ou saia dos campos para gravar no Neon."
      ).classes("text-caption text-grey-7 mb-2")

      for idx, entry in enumerate(ordenada, start=1):
        item = entry["ref"]
        chk_map = item.setdefault("checklist", novo_checklist_padrao())
        marcados = sum(1 for k, _ in PERGUNTAS_CHECKLIST if chk_map.get(k))
        total_perg = len(PERGUNTAS_CHECKLIST)

        with ui.card().classes("w-full p-4 mb-3 bg-grey-1"):
          with ui.row().classes("w-full justify-between items-center"):
            titulo_cls = (
                "font-bold text-subtitle1 text-red-700"
                if entry["prioritario"]
                else "font-bold text-subtitle1"
            )
            ui.label(
                f"{idx}º — Contrato {item['contrato']} ({item['fornecedor']}) |"
                f" Atualizado: {formatar_brl(entry['vl_atualizado'])} |"
                f" Checklist: {marcados}/{total_perg}"
            ).classes(titulo_cls)
            with ui.row().classes("items-center gap-2"):
              if entry["prioritario"]:
                ui.badge("Prioritário (> R$ 1 mi)", color="red")
              ui.button(
                  "Editar Valores",
                  on_click=lambda _, r=item: abrir_editor(r),
              ).props("flat dense").classes("text-primary font-bold")
              botao_abrir_contrato(item.get("url_drive", ""), "Abrir Contrato")

          with ui.row().classes("w-full gap-3 mt-2"):
            inp_gestor = ui.input(
                label="Gestor do Contrato",
                value=item.get("gestor_contrato", ""),
            ).classes("w-full md:w-1/2")
            inp_fiscal = ui.input(
                label="Fiscal do Contrato",
                value=item.get("fiscal_contrato", ""),
            ).classes("w-full md:w-1/2")

          def atualizar_responsaveis(_=None, ref=item, g=inp_gestor, f=inp_fiscal):
            ref["gestor_contrato"] = (g.value or "").strip()
            ref["fiscal_contrato"] = (f.value or "").strip()
            persistir_contrato(ref, avisar=False)

          inp_gestor.on("blur", atualizar_responsaveis)
          inp_fiscal.on("blur", atualizar_responsaveis)

          ui.label(
              "Checklist de Controle Interno (Interesse Público, Riscos,"
              " Gestão/Fiscalização e Cláusulas)"
          ).classes("font-bold text-caption text-primary mt-2")

          for chave, pergunta in PERGUNTAS_CHECKLIST:
            cb = ui.checkbox(pergunta, value=bool(chk_map.get(chave, False)))

            def ao_marcar(e, ref=item, k=chave):
              ref.setdefault("checklist", novo_checklist_padrao())[k] = bool(
                  e.value
              )
              persistir_contrato(ref, avisar=False)
              renderizar_tudo()

            cb.on_value_change(ao_marcar)

          inp_parecer = (
              ui.textarea(
                  label=(
                      "Apontamentos, pendências ou cumprimento das cláusulas"
                      " contratuais"
                  ),
                  value=item.get("parecer_ci", ""),
              )
              .classes("w-full mt-2")
              .props("rows=2")
          )

          def ao_alterar_parecer(_=None, ref=item, campo=inp_parecer):
            ref["parecer_ci"] = campo.value or ""
            persistir_contrato(ref, avisar=False)

          inp_parecer.on("blur", ao_alterar_parecer)

          def salvar_card_amostral(
              _=None, ref=item, g=inp_gestor, f=inp_fiscal, p=inp_parecer
          ):
            ref["gestor_contrato"] = (g.value or "").strip()
            ref["fiscal_contrato"] = (f.value or "").strip()
            ref["parecer_ci"] = p.value or ""
            persistir_contrato(ref, avisar=True)
            renderizar_tudo()

          with ui.row().classes("w-full justify-end mt-2"):
            ui.button(
                "Salvar Checklist e Parecer", on_click=salvar_card_amostral
            ).classes("bg-primary text-white")

  filtro_modalidade.on("update:model-value", renderizar_tudo)

  with ui.tab_panels(abas, value=aba_painel).classes("w-full"):
    with ui.tab_panel(aba_painel):
      container_painel
    with ui.tab_panel(aba_amostra):
      container_amostra

  renderizar_tudo()


ui.run(
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 8080)),
    reload=False,
    show=False,
)
