algoritmo "Escolha/Caso"

var
   opcao: inteiro

inicio
   escreval("=== MENU ===")
   escreval("1 - Cadastrar")
   escreval("2 - Consultar")
   escreval("3 - Sair")
   escreva("Escolha uma opção: ")
   leia(opcao)

   escolha opcao

      caso 1
         escreval("Você escolheu Cadastrar.")

      caso 2
         escreval("Você escolheu Consultar.")

      caso 3
         escreval("Até logo!")

      outrocaso
         escreval("Opção inválida.")

   fimescolha
fimalgoritmo
