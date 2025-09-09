from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
from pathlib import Path
import os
import pandas as pd
from datetime import datetime
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

# Substitua 'seu_usuario' pelo seu nome de usuário real
options = Options()
options.add_argument(f"user-data-dir=C:\\Users\\leandro.machado\\AppData\\Local\\Google\\Chrome\\User Data")

driver = webdriver.Chrome(options=options)

try:
    # Abra a página no Chrome
    driver.get('https://admin.microsoft.com/Adminportal/Home#/reportsUsage/LicenseActivity')

    # Aguarde alguns segundos para carregar a página (ajuste o tempo se necessário)
    time.sleep(10)

    # Localize o elemento pelo XPath (ajuste o XPath conforme a estrutura da página)
    xpath = "/html/body/div[1]/div[1]/div[1]/main/div[2]/div/div[2]/div/div/div/div/div[3]/div/div/div/div/div/div/div[1]/button"
    elemento = driver.find_element(By.XPATH, xpath)

    # Clique no elemento
    elemento.click()

    # Aguarde um pouco para observar o clique (opcional)
    time.sleep(10)

finally:
    # Feche o navegador
    driver.quit()

time.sleep(10)

# Caminho para a pasta Downloads (ajustado para o seu sistema)
downloads_path = os.path.expanduser(r'C:\\Users\\leandro.machado\\Downloads')

# Lista todos os arquivos na pasta Downloads
arquivos = [os.path.join(downloads_path, f) for f in os.listdir(downloads_path) if os.path.isfile(os.path.join(downloads_path, f))]

# Verifica o último arquivo modificado
ultimo_arquivo = max(arquivos, key=os.path.getmtime)

# Carregar e filtrar os dados do CSV
def filter_inactive_users(csv_path):
    data = pd.read_csv(csv_path)
    data['OneDrive Last Activity Date'] = pd.to_datetime(data['OneDrive Last Activity Date'], errors='coerce')
    cutoff_date = datetime(2025, 3, 10)
    
    inactive_users = data[
        (data['Has OneDrive License'] == True) & 
        (data['OneDrive Last Activity Date'].notna()) & 
        (data['OneDrive Last Activity Date'] < cutoff_date)
    ]
    
    return inactive_users['User Principal Name'].tolist()

# Caminho do CSV
csv_file_path = ultimo_arquivo

# Filtra os utilizadores inativos
inactive_emails = filter_inactive_users(csv_file_path)

# Salva os e-mails num arquivo de texto
output_file_path = os.path.join(downloads_path, 'inactive_onedrive_users.txt')
with open(output_file_path, 'w') as file:
    for email in inactive_emails:
        file.write(email + '\n')

print(f"Lista de emails de utilizadores inativos foi salva em: {output_file_path}")

def send_email(inactive_emails, pdf_path):
     # Configurações do servidor de e-mail (ajuste conforme necessário)
     smtp_server = ''  # Substitua pelo seu servidor SMTP
     smtp_port = 465  # Porta do servidor SMTP (use 587 para TLS ou 465 para SSL)
     smtp_user = ''  # Seu e-mail
     smtp_password = ''  # Sua senha de e-mail

     # Criação do email
     msg = MIMEMultipart()
     msg['From'] = smtp_user
     msg['Cc'] = ''
     msg['Subject'] = ''

     # Corpo do email
     body = "Segue abaixo a lista de utilizadores que têm licença do OneDrive ativa, mas não a utilizam há mais de um mês."
     msg.attach(MIMEText(body, 'plain'))

     # Converte a lista de e-mails para o formato BCC
     bcc_emails = '; '.join(inactive_emails)
     msg['Bcc'] = ''

     # Anexa o PDF ao e-mail
     try:
         with open(pdf_path, 'rb') as pdf_file:
             part = MIMEApplication(pdf_file.read(), _subtype="pdf")
             part.add_header('Content-Disposition', 'attachment', filename=os.path.basename(pdf_path))
             msg.attach(part)
     except Exception as e:
         print(f"Erro ao anexar o PDF: {e}")
         return

     # Envio do email
     try:
         # Para conexão segura usando SSL (porta 465)
         server = smtplib.SMTP_SSL(smtp_server, smtp_port)
         # Para conexão TLS (use apenas se estiver usando porta 587)
         # server = smtplib.SMTP(smtp_server, smtp_port)
         # server.starttls()
        
         server.login(smtp_user, smtp_password)
         all_recipients = inactive_emails + ['']  # Destinatários BCC + CC
         server.sendmail(smtp_user, all_recipients, msg.as_string())
         server.quit()
         print("Email enviado com sucesso!")
     except Exception as e:
         print(f"Erro ao enviar email: {e}")

 # Caminho para o arquivo PDF a ser anexado
 # Caminho completo para o arquivo PDF
pdf_path = r'C:\Users\leandro.machado\Downloads\.pdf'

# # Envia o email com os utilizadores inativos e anexa o PDF
send_email(inactive_emails, pdf_path)