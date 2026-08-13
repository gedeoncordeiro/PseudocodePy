algoritmo "Funções"

funcao somar(a, b: inteiro): inteiro
inicio
   retorne a + b
fimfuncao

funcao fatorial(n: inteiro): inteiro
var
   i: inteiro
   resultado: inteiro
inicio
   resultado <- 1
   para i de 2 ate n faca
      resultado <- resultado * i
   fimpara
   retorne resultado
fimfuncao

procedimento saudacao(nome: caractere)
inicio
   escreval("Olá, ", nome, "!")
fimprocedimento

inicio
   saudacao("Mundo")

   escreval("Soma de 3 e 4: ", somar(3, 4))
   escreval("Fatorial de 5: ", fatorial(5))
   escreval("Fatorial de 7: ", fatorial(7))
fimalgoritmo
