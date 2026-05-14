import socket
import rsa
from threading import Thread

global tcp_con

print("--- CONFIGURAÇÃO DO SERVIDOR ---")
meu_nome = input("Digite o seu nome: ").strip()
nome_contato = input("Digite o nome do contato que vai se conectar: ").strip()

arquivo_pri_meu = f"pri_{meu_nome.lower()}.pem"
arquivo_pub_contato = f"pub_{nome_contato.lower()}.pem"

try:
    with open(arquivo_pri_meu, 'rb') as f:
        minha_chave_privada = rsa.PrivateKey.load_pkcs1(f.read())

    with open(arquivo_pub_contato, 'rb') as f:
        chave_pub_contato = rsa.PublicKey.load_pkcs1(f.read())
except FileNotFoundError:
    print(f"Erro: Não foi possível encontrar as chaves. Verifique se {arquivo_pri_meu} e {arquivo_pub_contato} existem.")
    exit()

def enviar():
    global tcp_con
    while True:
        try:
            msg = input()
            msg_criptografada = rsa.encrypt(msg.encode('utf-8'), chave_pub_contato)
            tcp_con.send(msg_criptografada)
        except Exception as e:
            print("Erro ao enviar:", e)
            break

HOST = ''
PORT = 5002

tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
orig = (HOST, PORT)
tcp.bind(orig)
tcp.listen(1)

print(f"\n{meu_nome} (Servidor) aguardando conexão na porta {PORT}...")

while True:
    tcp_con, cliente = tcp.accept()
    print(f"[{nome_contato} conectou-se a partir de {cliente}]\n")
    print("Digite suas mensagens (Para sair feche o terminal):\n")
    
    t_env = Thread(target=enviar, args=())
    t_env.start()
    
    while True:
        try:
            msg_criptografada = tcp_con.recv(1024)
            if not msg_criptografada: break
            
            msg_descriptografada = rsa.decrypt(msg_criptografada, minha_chave_privada).decode('utf-8')
            print(f"{nome_contato}: {msg_descriptografada}")
        except Exception as e:
            print("Erro ao receber/descriptografar:", e)
            break
            
    print(f"\nFinalizando conexão com {nome_contato} ({cliente})")
    tcp_con.close()