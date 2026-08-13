algoritmo "Enquanto"

var
   contador: inteiro
   numero: inteiro
   soma: inteiro

inicio
   contador <- 1
   enquanto contador <= 5 faca
      escreval("Contador: ", contador)
      contador <- contador + 1
   fimenquanto

   escreval("")
   escreval("Soma dos números de 1 a 10:")
   soma <- 0
   numero <- 1
   enquanto numero <= 10 faca
      soma <- soma + numero
      numero <- numero + 1
   fimenquanto
   escreval("Soma: ", soma)
fimalgoritmo
