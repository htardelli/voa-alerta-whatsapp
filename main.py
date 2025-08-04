from fastapi import FastAPI
import gspread
from google.oauth2.service_account import Credentials
import requests
import time
from unidecode import unidecode
import os
import json

# CONFIGURAÇÕES
SHEET_ID = '1jVFXULdV3ISRq4QuwOFvt0FYWe_9V4XgKH03BEdo7iU'
SHEET_NAME = 'ALERTAS_AUTO'
# SERVICE_ACCOUNT_FILE = 'service_account.json'  # removido, usaremos variável ambiente

ZAPI_INSTANCE_ID = '3E52C6F5A4EF516BBB51166DEAE7FD59'
ZAPI_TOKEN = 'DF13C18DE24DFADD2DC71A4B'
ZAPI_CLIENT_TOKEN = 'F743daa7efce44b45abf2ac36ac01b1ceS'
ZAPI_BASE_URL = f'https://api.z-api.io/instances/{ZAPI_INSTANCE_ID}/token/{ZAPI_TOKEN}'

WHATSAPP_NUMBER = '5585996838546'

IMAGENS_DRIVE = {
    "VITORIA DA CONQUITA": "1CK6s-Dp3TknPVG530wkGGm88_evShhYR",
    "AZUL FIDELIDADE": "1ss3bUEflCJPNWqIKjz2lUOFzm0Op3rw9",
    "DEFAULT": "12cMLhPasURFPW4-iSTvijeVaiiAuuZ_e",
    "UBERLANDIA": "1oyqUaHEjyoVo1Uee0RW0J8LulHiGNh77",
    "FRANKFURT": "1XwG8CrXDecwjSZ5yqook7dBH0WmRHzgm",
    "GOIANIA": "1gt_HiOpdNfKZTDbpybyTvRDf9MCy-Bqm",
    "TERESINA": "1_vvztmJMRBB04mIvKcq2j0RQJx6DHWjH",
    "VITORIA": "1Hqzz6Pg1gKYWeirmrvu_xPAq9Qu9pdKY",
    "ALERTAS PERSONALIZADOS": "1Pbj0DV052uP2TMKl22OvYCiqMO6LP018",
    "SANTIAGO": "1uvBqlbOrJYibCdkNnO9YNWb9ofx_Ifen",
    "CAMPINAS": "1qne-eK4uy3CwP0IKblRVCzltTb1TeOCn",
    "LATAMPASS": "1t5FhZ9YEr0jg2i7C2tgWUvZm47lYHrfi",
    "JOANESBURGO": "1ZPmtyELT_PFkfudECHTlQ23EdWKG_epf",
    "SALVADOR": "1t_DGd_4oyFWpjw-lKbWrm-NODml9ubx1",
    "RECIFE": "1RGVOe06ER0fnO8EXt20M_vxZXwA5KEdZ",
    "BARCELONA": "1Vl7V6tD-kcu3YRwiyKVRO0mFtvtXpP5z",
    "BUENOS AIRES": "1lskvq0bamYorXuPt6A3uYKLbeg_xMOaW",
    "RIO DE JANEIRO": "1xN6MvR7-fh91hBdm6sGISsiMZNGM6znd",
    "IBERIA": "153r_8CAu2K-Nqgy2u5eLnIKX9-g_fiFb",
    "SMILES": "1Qb9hZq4szPdUHjDJKGksFsW8JD9H6cyu",
    "CORRIDA": "16tdf4b0qkWeouvdl9WIYmH4wwGu6Jze-",
    "PARIS": "1lYZ3eE1-8_hHsQCzPrrge0mOlOsPLu2N",
    "BELO HORIZONTE": "150AGU80See3FQ7U1ZP1ThHx2INXbA_-e",
    "SAO PAULO": "1pb1SQPEMS7IL7atd6MSSBKmu6EtGLvkf",
    "SAO PAULO_01": "16synqjdc51AiRiFbYqLCNNctosSn9Qh1",
    "MENDOZA": "1czqY1vkONLdp1QBH4AaTHpmBIhsqD7nf",
    "ARACAJU": "1xlHj-433YfhjsakI7YpCULxl0D4gnlWB",
    "PORTO": "1U5TDgkkc1PA48vpcfdOLZZbklHf6_tfM",
    "ESFERA": "1ZwKlZFzuW_gDCr0cww7RQ5tRkNC910Fe",
    "BELEM": "1qdu6feSAGUP6LUbXKV_ZtpmUNt3aAw-I",
    "FLORIANOPOLIS": "1mFBsL0vTuaVeRkBpZWKgXxZs89Nv2HRa",
    "2": "1D1WDdzIWeWafjjlhMOi_Gap7IsgnBIwj",
    "MACEIO": "1A64Wh3KRfaxPYsKwWNh9keku-hZ60Xjk",
    "FOZ DO IGUACU": "1-_xKEHX-l19Jbldxcwv8JUMVlsvIxGiu",
    "NATAL": "1XHD4B4AsLbO9GJodUsuKsfS2fc0bswfB",
    "MUNIQUE": "1OUMgGX_tiDlH6TfffM6UEI0HIut_iTYn",
    "MONTEVIDEU": "1vx0eYgSpXuWzSCEasseS5MT3UHq2oRSE",
    "LIVELO": "1oqJYEO4VtzH2ggLtt9rJS9UzPojtwogN",
    "1": "1OdPOlzU_Yqjb_R4xZbaPBHB0UHIfbwcy",
    "NAVEGANTES": "1J_21-gntk4WHibN5oCj3PFI5RHX2KVht",
    "LISBOA": "1I3stUY7bhdS_5WcyWUxWofcPKXHywPHJ",
    "ALL": "1gEWuP7VD1wTvXOfdtnPP35Sw_sS81-Y2",
    "IRONMAN": "1mbuZII8OeMGoAC5m7zkOZrVIdkCsfdvs",
    "FORTALEZA": "1p1WFcv06u0vg9AX9HkmtKgDnFXrgfsGp",
    "CARTAGENA": "1nzFTGEL1zZJK1NbPUyGBj5TGlZeLy0nr",
}

