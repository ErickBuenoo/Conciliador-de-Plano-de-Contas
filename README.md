# Conciliador de Plano de Contas

Ferramenta que compara lançamentos contábeis (partidas dobradas) com o plano de contas cadastrado e aponta divergências automaticamente — um problema real do dia a dia de quem trabalha com escrituração fiscal/contábil, resolvido com automação.

## O problema

Em qualquer empresa, é comum lançamentos contábeis serem feitos com contas erradas, inativas, sintéticas (que não deveriam receber lançamento direto), ou com valores inconsistentes. Identificar isso manualmente, conta por conta, é lento e sujeito a erro humano — especialmente em volumes grandes de lançamentos.

Este projeto automatiza essa conferência.

## O que ele valida

| Regra | Severidade | Descrição |
|---|---|---|
| Conta inexistente | Alta | A conta usada no lançamento não existe no plano de contas |
| Conta sintética | Alta | Lançamento direto em conta sintética (deveria ser analítica) |
| Valor inválido | Alta | Valor zerado ou negativo |
| Conta inativa | Média | Conta usada está marcada como inativa |
| Mesma conta | Média | Conta de débito igual à de crédito (lançamento sem efeito) |
| Data fora do período | Média | Lançamento fora do período de competência informado |
| Natureza atípica | Baixa | Conta de Receita/Despesa movimentada no lado contrário ao esperado |

## Arquitetura

```
conciliador-plano-contas/
├── backend/
│   ├── app.py            # API Flask (endpoints REST)
│   └── conciliador.py    # motor de validação (lógica de negócio)
├── frontend/
│   └── index.html        # dashboard (HTML/CSS/JS + Chart.js)
├── dados_exemplo/
│   └── gerar_dados.py    # gera plano de contas e lançamentos de exemplo
├── dados/                # arquivos .xlsx de exemplo (gerados)
└── requirements.txt
```

**Stack:** Python (Flask, pandas, openpyxl) no backend; HTML/CSS/JavaScript puro + Chart.js no frontend, sem frameworks pesados — fácil de rodar e de ler o código.

## Como rodar localmente

```bash
pip install -r requirements.txt
python dados_exemplo/gerar_dados.py     # gera os arquivos de exemplo em /dados
cd backend
python app.py
```

Acesse `http://localhost:5000`. Clique em **"Usar dados de exemplo"** para ver a análise rodando, ou suba seus próprios arquivos `.xlsx`.

## Formato dos arquivos de entrada

**Plano de contas** (`plano_contas.xlsx`):

| codigo | nome | tipo | natureza | classificacao | status |
|---|---|---|---|---|---|
| 1.1.01 | Caixa | Ativo | Devedora | Analítica | Ativa |

**Lançamentos** (`lancamentos.xlsx`):

| id | data | conta_debito | conta_credito | historico | valor |
|---|---|---|---|---|---|
| 1 | 2026-01-05 | 1.1.01 | 4.1.01 | Venda à vista | 1500.00 |

## API

- `GET /api/exemplo` — roda a conciliação com os dados de exemplo
- `POST /api/conciliar` — recebe `plano` e `lancamentos` (multipart/form-data) e retorna o relatório em JSON

## Possíveis evoluções

- Suporte a importação direta de SPED Contábil
- Histórico de análises com banco de dados
- Exportação do relatório de divergências em Excel/PDF
- Autenticação multiusuário para uso por escritório contábil
