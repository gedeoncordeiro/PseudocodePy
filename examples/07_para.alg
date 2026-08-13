algoritmo "Para"

var
   i: inteiro
   soma: inteiro

inicio
   escreval("Contagem crescente (1 a 5):")
   para i de 1 ate 5 faca
      escreval("Número: ", i)
   fimpara

   escreval("")
   escreval("Contagem decrescente (10 a 2, passo -2):")
   para i de 10 ate 2 passo -2 faca
      escreval("Descendo: ", i)
   fimpara

   soma <- 0
   para i de 1 ate 100 faca
      soma <- soma + i
   fimpara
   escreval("")
   escreval("Soma de 1 a 100: ", soma)
fimalgoritmo
