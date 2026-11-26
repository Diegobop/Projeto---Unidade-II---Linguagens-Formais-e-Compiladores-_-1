# Definição formal da MiniLang

## 1. Alfabeto e tokens

**Alfabeto Σ** (ASCII): letras `a-z A-Z _`, dígitos `0-9`, símbolos `+ - * / ( ) { } ; = < > !`, espaço, tabulação, `\r`, `\n`. Qualquer outro caractere pertence a Σ' (fora da linguagem) e gera erro léxico `L001`.

Definições regulares auxiliares: `letra = [A-Za-z_]`, `digito = [0-9]`.

| Tipo do token | Padrão (expressão regular) | Exemplo |
|---|---|---|
| `INT` | `digito+` (não pode ser seguido de `letra`) | `42`, `0` |
| `ID` | `letra (letra \| digito)*` exceto reservadas | `x`, `soma_1` |
| `IF` `ELSE` `WHILE` `FOR` `PRINT` | `if`, `else`, `while`, `for`, `print` | `while` |
| `TRUE` `FALSE` | `true`, `false` | `true` |
| `MAIS` `MENOS` `MULT` `DIV` | `+` `-` `*` `/` | `+` |
| `MENOR` `MAIOR` `MENOR_IGUAL` `MAIOR_IGUAL` | `<` `>` `<=` `>=` | `<=` |
| `IGUAL` `DIFERENTE` `ATRIB` | `==` `!=` `=` | `==` |
| `LPAREN` `RPAREN` `LBRACE` `RBRACE` `PONTO_VIRGULA` | `(` `)` `{` `}` `;` | `;` |
| *(descartado)* comentário de linha | `//` `[^\n]*` | `// texto` |
| *(descartado)* comentário de bloco | `/*` … `*/` (extensão: necessária para o erro "comentário não fechado") | `/* texto */` |

Espaços em branco (`[ \t\r\n]+`) são ignorados. Palavras reservadas são reconhecidas pelo mesmo autômato de `ID` e reclassificadas por consulta a uma tabela (são um subconjunto de `L(ID)`).

## 2. Gramática EBNF

```ebnf
programa     = { comando } ;
comando      = atribuicao ";"
             | impressao
             | condicional
             | enquanto
             | para
             | bloco ;
atribuicao   = ID "=" expressao ;
impressao    = "print" "(" expressao ")" ";" ;
condicional  = "if" "(" expressao ")" bloco [ "else" bloco ] ;
enquanto     = "while" "(" expressao ")" bloco ;
para         = "for" "(" atribuicao ";" expressao ";" atribuicao ")" bloco ;
bloco        = "{" { comando } "}" ;

expressao    = relacional { ( "==" | "!=" ) relacional } ;
relacional   = soma { ( "<" | ">" | "<=" | ">=" ) soma } ;
soma         = termo { ( "+" | "-" ) termo } ;
termo        = unario { ( "*" | "/" ) unario } ;
unario       = "-" unario | fator ;
fator        = INT | "true" | "false" | ID | "(" expressao ")" ;
```

Observações de projeto: (i) `if`, `while` e `for` **exigem bloco entre chaves**, o que elimina a ambiguidade do *dangling else*; (ii) as três cláusulas do `for` são obrigatórias (sem cláusulas vazias); a inicialização e a atualização são **atribuições**, a condição é uma **expressão**; (iii) cada nível de expressão usa a repetição `{ op nivel }` da EBNF, que corresponde a associatividade à esquerda.

## 3. Precedência e associatividade

| Nível (maior → menor) | Operadores | Associatividade | Produção |
|---|---|---|---|
| 5 (maior) | `-` unário | à direita (`--x` = `-(-x)`) | `unario` |
| 4 | `*` `/` | à esquerda | `termo` |
| 3 | `+` `-` | à esquerda | `soma` |
| 2 | `<` `>` `<=` `>=` | à esquerda | `relacional` |
| 1 (menor) | `==` `!=` | à esquerda | `expressao` |

`=` (atribuição) não é operador de expressão: é um comando, portanto não há associatividade a definir. Exemplo: `10 - 4 - 3` = `(10 - 4) - 3` = 3; `1 + 2 * 3` = `1 + (2 * 3)` = 7. Comparações em cadeia como `1 < 2 < 3` são sintaticamente válidas (à esquerda) mas **semanticamente inválidas** (`bool < int`).

## 4. Cinco programas de exemplo

| # | Categoria | Válido? |
|---|---|---|
| 1 | Completo (while + for + if) | sim |
| 2 | Léxico | não |
| 3 | Sintático (expressão incompleta) | não |
| 4 | Sintático (laço `for` mal formado) | não |
| 5 | Semântico (condição de `while` não booleana) | não |

### Exemplo 1 — válido (`exemplos/programa_valido.ml`)
```
x = 10;
y = 2 * (x + 5);
while (x > 0) { print(x); x = x - 1; }
soma = 0;
for (i = 0; i < 5; i = i + 1) { soma = soma + i; }
if (soma > 20) { print(soma); } else { print(0); }
```
**Justificativa.** Todos os lexemas pertencem a algum padrão da tabela de tokens (nenhum caractere fora de Σ); a sequência deriva de `programa` (cada linha é um `comando`: `atribuicao ";"`, `enquanto`, `para`, `condicional`); semanticamente, toda variável é atribuída antes de ser lida (`x`, `soma`, `i`), as condições são booleanas (`x > 0`, `i < 5`, `soma > 20`), e não há divisão. Saída: `30`, `10…1`, `0`.

