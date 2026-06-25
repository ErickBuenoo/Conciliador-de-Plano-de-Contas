"""
Conciliador de Plano de Contas
-------------------------------
Compara lançamentos contábeis (partidas dobradas: conta_debito / conta_credito)
com o plano de contas cadastrado e aponta divergências automaticamente.

Regras de validação aplicadas a cada lançamento:
  1. CONTA_INEXISTENTE   - conta usada não consta no plano de contas
  2. CONTA_SINTETICA     - lançamento direto em conta sintética (deveria ser analítica)
  3. CONTA_INATIVA       - conta usada está com status "Inativa"
  4. VALOR_INVALIDO      - valor zerado ou negativo
  5. MESMA_CONTA         - conta de débito igual à de crédito (lançamento sem efeito)
  6. NATUREZA_ATIPICA    - movimento contrário à natureza esperada da conta (alerta)
  7. DATA_FORA_PERIODO   - lançamento fora do período de competência informado
"""
from __future__ import annotations
import pandas as pd
from datetime import datetime

SEVERIDADE = {
    "CONTA_INEXISTENTE": "ALTA",
    "CONTA_SINTETICA": "ALTA",
    "VALOR_INVALIDO": "ALTA",
    "CONTA_INATIVA": "MEDIA",
    "MESMA_CONTA": "MEDIA",
    "DATA_FORA_PERIODO": "MEDIA",
    "NATUREZA_ATIPICA": "BAIXA",
}

DESCRICOES = {
    "CONTA_INEXISTENTE": "Conta '{conta}' não consta no plano de contas",
    "CONTA_SINTETICA": "Conta '{conta}' é sintética e não deveria receber lançamento direto",
    "CONTA_INATIVA": "Conta '{conta}' está inativa no plano de contas",
    "VALOR_INVALIDO": "Valor do lançamento é zero ou negativo (R$ {valor:.2f})",
    "MESMA_CONTA": "Conta de débito e crédito são iguais ('{conta}')",
    "DATA_FORA_PERIODO": "Data do lançamento ({data}) está fora do período de competência informado",
    "NATUREZA_ATIPICA": "Movimento de {lado} na conta '{conta}' é contrário à natureza esperada ({natureza})",
}


def _normaliza_plano(plano_df: pd.DataFrame) -> dict:
    plano_df = plano_df.copy()
    plano_df["codigo"] = plano_df["codigo"].astype(str).str.strip()
    return {row["codigo"]: row for _, row in plano_df.iterrows()}


def _checar_conta(codigo: str, lookup: dict, lado: str) -> list[dict]:
    issues = []
    codigo = str(codigo).strip()
    conta = lookup.get(codigo)

    if conta is None:
        issues.append({
            "tipo": "CONTA_INEXISTENTE",
            "severidade": SEVERIDADE["CONTA_INEXISTENTE"],
            "descricao": DESCRICOES["CONTA_INEXISTENTE"].format(conta=codigo),
            "conta": codigo,
            "lado": lado,
        })
        return issues  # sem cadastro, não dá pra checar mais nada dessa conta

    if str(conta.get("classificacao", "")).strip().lower() == "sintética":
        issues.append({
            "tipo": "CONTA_SINTETICA",
            "severidade": SEVERIDADE["CONTA_SINTETICA"],
            "descricao": DESCRICOES["CONTA_SINTETICA"].format(conta=codigo),
            "conta": codigo,
            "lado": lado,
        })

    if str(conta.get("status", "")).strip().lower() == "inativa":
        issues.append({
            "tipo": "CONTA_INATIVA",
            "severidade": SEVERIDADE["CONTA_INATIVA"],
            "descricao": DESCRICOES["CONTA_INATIVA"].format(conta=codigo),
            "conta": codigo,
            "lado": lado,
        })

    # Atenção: contas de Ativo/Passivo/PL são movimentadas dos dois lados naturalmente
    # (ex: pagar um fornecedor é um débito normal em conta de natureza credora).
    # Só é realmente atípico quando envolve contas de resultado (Receita/Despesa),
    # que normalmente só são movimentadas no seu lado natural durante o período.
    tipo_conta = str(conta.get("tipo", "")).strip()
    natureza = str(conta.get("natureza", "")).strip()
    if tipo_conta not in ("Receita", "Despesa"):
        return issues

    if lado == "debito" and natureza == "Credora":
        issues.append({
            "tipo": "NATUREZA_ATIPICA",
            "severidade": SEVERIDADE["NATUREZA_ATIPICA"],
            "descricao": DESCRICOES["NATUREZA_ATIPICA"].format(lado="débito", conta=codigo, natureza=natureza),
            "conta": codigo,
            "lado": lado,
        })
    if lado == "credito" and natureza == "Devedora":
        issues.append({
            "tipo": "NATUREZA_ATIPICA",
            "severidade": SEVERIDADE["NATUREZA_ATIPICA"],
            "descricao": DESCRICOES["NATUREZA_ATIPICA"].format(lado="crédito", conta=codigo, natureza=natureza),
            "conta": codigo,
            "lado": lado,
        })

    return issues


