import socket
import rsa
from threading import Thread

global tcp_con

print("--- CONFIGURAÇÃO DO CLIENTE ---")
meu_nome = input("Digite o seu nome: ").strip()
nome_contato = input("Digite o nome do contato (Servidor): ").strip()

arquivo_pri_meu = f"pri_{meu_nome.lower()}.pem"
arquivo_pub_contato = f"pub_{nome_contato.lower()}.pem"

try:
    with open(arquivo_pri_meu, 'rb') as f:
        minha_chave_privada = rsa.PrivateKey.load_pkcs1(f.read())

    # Carrega a chave pública do contato
    with open(arquivo_pub_contato, 'rb') as f:
        chave_pub_contato = rsa.PublicKey.load_pkcs1(f.read())
except FileNotFoundError:
    print(f"Erro: Não foi possível encontrar as chaves. Verifique se {arquivo_pri_meu} e {arquivo_pub_contato} existem.")
    exit()

def receber():
    global tcp_con
    while True:
        try:
            msg_criptografada = tcp_con.recv(1024)
            if not msg_criptografada: break
            
            msg_descriptografada = rsa.decrypt(msg_criptografada, minha_chave_privada).decode('utf-8')
            print (f"{nome_contato}: {msg_descriptografada}")
        except Exception as e:
            print("Erro ao receber/descriptografar:", e)
            break

def enviar():
    global tcp_con
    print(f"\nConectado! Digite suas mensagens (Para sair feche o terminal):\n")
    while True:
        try:
            msg = input()
            msg_criptografada = rsa.encrypt(msg.encode('utf-8'), chave_pub_contato)
            tcp_con.send(msg_criptografada)
        except Exception as e:
            print("Erro ao enviar:", e)
            break

# No cliente.py, troque a linha SERVER = '127.0.0.1' por:
SERVER = input("Digite o IP do Servidor (ou aperte Enter para localhost): ").strip()
if SERVER == '':
    SERVER = '127.0.0.1'
PORT = 5002

tcp_con = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
dest = (SERVER, PORT)

try:
    tcp_con.connect(dest)
except ConnectionRefusedError:
    print(f"\nErro: Não foi possível conectar. Verifique se o {nome_contato} (Servidor) já está rodando.")
    exit()

t_rec = Thread(target=receber, args=())
t_rec.start()

t_env = Thread(target=enviar, args=())
t_env.start()