### Exemplo 2 — inválido léxico
```
x = 1 @ 2;
```
**Justificativa.** `@` ∉ Σ: não há transição a partir de `q0` com a classe `OUTRO`, e nenhum estado final foi visitado → `L001`. A violação ocorre antes de qualquer regra da gramática, pois o parser nem chega a receber o token. (Variantes léxicas: `1x` viola `INT` seguido de letra → `L002`; `/* aberto` termina em `q_combloco` → `L003`.)

### Exemplo 3 — inválido sintático (expressão)
```
x = (1 + ;
```
**Justificativa.** Os tokens são válidos. Após `+`, a produção `soma = termo { ("+"|"-") termo }` exige um `termo`, cujo FIRST é `{ "-", INT, true, false, ID, "(" }`; o token `;` não pertence a esse conjunto → `S002` (expressão esperada). Também faltaria `)` (violação de `fator = "(" expressao ")"`).

### Exemplo 4 — inválido sintático (laço mal formado)
```
for (i = 0; i < 10) { print(i); }
```
**Justificativa.** A produção `para = "for" "(" atribuicao ";" expressao ";" atribuicao ")" bloco` exige **dois** `;` e uma atribuição de atualização. Depois da condição `i < 10`, o parser encontra `)` quando esperava `;` → `S004` ("faltou ';' após a condição; a cláusula de atualização é obrigatória"). Viola a regra das três cláusulas obrigatórias.

### Exemplo 5 — inválido semântico
```
x = 5;
while (x) { x = x - 1; }
```
**Justificativa.** Léxica e sintaticamente correto (`enquanto = "while" "(" expressao ")" bloco`, e `x` é uma `expressao`). A gramática, porém, não distingue tipos; a restrição semântica "a condição de `while` deve ser booleana" é violada, pois `x` é `int` → `M004`. (Variantes semânticas: `print(y);` com `y` indefinida → `M001`; `1 / 0` → `M002`.)

## 5. Lexer

### 5.1 Tabela de tokens
Ver seção 1 (tipo, padrão e exemplo).

### 5.2 Autômato finito determinístico (tabela de transições)

Estado inicial: `q0`. Classes de entrada: `LETRA`, `DIGITO`, cada símbolo `+ - * / ( ) { } ; = < > !` (a própria classe), `NL` (`\n`), `ESPACO`, `OUTRO`; `ANY` é curinga (qualquer classe sem transição própria no estado). "(bloqueada)" significa que o autômato para. Transições não listadas levam ao erro (ou, se houver estado final já visitado, ao *retrocesso* da correspondência mais longa).

Estados finais e o token que reconhecem:

| Estado final | Token |
|---|---|
| `q_id` | ID |
| `q_int` | INT |
| `q_mais` | MAIS |
| `q_menos` | MENOS |
| `q_mult` | MULT |
| `q_div` | DIV |
| `q_lp` | LPAREN |
| `q_rp` | RPAREN |
| `q_lb` | LBRACE |
| `q_rb` | RBRACE |
| `q_pv` | PONTO_VIRGULA |
| `q_atrib` | ATRIB |
| `q_igual` | IGUAL |
| `q_dif` | DIFERENTE |
| `q_menor` | MENOR |
| `q_menor_ig` | MENOR_IGUAL |
| `q_maior` | MAIOR |
| `q_maior_ig` | MAIOR_IGUAL |
| `q_comlinha` | COMENTARIO (descartado) |
| `q_comfim` | COMENTARIO (descartado) |

Estados **não finais com tratamento de erro**: `q_numruim` (dígitos seguidos de letra → `L002`), `q_combloco`/`q_comstar` (fim do arquivo dentro de `/* */` → `L003`), `q_bang` (`!` sem `=` → `L001`).

| Estado | Classe de entrada | Próximo estado |
|---|---|---|
| `q0` | `LETRA` | `q_id` |
| `q_id` | `LETRA` | `q_id` |
| `q_id` | `DIGITO` | `q_id` |
| `q0` | `DIGITO` | `q_int` |
| `q_int` | `DIGITO` | `q_int` |
| `q_int` | `LETRA` | `q_numruim` |
| `q0` | `+` | `q_mais` |
| `q0` | `-` | `q_menos` |
| `q0` | `*` | `q_mult` |
| `q0` | `(` | `q_lp` |
| `q0` | `)` | `q_rp` |
| `q0` | `{` | `q_lb` |
| `q0` | `}` | `q_rb` |
| `q0` | `;` | `q_pv` |
| `q0` | `/` | `q_div` |
| `q_div` | `/` | `q_comlinha` |
| `q_div` | `*` | `q_combloco` |
| `q_comlinha` | `NL` | (bloqueada) |
| `q_comlinha` | `ANY` | `q_comlinha` |
| `q_combloco` | `*` | `q_comstar` |
| `q_combloco` | `ANY` | `q_combloco` |
| `q_comstar` | `*` | `q_comstar` |
| `q_comstar` | `/` | `q_comfim` |
| `q_comstar` | `ANY` | `q_combloco` |
| `q0` | `=` | `q_atrib` |
| `q_atrib` | `=` | `q_igual` |
| `q0` | `<` | `q_menor` |
| `q_menor` | `=` | `q_menor_ig` |
| `q0` | `>` | `q_maior` |
| `q_maior` | `=` | `q_maior_ig` |
| `q0` | `!` | `q_bang` |
| `q_bang` | `=` | `q_dif` |
