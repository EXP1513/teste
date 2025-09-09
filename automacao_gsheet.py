import time
import os
import pandas as pd
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import gspread
from gspread_dataframe import set_with_dataframe
from oauth2client.service_account import ServiceAccountCredentials

# CONFIGURAÇÕES DO USUÁRIO
DOWNLOADS_PATH = os.path.expanduser('~/Downloads')  # Modifique se sua pasta de downloads for outra
SPREADSHEET_KEY = '1s-2qxlFay4624nz9KaQg2FI36iJOkRJ1b958OXw8dpQ'  # Chave do seu Google Sheets
NOME_ABA = 'COMET'  # Nome da aba da planilha

def upload_to_gsheets(file_path):
    # Lê o arquivo
    if file_path.endswith('.xlsx'):
        df = pd.read_excel(file_path)
    elif file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    else:
        print('Formato do arquivo não suportado:', file_path)
        return
    
    # Autorização Google Sheets
    scope = ["https://spreadsheets.google.com/feeds",'https://www.googleapis.com/auth/drive']
    creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
    client = gspread.authorize(creds)
    
    # Acessa planilha e aba
    sh = client.open_by_key(SPREADSHEET_KEY)
    worksheet = sh.worksheet(NOME_ABA)
    
    # Limpa aba antes de colar (atualiza para planilhas que aceitam clear)
    worksheet.clear()
    
    # Sobe dataframe inteiro
    set_with_dataframe(worksheet, df)
    print(f'Arquivo {file_path} enviado para Google Sheets.')

class DownloadHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory and (event.src_path.endswith('.xlsx') or event.src_path.endswith('.csv')):
            print('Novo arquivo detectado:', event.src_path)
            upload_to_gsheets(event.src_path)

if __name__ == "__main__":
    print("Monitorando downloads. Baixe o relatório normalmente, o envio será automático.")
    event_handler = DownloadHandler()
    observer = Observer()
    observer.schedule(event_handler, DOWNLOADS_PATH, recursive=False)
    observer.start()
    try:
        while True:
            time.sleep(10)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

