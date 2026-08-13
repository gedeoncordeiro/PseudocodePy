algoritmo "Repita"

var
   numero: inteiro
   tentativa: inteiro

inicio
   repita
      escreva("Digite um número positivo: ")
      leia(numero)
   ate numero > 0
   escreval("Você digitou: ", numero)

   escreval("")
   escreval("Tente acertar o número secreto (1 a 10):")
   tentativa <- 0
   repita
      escreva("Palpite: ")
      leia(numero)
      tentativa <- tentativa + 1
      se numero = 7 entao
         escreval("Acertou!")
      senao
         escreval("Errou, tente novamente.")
      fimse
   ate numero = 7
   escreval("Número de tentativas: ", tentativa)
fimalgoritmo
