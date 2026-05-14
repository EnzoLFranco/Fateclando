import rsa

meu_nome = input("Digite o SEU nome (ex: joao): ").strip().lower()

print(f"Gerando chaves de 512 bits para {meu_nome}...")
pub, pri = rsa.newkeys(512)

with open(f'pub_{meu_nome}.pem', 'wb') as f:
    f.write(pub.save_pkcs1())
with open(f'pri_{meu_nome}.pem', 'wb') as f:
    f.write(pri.save_pkcs1())

print(f"Chaves geradas!")