def conciliar(plano_df: pd.DataFrame, lanc_df: pd.DataFrame,
              periodo_inicio: str | None = None, periodo_fim: str | None = None) -> dict:
    """Executa a conciliação. Retorna um dicionário serializável em JSON."""
    lookup = _normaliza_plano(plano_df)
    lanc_df = lanc_df.copy()

    dt_inicio = pd.to_datetime(periodo_inicio) if periodo_inicio else None
    dt_fim = pd.to_datetime(periodo_fim) if periodo_fim else None

    resultado_lancamentos = []
    contagem_tipo: dict[str, int] = {}
    contagem_severidade = {"ALTA": 0, "MEDIA": 0, "BAIXA": 0}

    for _, row in lanc_df.iterrows():
        lanc_id = row.get("id")
        conta_d = row.get("conta_debito")
        conta_c = row.get("conta_credito")
        valor = row.get("valor")
        data = row.get("data")
        historico = row.get("historico", "")

        issues = []
        issues += _checar_conta(conta_d, lookup, "debito")
        issues += _checar_conta(conta_c, lookup, "credito")

        if str(conta_d).strip() == str(conta_c).strip():
            issues.append({
                "tipo": "MESMA_CONTA",
                "severidade": SEVERIDADE["MESMA_CONTA"],
                "descricao": DESCRICOES["MESMA_CONTA"].format(conta=conta_d),
                "conta": conta_d,
                "lado": "ambos",
            })

        try:
            valor_f = float(valor)
        except (TypeError, ValueError):
            valor_f = 0.0
        if valor_f <= 0:
            issues.append({
                "tipo": "VALOR_INVALIDO",
                "severidade": SEVERIDADE["VALOR_INVALIDO"],
                "descricao": DESCRICOES["VALOR_INVALIDO"].format(valor=valor_f),
                "conta": None,
                "lado": None,
            })

        if dt_inicio is not None or dt_fim is not None:
            try:
                data_dt = pd.to_datetime(data)
                fora = (dt_inicio is not None and data_dt < dt_inicio) or (dt_fim is not None and data_dt > dt_fim)
                if fora:
                    issues.append({
                        "tipo": "DATA_FORA_PERIODO",
                        "severidade": SEVERIDADE["DATA_FORA_PERIODO"],
                        "descricao": DESCRICOES["DATA_FORA_PERIODO"].format(data=str(data)[:10]),
                        "conta": None,
                        "lado": None,
                    })
            except Exception:
                pass

        for issue in issues:
            contagem_tipo[issue["tipo"]] = contagem_tipo.get(issue["tipo"], 0) + 1
            contagem_severidade[issue["severidade"]] += 1

        resultado_lancamentos.append({
            "id": int(lanc_id) if pd.notna(lanc_id) else None,
            "data": str(data)[:10] if pd.notna(data) else None,
            "conta_debito": str(conta_d),
            "conta_credito": str(conta_c),
            "historico": historico,
            "valor": valor_f,
            "divergencias": issues,
            "status": "DIVERGENTE" if issues else "OK",
        })

    total = len(resultado_lancamentos)
    com_divergencia = sum(1 for l in resultado_lancamentos if l["divergencias"])
    sem_divergencia = total - com_divergencia
    conformidade = round((sem_divergencia / total) * 100, 1) if total else 100.0

    # ordena: divergentes primeiro, por severidade mais alta
    ordem_sev = {"ALTA": 0, "MEDIA": 1, "BAIXA": 2}
    def chave_ordenacao(l):
        if not l["divergencias"]:
            return (1, 0)
        pior = min(ordem_sev[i["severidade"]] for i in l["divergencias"])
        return (0, pior)
    resultado_lancamentos.sort(key=chave_ordenacao)

    return {
        "gerado_em": datetime.now().isoformat(timespec="seconds"),
        "resumo": {
            "total_lancamentos": total,
            "total_contas_plano": len(lookup),
            "lancamentos_ok": sem_divergencia,
            "lancamentos_divergentes": com_divergencia,
            "percentual_conformidade": conformidade,
            "total_divergencias": sum(contagem_tipo.values()),
            "por_tipo": contagem_tipo,
            "por_severidade": contagem_severidade,
        },
        "lancamentos": resultado_lancamentos,
    }
