# set the midpoint
qtd_itens = float(input("Informe a quantidade de itens: "))
nome=[]; quantidade=[]; preco=[]    

for i in range(int(qtd_itens)):
    nome.append(input(f"Informe o nome do item: "))
    quantidade.append(input(f"Informe a quantidade do item: "))
    preco.append(input(f"Informe o preço: "))

print("Itens cadastrados com sucesso!")

for i in range(len(nome)):
    print(f"Nome: {nome[i]}, Quantidade: {quantidade[i]}, Preço: {preco[i]}")
