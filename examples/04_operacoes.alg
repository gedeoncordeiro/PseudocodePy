algoritmo "Operações"

var
   a: inteiro
   b: inteiro
   soma: inteiro
   diferenca: inteiro
   produto: inteiro
   quociente: real
   resto: inteiro

inicio
   a <- 10
   b <- 3

   soma <- a + b
   diferenca <- a - b
   produto <- a * b
   quociente <- a / b
   resto <- a % b

   escreval("a = ", a, "  b = ", b)
   escreval("Soma: ", soma)
   escreval("Diferença: ", diferenca)
   escreval("Produto: ", produto)
   escreval("Quociente (divisão real): ", quociente)
   escreval("Resto (módulo): ", resto)
fimalgoritmo
