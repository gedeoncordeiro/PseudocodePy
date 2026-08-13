algoritmo "Entrada e Saída"

var
   nome: caractere
   idade: inteiro
   maior: logico

inicio

   escreva("Digite seu nome: ")
   leia(nome)

   escreva("Digite sua idade: ")
   leia(idade)

   maior <- idade >= 18

   escreval("")
   escreval("Nome: ", nome)
   escreval("Idade: ", idade)

   se maior entao
      escreval("Maior de idade.")
   senao
      escreval("Menor de idade.")
   fimse

fimalgoritmo
