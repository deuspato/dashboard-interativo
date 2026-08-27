import os
import pandas as pd
import plotly.express as px
import plotly.io as pio
from flask import Flask, render_template_string

app = Flask(__name__)

# 1. CARGA E TRATAMENTO DOS DADOS
caminho_excel = "resultadoConsulta.xlsx"
if os.path.exists(caminho_excel):
    tabela = pd.read_excel(caminho_excel)
else:
    tabela = pd.read_csv("resultadoConsulta.xlsx - Resultado.csv")

tabela = tabela.dropna()

# 2. FUNÇÕES DOS GRÁFICOS
def gerar_grafico_linha():
    tabela_numerica = tabela.set_index('Países')
    tabela_grafico = tabela_numerica.T
    if 'Bloco Econômico' in tabela_grafico.index:
        tabela_grafico = tabela_grafico.drop(index='Bloco Econômico')
    
    grafico = px.line(
        tabela_grafico, 
        title="Histórico de Exportações do Brasil por País (US$ FOB)", 
        labels={"index": "Ano", "value": "Valor (US$)", "variable": "Países"},
        template="plotly_white"
    )
    return pio.to_html(grafico, full_html=False, include_plotlyjs='cdn')

def gerar_grafico_histograma():
    grafico = px.histogram(
        tabela, 
        x="Bloco Econômico",
        title="Distribuição de Registros por Bloco Econômico",
        color="Bloco Econômico",
        template="plotly_white"
    )
    return pio.to_html(grafico, full_html=False, include_plotlyjs='cdn')

# 3. ROTA PRINCIPAL
@app.route('/')
def home():
    html_grafico_linha = gerar_grafico_linha()
    html_grafico_histograma = gerar_grafico_histograma()
    
    total_paises = tabela['Países'].nunique()
    blocos = tabela['Bloco Econômico'].nunique()
    
    # CONVERTE A TABELA PANDAS EM TABELA HTML DO BOOTSTRAP
    # classes='table table-striped table-hover table-bordered' deixa a tabela linda automaticamente
    tabela_html = tabela.to_html(classes='table table-striped table-hover table-bordered', index=False)
    
    html_completo = f"""
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Dashboard de Exportações</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body {{ background-color: #f8f9fa; color: #333; }}
            header {{ background: linear-gradient(135deg, #1e3c72, #2a5298); color: white; padding: 30px 0; text-align: center; }}
            .secao {{ background: white; padding: 25px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); margin-bottom: 30px; }}
            .table-responsive {{ max-height: 400px; overflow-y: auto; border: 1px solid #dee2e6; border-radius: 4px; }}
            /* Deixa o cabeçalho da tabela fixo no topo ao rolar */
            thead {{ position: sticky; top: 0; background-color: #2a5298; color: white; z-index: 1; }}
        </style>
    </head>
    <body>

        <header>
            <div class="container">
                <h1>Portal de Análise de Comércio Exterior</h1>
                <p class="mb-0">Monitoramento e inteligência de dados analíticos</p>
            </div>
        </header>

        <div class="container my-4">
            
            <div class="row g-3 mb-4">
                <div class="col-md-4">
                    <div class="card p-3 shadow-sm border-0 border-start border-primary border-4">
                        <h6 class="text-muted text-uppercase small">Países Monitorados</h6>
                        <div class="fs-3 fw-bold text-dark">{total_paises}</div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card p-3 shadow-sm border-0 border-start border-success border-4">
                        <h6 class="text-muted text-uppercase small">Blocos Econômicos</h6>
                        <div class="fs-3 fw-bold text-dark">{blocos}</div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card p-3 shadow-sm border-0 border-start border-info border-4">
                        <h6 class="text-muted text-uppercase small">Status da Base</h6>
                        <div class="fs-3 fw-bold text-dark">Dados Tratados</div>
                    </div>
                </div>
            </div>

            <div class="secao">
                <h5 class="border-bottom pb-2 mb-3 text-primary">Base de Dados Comercial</h5>
                <div class="table-responsive">
                    {tabela_html}
                </div>
            </div>

            <div class="row g-4">
                <div class="col-lg-6">
                    <div class="secao">
                        <h5 class="border-bottom pb-2 mb-3 text-primary">Evolução Temporal</h5>
                        {html_grafico_linha}
                    </div>
                </div>
                <div class="col-lg-6">
                    <div class="secao">
                        <h5 class="border-bottom pb-2 mb-3 text-primary">Análise de Blocos</h5>
                        {html_grafico_histograma}
                    </div>
                </div>
            </div>

        </div>

    </body>
    </html>
    """
    return render_template_string(html_completo)

if __name__ == '__main__':
    app.run(debug=True, port=5000)