app = FastAPI()

def get_gsheet():
    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    # Lê as credenciais da variável de ambiente
    service_account_info = json.loads(os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"])
    creds = Credentials.from_service_account_info(service_account_info, scopes=scopes)
    client = gspread.authorize(creds)
    return client.open_by_key(SHEET_ID).worksheet(SHEET_NAME)

def extrair_cidade(destino):
    try:
        cidade = destino.split('-')[1].strip()
    except IndexError:
        cidade = destino.strip()
    cidade = unidecode(cidade).upper()
    return cidade

def get_link_imagem(destino, programa):
    cidade = extrair_cidade(destino)
    img_id = IMAGENS_DRIVE.get(cidade)
    if img_id:
        return f"https://drive.google.com/uc?id={img_id}"
    programa = unidecode(programa.strip().upper())
    img_id = IMAGENS_DRIVE.get(programa)
    if img_id:
        return f"https://drive.google.com/uc?id={img_id}"
    return f"https://drive.google.com/uc?id={IMAGENS_DRIVE['DEFAULT']}"

def enviar_alerta_zapi(phone, mensagem, link_img):
    headers = {"Client-Token": ZAPI_CLIENT_TOKEN}
    url = f"{ZAPI_BASE_URL}/send-image"  # endpoint para envio combinado texto + imagem
    payload = {
        "phone": phone,
        "image": link_img,
        "caption": mensagem
    }
    r = requests.post(url, json=payload, headers=headers, timeout=30)
    print(f"[DEBUG] Envio status: {r.status_code} | resposta: {r.text}")
    if r.status_code == 200 and 'error' not in r.text.lower():
        return True, r.text
    else:
        return False, r.text

@app.post("/enviar_alertas")
def enviar_alertas():
    print("[DEBUG] Endpoint /enviar_alertas chamado")
    ws = get_gsheet()
    data = ws.get_all_records()
    linhas_enviadas = []
    encontrou_pendente = False

    for idx, linha in enumerate(data, start=2):
        if str(linha.get('STATUS_ENVIO', '')).strip() == '':
            encontrou_pendente = True
            mensagem = linha.get('TEXTO_COMPLETO', '')
            destino = linha.get('DESTINO', '')
            programa = linha.get('PROGRAMA', '')
            print(f"[DEBUG] Alerta pendente na linha {idx}: destino={destino}, programa={programa}")

            link_img = get_link_imagem(destino, programa)
            ok, resposta = enviar_alerta_zapi(WHATSAPP_NUMBER, mensagem, link_img)
            if ok:
                ws.update_cell(idx, list(linha.keys()).index('STATUS_ENVIO')+1, "enviado")
                linhas_enviadas.append(idx)
                time.sleep(1)
            else:
                print(f"[ERROR] Falha ao enviar alerta da linha {idx}: {resposta}")

    if not encontrou_pendente:
        print("[DEBUG] Não há alertas pendentes.")
        return {"mensagem": "Não há alertas pendentes"}

    return {"enviados": linhas_enviadas}
