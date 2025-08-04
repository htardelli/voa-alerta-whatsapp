import json
from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials
from unidecode import unidecode

SCOPES = ['https://www.googleapis.com/auth/drive.metadata.readonly']
SERVICE_ACCOUNT_FILE = 'service_account.json'
FOLDER_ID = '1ly6eEEVsuSTiMtGaLhkBe3M1qfQMkHyP'  # sua pasta do Drive com as imagens

def listar_arquivos_drive():
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    service = build('drive', 'v3', credentials=creds)

    query = f"'{FOLDER_ID}' in parents and trashed=false"
    results = service.files().list(q=query, fields="files(id, name)").execute()
    files = results.get('files', [])

    mapa_imagens = {}
    for file in files:
        nome = file['name'].upper()
        nome = unidecode(nome)
        # Remove extensão comum
        for ext in ['.JPG', '.JPEG', '.PNG']:
            if nome.endswith(ext):
                nome = nome.replace(ext, '')
        mapa_imagens[nome] = file['id']
    return mapa_imagens

if __name__ == '__main__':
    imagens = listar_arquivos_drive()
    print(json.dumps(imagens, indent=4))
    # Salve o json em arquivo, se quiser:
    with open('imagens_drive.json', 'w', encoding='utf-8') as f:
        json.dump(imagens, f, indent=4)
