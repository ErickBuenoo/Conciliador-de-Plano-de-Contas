"""Gera arquivos de exemplo (plano de contas e lançamentos) para demonstração do conciliador."""
import pandas as pd
import os

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "dados")
os.makedirs(OUT_DIR, exist_ok=True)

plano_contas = [
    ("1", "ATIVO", "Ativo", "Devedora", "Sintética", "Ativa"),
    ("1.1", "ATIVO CIRCULANTE", "Ativo", "Devedora", "Sintética", "Ativa"),
    ("1.1.01", "Caixa", "Ativo", "Devedora", "Analítica", "Ativa"),
    ("1.1.02", "Bancos Conta Movimento", "Ativo", "Devedora", "Analítica", "Ativa"),
    ("1.1.03", "Clientes", "Ativo", "Devedora", "Analítica", "Ativa"),
    ("1.1.04", "Estoques", "Ativo", "Devedora", "Analítica", "Ativa"),
    ("1.1.05", "Adiantamento a Fornecedores", "Ativo", "Devedora", "Analítica", "Inativa"),
    ("1.2", "ATIVO NÃO CIRCULANTE", "Ativo", "Devedora", "Sintética", "Ativa"),
    ("1.2.01", "Imobilizado", "Ativo", "Devedora", "Analítica", "Ativa"),
    ("1.2.02", "Depreciação Acumulada", "Ativo", "Credora", "Analítica", "Ativa"),
    ("2", "PASSIVO", "Passivo", "Credora", "Sintética", "Ativa"),
    ("2.1", "PASSIVO CIRCULANTE", "Passivo", "Credora", "Sintética", "Ativa"),
    ("2.1.01", "Fornecedores", "Passivo", "Credora", "Analítica", "Ativa"),
    ("2.1.02", "Empréstimos e Financiamentos", "Passivo", "Credora", "Analítica", "Ativa"),
    ("2.1.03", "Obrigações Trabalhistas", "Passivo", "Credora", "Analítica", "Ativa"),
    ("2.1.04", "Impostos a Recolher", "Passivo", "Credora", "Analítica", "Ativa"),
    ("2.2", "PASSIVO NÃO CIRCULANTE", "Passivo", "Credora", "Sintética", "Ativa"),
    ("2.2.01", "Financiamentos de Longo Prazo", "Passivo", "Credora", "Analítica", "Ativa"),
    ("3", "PATRIMÔNIO LÍQUIDO", "PL", "Credora", "Sintética", "Ativa"),
    ("3.1.01", "Capital Social", "PL", "Credora", "Analítica", "Ativa"),
    ("3.1.02", "Lucros Acumulados", "PL", "Credora", "Analítica", "Ativa"),
    ("4", "RECEITAS", "Receita", "Credora", "Sintética", "Ativa"),
    ("4.1.01", "Receita de Vendas", "Receita", "Credora", "Analítica", "Ativa"),
    ("4.1.02", "Receita de Serviços", "Receita", "Credora", "Analítica", "Ativa"),
    ("4.1.03", "Descontos Concedidos", "Receita", "Devedora", "Analítica", "Ativa"),
    ("5", "DESPESAS", "Despesa", "Devedora", "Sintética", "Ativa"),
    ("5.1.01", "CMV - Custo da Mercadoria Vendida", "Despesa", "Devedora", "Analítica", "Ativa"),
    ("5.1.02", "Despesas Administrativas", "Despesa", "Devedora", "Analítica", "Ativa"),
    ("5.1.03", "Despesas com Pessoal", "Despesa", "Devedora", "Analítica", "Ativa"),
    ("5.1.04", "Despesas Financeiras", "Despesa", "Devedora", "Analítica", "Ativa"),
    ("5.1.05", "Despesas com Vendas", "Despesa", "Devedora", "Analítica", "Ativa"),
]

df_plano = pd.DataFrame(
    plano_contas,
    columns=["codigo", "nome", "tipo", "natureza", "classificacao", "status"],
)
df_plano.to_excel(os.path.join(OUT_DIR, "plano_contas.xlsx"), index=False)

# (id, data, conta_debito, conta_credito, historico, valor)
lancamentos = [
    (1, "2026-01-05", "1.1.01", "4.1.01", "Venda à vista - balcão", 1500.00),
    (2, "2026-01-06", "1.1.03", "4.1.01", "Venda a prazo - cliente ABC", 3200.00),
    (3, "2026-01-06", "5.1.01", "1.1.04", "Baixa de estoque - CMV", 1800.00),
    (4, "2026-01-07", "5.1.02", "1.1.02", "Pagamento conta de energia", 450.00),
    (5, "2026-01-08", "2.1.01", "1.1.02", "Pagamento a fornecedor", 2100.00),
    (6, "2026-01-08", "5.1.03", "2.1.03", "Provisão de salários", 8500.00),
    (7, "2026-01-09", "1.1.02", "4.1.02", "Recebimento de serviço prestado", 950.00),
    (8, "2026-01-10", "5.1.04", "1.1.02", "Juros sobre empréstimo", 320.00),
    (9, "2026-01-10", "1.1.01", "1.1.02", "Transferência caixa para banco", 1000.00),
    (10, "2026-01-11", "4.1.03", "1.1.03", "Desconto concedido a cliente", 150.00),
    (11, "2026-01-12", "1.1.04", "2.1.01", "Compra de mercadoria a prazo", 4300.00),
    (12, "2026-01-12", "5.1.05", "1.1.02", "Comissão de vendas", 600.00),
    (13, "2026-01-13", "1.1.03", "4.1.01", "Venda a prazo - cliente XYZ", 2750.00),
    (14, "2026-01-14", "2.1.04", "1.1.02", "Pagamento de ICMS", 1280.00),
    (15, "2026-01-15", "1.2.01", "2.1.02", "Aquisição de equipamento financiado", 12000.00),
    # --- divergências propositais a partir daqui ---
    (16, "2026-01-15", "1.1", "4.1.01", "Venda à vista - balcão", 800.00),               # conta sintética
    (17, "2026-01-16", "1.1.06", "4.1.01", "Venda à vista - balcão", 500.00),             # conta inexistente
    (18, "2026-01-16", "1.1.05", "1.1.02", "Adiantamento a fornecedor XPTO", 700.00),     # conta inativa
    (19, "2026-01-17", "5.1.02", "5.1.02", "Lançamento de ajuste interno", 200.00),       # mesma conta D/C
    (20, "2026-01-17", "5.1.02", "1.1.02", "Compra de material de escritório", 0.00),     # valor inválido (zero)
    (21, "2026-01-18", "1.1.02", "5.1.02", "Reembolso de despesa administrativa", 90.00), # natureza atípica (credita despesa)
    (22, "2026-01-19", "4.1.01", "1.1.01", "Estorno de venda mal lançado", 300.00),       # natureza atípica (debita receita)
    (23, "2026-01-20", "1.1.03", "4.1.01", "Venda a prazo - cliente DEF", -450.00),       # valor negativo
    (24, "2025-11-30", "1.1.01", "4.1.02", "Serviço prestado - lançamento fora do período", 600.00),  # data fora do período
    (25, "2026-01-21", "2.1.99", "1.1.02", "Pagamento de obrigação diversa", 980.00),     # conta inexistente
]

df_lanc = pd.DataFrame(
    lancamentos,
    columns=["id", "data", "conta_debito", "conta_credito", "historico", "valor"],
)
df_lanc.to_excel(os.path.join(OUT_DIR, "lancamentos.xlsx"), index=False)

print(f"Gerado: {OUT_DIR}/plano_contas.xlsx ({len(df_plano)} contas)")
print(f"Gerado: {OUT_DIR}/lancamentos.xlsx ({len(df_lanc)} lançamentos)")
