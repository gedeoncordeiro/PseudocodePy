algoritmo "Matriz"

var
   matriz: vetor[1..3,1..3] de inteiro
   linha: inteiro
   coluna: inteiro

inicio
   escreval("Preenchendo a matriz 3x3 com linha * coluna:")
   para linha de 1 ate 3 faca
      para coluna de 1 ate 3 faca
         matriz[linha, coluna] <- linha * coluna
      fimpara
   fimpara

   escreval("")
   escreval("Conteúdo da matriz:")
   para linha de 1 ate 3 faca
      escreval(matriz[linha,1], "  ", matriz[linha,2], "  ", matriz[linha,3])
   fimpara

   escreval("")
   escreval("Elemento matriz[2,3] = ", matriz[2,3])
fimalgoritmo
