algoritmo "Vetor"

var
   numeros: vetor[1..5] de inteiro
   i: inteiro
   soma: inteiro

inicio
   numeros[1] <- 10
   numeros[2] <- 20
   numeros[3] <- 30
   numeros[4] <- 40
   numeros[5] <- 50

   escreval("Elementos do vetor:")
   para i de 1 ate 5 faca
      escreval("numeros[", i, "] = ", numeros[i])
   fimpara

   soma <- 0
   para i de 1 ate 5 faca
      soma <- soma + numeros[i]
   fimpara
   escreval("")
   escreval("Soma dos elementos: ", soma)
fimalgoritmo
