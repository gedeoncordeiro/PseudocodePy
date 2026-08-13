algoritmo "Condicional"

var
   idade: inteiro
   nota: real

inicio
   escreva("Digite sua idade: ")
   leia(idade)

   se idade >= 18 entao
      escreval("Maior de idade.")
   senao
      escreval("Menor de idade.")
   fimse

   escreval("")
   escreval("Classificação por faixa etária:")
   se idade < 12 entao
      escreval("Criança.")
   senao
      se idade < 18 entao
         escreval("Adolescente.")
      senao
         escreval("Adulto.")
      fimse
   fimse

   escreval("")
   escreva("Digite uma nota (0 a 10): ")
   leia(nota)

   se nota >= 7 entao
      escreval("Aprovado.")
   senao
      se nota >= 5 entao
         escreval("Recuperação.")
      senao
         escreval("Reprovado.")
      fimse
   fimse
fimalgoritmo
