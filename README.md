# Dashboard de Logística e Fretes (Looker Studio + Python)

[![CI — Freight KPIs & Data Integrity](https://github.com/CaioScientistTI/dashboard-logistica-fretes/actions/workflows/ci.yml/badge.svg)](https://github.com/CaioScientistTI/dashboard-logistica-fretes/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Tests 5/5](https://img.shields.io/badge/Tests-5%2F5%20unittest-1B6B52?style=flat-square)
![Zero Dependencies](https://img.shields.io/badge/Runtime-Zero%20External%20Deps-06264D?style=flat-square)

Projeto de **BI e Engenharia de Dados Logísticos** com dataset fictício de **420 entregas** (`2026-06-01` a `2026-11-30`), estruturado para modelagem de indicadores no **Looker Studio** e acompanhado de um pipeline Python auditável (`analyze_freights.py`) com **aritmética `Decimal`, validação estrita de schema CSV, quebras por rota/cliente/veículo/tipo de carga, CLI `--json` e suíte `unittest`**.

> **Transparência:** todos os dados de [`entregas_ficticias_transportadora.csv`](entregas_ficticias_transportadora.csv) são **100% fictícios**, criados exclusivamente para demonstração de modelagem de KPIs logísticos e automação analítica em portfólio.

```mermaid
flowchart LR
    CSV["entregas_ficticias_transportadora.csv (420 linhas)"] --> Val["Validação de Schema & Regras (load_deliveries)"]
    Val --> KPI["Agregação Decimal (OTIF · Margem · R$/km · Rota/Cliente/Veículo/Carga)"]
    KPI --> Out1["Looker Studio (Dashboard Executivo)"]
    KPI --> Out2["CLI --json & Testes em CI (GitHub Actions)"]
```

---

## Indicadores verificados no dataset (`420 entregas`)

| Indicador | Fórmula | Valor no dataset |
| --- | --- | ---: |
| **Entregas no prazo (OTIF)** | `entregas_no_prazo / total_entregas` | **80,2%** (337 / 420) |
| **Atraso médio (quando atrasa)** | `média(dias_atraso > 0)` | **2,19 dias** (83 atrasos) |
| **Faturamento total** | `SUM(valor_cobrado_rs)` | **R$ 731.441,89** |
| **Custo total de frete** | `SUM(custo_frete_rs)` | **R$ 584.466,76** |
| **Margem bruta** | `(faturamento - custo) / faturamento` | **R$ 146.975,13 (20,1%)** |
| **Custo médio por km** | `SUM(custo_frete_rs) / SUM(distancia_km)` | **R$ 4,21 / km** (138.870 km) |
| **Volume transportado** | `SUM(peso_kg) / 1000` | **4.948,5 toneladas** |

### Desempenho por rota

| Rota | Entregas | OTIF | Custo / km | Margem bruta |
| --- | ---: | ---: | ---: | ---: |
| Campinas-SP > São Paulo-SP | 86 | 91,9% | R$ 5,62 | 19,5% |
| Campinas-SP > Santos-SP | 72 | 88,9% | R$ 4,92 | 19,9% |
| Campinas-SP > Belo Horizonte-MG | 72 | 69,4% | R$ 3,79 | 20,7% |
| Campinas-SP > Ribeirão Preto-SP | 70 | 80,0% | R$ 4,69 | 20,3% |
| Campinas-SP > Rio de Janeiro-RJ | 67 | 70,1% | R$ 4,02 | 20,6% |
| Campinas-SP > Curitiba-PR | 53 | 77,4% | R$ 4,10 | 18,9% |

**Leitura operacional:** corredores curtos dentro de SP (`São Paulo` e `Santos`) atingem OTIF entre 88,9% e 91,9%, porém com maior custo/km pela diluição menor de custo fixo por distância; já os corredores interestaduais (`Belo Horizonte` e `Rio de Janeiro`) apresentam menor custo/km (R$ 3,79–R$ 4,02), mas concentram o principal gargalo de pontualidade (OTIF ~70%).

---

## Dicionário de dados (`entregas_ficticias_transportadora.csv`)

| Coluna | Descrição |
| --- | --- |
| `id_entrega` | Identificador único da entrega fictícia |
| `data_coleta`, `data_prevista`, `data_entrega` | Datas de coleta, prazo acordado e entrega efetiva (`YYYY-MM-DD`) |
| `cliente` | Cliente fictício (6 contas: Alfa Alimentos, Beta Autopeças, Delta Móveis, Gama Farma, Ômega Varejo, Sigma Química) |
| `rota` | Origem e destino da operação partindo de Campinas-SP |
| `tipo_carga` | Modalidade (`Fracionada`, `Paletizada`, `Seca`, `Refrigerada`) |
| `veiculo` | Porte utilizado (`VUC`, `Toco`, `Truck`, `Carreta`) |
| `peso_kg`, `distancia_km` | Peso embarcado (kg) e distância percorrida (km) |
| `custo_frete_rs`, `valor_cobrado_rs` | Custo operacional e valor faturado (R$) |
| `status_prazo`, `dias_atraso` | Classificação (`No prazo` / `Atrasada`) e dias de atraso |

---

## Como reproduzir os cálculos e rodar os testes

Sem dependências externas (apenas Python 3.10+):

```bash
# Resumo legível no terminal (ou --json para integração em pipelines)
python3 analyze_freights.py
python3 analyze_freights.py --json

# Validar integridade do dataset e cálculos de KPI
python3 -m unittest -v
```

---

## Projeto complementar em produção

Para a evolução completa de operação logística em software full-stack (Site SEO, App PWA offline-first em IndexedDB para Android/iOS, Painel do Gestor e API Django + PostgreSQL), veja **[Aplicativo-AbbaLog](https://github.com/CaioScientistTI/Aplicativo-AbbaLog)**.
