
import requests 

def iniciar_estacionamento(placa):
    ultima_placa_identificada = 'ABC4321'
    # placa = ler_placa()

    if placa != ultima_placa_identificada:
      salvar_placa(placa)
      ultima_placa_identificada = placa

def salvar_placa(placa):
  url = 'http://127.0.0.1:5000/empresas/1/clientes-estacionados'
  payload = { 'placa' : placa }
  response = requests.post(url, json=payload)

  if response.status_code == 200:
      data = response.json()
      print(data)
  else:
      print('Erro ao fazer a requisição:', response.status_code)

if __name__ == "__main__":
  iniciar_estacionamento('ABC1234')