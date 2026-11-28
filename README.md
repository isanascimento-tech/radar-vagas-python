# Radar de Vagas

Script em Python para monitorar vagas em APIs públicas da Greenhouse, calcular pontuação por palavras-chave, senioridade, modalidade e localização, exportar os resultados para Excel (`vagas_radar.xlsx`) e enviar alertas via Telegram.

## Tecnologias utilizadas
* Python
* `requests`
* `pandas` e `openpyxl`
* `python-dotenv`
* Telegram Bot API

## Como executar
1. Clone o repositório e acesse a pasta do projeto.
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt