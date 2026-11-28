
import os
import requests
import pandas as pd
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

def montar_mensagem(vagas):
    linhas = [f"Radar de Vagas: {len(vagas)} oportunidade(s) encontrada(s)\n"]
    for vaga in vagas:
        linhas.append(
            f"[{vaga['Score']} pts] {vaga['Cargo']} - {vaga['Empresa']}\n"
            f"Local: {vaga['Local']}\n"
            f"Link: {vaga['Link']}\n"
        )
    return "\n".join(linhas)


def enviar_telegram(texto, token, chat_id):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": texto,
        "disable_web_page_preview": True,
    }
    resp = requests.post(url, json=payload)
    if resp.status_code == 200:
        print("Alerta enviado no Telegram com sucesso!")
    else:
        print("Erro ao enviar no Telegram:", resp.status_code, resp.text)


def enviar_email(assunto, corpo, remetente, senha_app, destinatario):
    msg = EmailMessage()
    msg["Subject"] = assunto
    msg["From"] = remetente
    msg["To"] = destinatario
    msg.set_content(corpo)

    with smtplib.SMTP("smtp.gmail.com", 587) as servidor:
        servidor.starttls()
        servidor.login(remetente, senha_app)
        servidor.send_message(msg)
    print("Alerta enviado por e-mail com sucesso!")

# Exemplo: API pública de vagas da Greenhouse (usando a Wellhub/Gympass como teste)ss
empresas = ["gympass", "nubank", "quintoandar", "stone", "vtex"]
pesos = {
    # Domínio de Negócio & Dados
    "people": 25,
    "analytics": 20,
    "dados": 20,
    "data": 20,
    "bi": 15,
    "mis": 20,
    "sql": 15,
    "python": 15,
    "power bi": 15,
    "rh": 20,
    # Localidade e Modalidade (Remoto + RJ Híbrido)
    "remote": 15,
    "remoto": 15,
    "rio de janeiro": 15,
    "rj": 10,
    "híbrido": 10,
    "hybrid": 10,
    # Senioridade e ajustes de local
    "junior": 15,
    "júnior": 15,
    "pleno": 5,
    "são paulo": -10,
    "senior": -40,
    "sênior": -40,
    "especialista": -40,
    "sênior": -40,
    "especialista": -40,
    "gerente": -40,
    "staff": -40,
}
import pandas as pd

vagas_filtradas = []

for empresa in empresas:
    url = f"https://boards-api.greenhouse.io/v1/boards/{empresa}/jobs"
    resposta = requests.get(url)

    if resposta.status_code == 200:
        dados = resposta.json()
        vagas = dados.get("jobs", [])
        print(f"Sucesso! Encontrei {len(vagas)} vagas abertas na {empresa.upper()}.\n")

        for vaga in vagas:
            titulo = vaga.get("title", "")
            if "analytics" in titulo.lower() or "dados" in titulo.lower() or "data" in titulo.lower():
                local = vaga.get("location", {}).get("name") or ""
                link = vaga.get("absolute_url")
                texto_analise = f"{titulo} {local}".lower()
                score = 0

                for termo, pontos in pesos.items():
                    if termo in texto_analise:
                        score += pontos

                if score >= 25:
                    vagas_filtradas.append({
                        "Empresa": empresa.upper(),
                        "Cargo": titulo,
                        "Local": local,
                        "Score": score,
                        "Link": link,
                    })
                    print(f"- [{score} pts] {titulo} | Local: {local}")
                    print(f"  Link: {link}\n")
    else:
        print(f"Erro ao acessar {empresa}:", resposta.status_code)

# Fora do 'for empresa in empresas:': gera a planilha se houver vagas aprovadas
if vagas_filtradas:
    df = pd.DataFrame(vagas_filtradas)
    df = df.sort_values(by="Score", ascending=False)
    df.to_excel("vagas_radar.xlsx", index=False)
    mensagem = montar_mensagem(vagas_filtradas)

    TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

if TELEGRAM_TOKEN and TELEGRAM_CHAT_ID:
    enviar_telegram(mensagem, TELEGRAM_TOKEN, TELEGRAM_CHAT_ID)
else:
    print("Aviso: TELEGRAM_TOKEN ou TELEGRAM_CHAT_ID não encontrados no .env.")