"""API Flask do Conciliador de Plano de Contas."""
import os
import io
import pandas as pd
from flask import Flask, request, jsonify, send_from_directory
from conciliador import conciliar

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DADOS_DIR = os.path.join(BASE_DIR, "dados")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app = Flask(__name__, static_folder=None)


def _ler_excel(file_storage_or_path):
    df = pd.read_excel(file_storage_or_path, dtype={"codigo": str, "conta_debito": str, "conta_credito": str})
    return df


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api/exemplo", methods=["GET"])
def exemplo():
    plano_path = os.path.join(DADOS_DIR, "plano_contas.xlsx")
    lanc_path = os.path.join(DADOS_DIR, "lancamentos.xlsx")
    if not (os.path.exists(plano_path) and os.path.exists(lanc_path)):
        return jsonify({"erro": "Dados de exemplo não encontrados. Rode dados_exemplo/gerar_dados.py"}), 404

    plano_df = _ler_excel(plano_path)
    lanc_df = _ler_excel(lanc_path)
    resultado = conciliar(plano_df, lanc_df, periodo_inicio="2026-01-01", periodo_fim="2026-01-31")
    return jsonify(resultado)


@app.route("/api/conciliar", methods=["POST"])
def conciliar_upload():
    if "plano" not in request.files or "lancamentos" not in request.files:
        return jsonify({"erro": "Envie os arquivos 'plano' e 'lancamentos' (multipart/form-data)"}), 400

    periodo_inicio = request.form.get("periodo_inicio") or None
    periodo_fim = request.form.get("periodo_fim") or None

    try:
        plano_df = _ler_excel(request.files["plano"])
        lanc_df = _ler_excel(request.files["lancamentos"])
    except Exception as e:
        return jsonify({"erro": f"Não foi possível ler os arquivos: {e}"}), 400

    colunas_plano = {"codigo", "nome", "tipo", "natureza", "classificacao", "status"}
    colunas_lanc = {"id", "data", "conta_debito", "conta_credito", "historico", "valor"}
    if not colunas_plano.issubset(set(plano_df.columns)):
        return jsonify({"erro": f"Plano de contas precisa ter as colunas: {sorted(colunas_plano)}"}), 400
    if not colunas_lanc.issubset(set(lanc_df.columns)):
        return jsonify({"erro": f"Lançamentos precisa ter as colunas: {sorted(colunas_lanc)}"}), 400

    resultado = conciliar(plano_df, lanc_df, periodo_inicio=periodo_inicio, periodo_fim=periodo_fim)
    return jsonify(resultado)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
