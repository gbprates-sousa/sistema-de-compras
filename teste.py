import requests

# URL base onde o Flask está rodando
BASE_URL = "http://127.0.0.1:5000"

def testar_rotas():
    print("--- INICIANDO AUTOMAÇÃO DE TESTES (MERCADIN) ---\n")

    # TESTE 1: Rota válida
    print("Teste 1: Acessando a Home Page...")
    response_home = requests.get(f"{BASE_URL}/home")
    if response_home.status_code == 200:
        print("✅ PASSOU: Rota /home carregou corretamente (Status 200).\n")
    else:
        print(f"❌ FALHOU: Retornou {response_home.status_code}\n")

    # TESTE 2: Rota inexistente
    print("Teste 2: Acessando rota inexistente...")
    response_404 = requests.get(f"{BASE_URL}/inexistente")
    if response_404.status_code == 404:
        print("❌ FALHOU: Erro 404 confirmado (Status 404).\n")
    else:
        print(f"❌ FALHOU: Retornou {response_404.status_code}\n")

if __name__ == "__main__":
    testar_rotas()
    print("--- FIM DA EXECUÇÃO ---")