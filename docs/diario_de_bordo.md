# Diário de Bordo: Uso de IA no Desenvolvimento do Compilador MiniLang

**Disciplina:** Linguagens Formais e Compiladores (Unidade II)
**Projeto:** MiniLang, compilador-interpretador (lexer → parser → AST → interpretador)
**Ferramenta de apoio:** Claude (Anthropic), via chat, como copiloto de desenvolvimento
**Objetivo deste diário:** registrar, trecho por trecho, os prompts enviados à IA, as respostas obtidas e as decisões do grupo (aceito, reescrito ou descartado), com o conceito teórico envolvido em cada correção.

> Os trechos de código citados nas respostas são os que estão no repositório (`src/`, `tests/`, `docs/`). As versões "ingênuas" aparecem apenas nas entradas de correção, para mostrar o que foi rejeitado.

---

## Sumário

| # | Trecho | Arquivo(s) | Decisão |
|---|---|---|---|
| 1 | Definição formal da linguagem | `docs/gramatica.md` | aceito com ajustes |
| 2 | Hierarquia de erros | `src/erros.py` | aceito |
| 3 | Lexer como AFD dirigido por tabela | `src/lexer.py` | aceito (base) |
| 4 | **Correção: `1x` virando dois tokens (`q_numruim`, `L002`)** | `src/lexer.py` | **reescrito** |
| 5 | Correção: comentário não fechado (`L003`) e `!` isolado (`L001`) | `src/lexer.py` | reescrito |
| 6 | Parser descendente recursivo LL(1) | `src/parser.py` | aceito |
| 7 | Correção: associatividade da subtração | `src/parser.py` | reescrito |
| 8 | Laço `for` com três cláusulas obrigatórias (`S004`) | `src/parser.py` | aceito com ajustes |
| 9 | Nós da AST e formatador | `src/ast_nodes.py` | aceito |
| 10 | Interpretador e tabela de símbolos | `src/interpreter.py` | aceito (base) |
| 11 | Correção: booleano tratado como inteiro e divisão | `src/interpreter.py` | reescrito |
| 12 | Proteção contra laço infinito (`M006`) | `src/interpreter.py` | aceito |
| 13 | Testes e linha de comando | `tests/`, `src/interpreter.py` | aceito |
| 14 | Reflexão final | | |

---

## Entrada 1: Produção do Diario de Bordo

**Prompt do estudante:**

>Registre os prompts(pode resumir o prompt) deste chat e respostas, ao final passarei o projeto completo e me retorne o diario_de_bordo.md.

## Entrada 2: Definição formal da linguagem

**Arquivo:** `docs/gramatica.md`

**Prompt do estudante:**

> Vamos criar uma linguagem didática chamada MiniLang. Ela precisa ter inteiros e booleanos, variáveis, `print`, aritmética com precedência, comparações, `if/else`, blocos, `while` e `for`, além de comentários. Escreva a definição formal: alfabeto, tabela de tokens com expressões regulares, gramática em EBNF e tabela de precedência e associatividade. A gramática precisa servir para um parser descendente recursivo.

**Resposta da IA:**

> Proponho o alfabeto Σ com letras `a-z A-Z _`, dígitos, os símbolos `+ - * / ( ) { } ; = < > !` e espaços. Qualquer caractere fora de Σ vira erro léxico.
>
> Tokens (trecho):
>
> | Tipo | Padrão | Exemplo |
> |---|---|---|
> | `INT` | `digito+` | `42` |
> | `ID` | `letra (letra \| digito)*` exceto reservadas | `soma_1` |
> | `IF` `ELSE` `WHILE` `FOR` `PRINT` `TRUE` `FALSE` | palavras literais | `while` |
> | `IGUAL` `DIFERENTE` `ATRIB` | `==` `!=` `=` | `==` |
>
> Gramática EBNF, um nível por precedência e sem recursão à esquerda:
>
> ```ebnf
> programa     = { comando } ;
> comando      = atribuicao ";" | impressao | condicional | enquanto | para | bloco ;
> atribuicao   = ID "=" expressao ;
> impressao    = "print" "(" expressao ")" ";" ;
> condicional  = "if" "(" expressao ")" bloco [ "else" bloco ] ;
> enquanto     = "while" "(" expressao ")" bloco ;
> para         = "for" "(" atribuicao ";" expressao ";" atribuicao ")" bloco ;
> bloco        = "{" { comando } "}" ;
> expressao    = relacional { ( "==" | "!=" ) relacional } ;
> relacional   = soma { ( "<" | ">" | "<=" | ">=" ) soma } ;
> soma         = termo { ( "+" | "-" ) termo } ;
> termo        = unario { ( "*" | "/" ) unario } ;
> unario       = "-" unario | fator ;
> fator        = INT | "true" | "false" | ID | "(" expressao ")" ;
> ```
>
> Exigir bloco com chaves depois de `if`, `while` e `for` elimina a ambiguidade do *dangling else*. A repetição `{ op nivel }` corresponde a associatividade à esquerda.

**Decisão do grupo:** aceito com ajustes. Ajustamos a tabela de tokens para dizer explicitamente que **`INT` não pode ser seguido de letra** (isso foi decisivo na Entrada 4), deixamos as três cláusulas do `for` obrigatórias e incluímos o comentário de bloco `/* */` como extensão, porque o enunciado pede um teste de "comentário não fechado". Também escrevemos os cinco programas de exemplo com a justificativa de cada erro.

---

## Entrada 3: Hierarquia de erros

**Arquivo:** `src/erros.py`

**Prompt do estudante:**

> Quero que todas as fases reportem erros no mesmo formato: código, categoria, linha, coluna e mensagem, por exemplo `[L002] Erro léxico (linha 1, coluna 5): ...`. Como organizo as classes de erro?

**Resposta da IA:**

> Crie uma exceção base e uma subclasse por fase. A categoria fica como atributo de classe e a mensagem formatada é montada no construtor:
>
> ```python
> class MiniLangError(Exception):
>     categoria = "erro"
>
>     def __init__(self, codigo, mensagem, linha, coluna):
>         self.codigo = codigo
>         self.mensagem = mensagem
>         self.linha = linha
>         self.coluna = coluna
>         super().__init__(
>             f"[{codigo}] Erro {self.categoria} (linha {linha}, coluna {coluna}): {mensagem}"
>         )
>
> class ErroLexico(MiniLangError):
>     categoria = "léxico"
>
> class ErroSintatico(MiniLangError):
>     categoria = "sintático"
>
> class ErroSemantico(MiniLangError):
>     categoria = "semântico"
> ```
>
> Use prefixos por fase no código: `L` (léxico), `S` (sintático) e `M` (semântico).

**Decisão do grupo:** aceito. Os testes passaram a verificar a tupla `(codigo, linha, coluna)` de cada erro.

---

## Entrada 4: Lexer como AFD dirigido por tabela

**Arquivo:** `src/lexer.py`

**Prompt do estudante:**

> Agora o lexer. O professor quer ver a relação entre expressão regular, autômato e código, então quero um AFD dirigido por tabela: um dicionário `(estado, classe de caractere) -> próximo estado`, estados com nomes como `q0`, `q_id`, `q_int`, e a regra da correspondência mais longa (maximal munch). Cada token deve guardar tipo, lexema, linha e coluna.

**Resposta da IA:**

> Primeiro, uma função que mapeia cada caractere para uma classe de entrada do AFD. Isso reduz o alfabeto da tabela:
>
> ```python
> SIMBOLOS_UNITARIOS = "+-*/(){};=<>!"
> LETRAS = set(string.ascii_letters + "_")
> DIGITOS = set(string.digits)
>
> def classe(c):
>     if c in SIMBOLOS_UNITARIOS:
>         return c
>     if c in LETRAS:
>         return "LETRA"
>     if c in DIGITOS:
>         return "DIGITO"
>     if c == "\n":
>         return "NL"
>     if c in " \t\r":
>         return "ESPACO"
>     return "OUTRO"
> ```
>
> Depois, a tabela de transições, os estados finais rotulados com o token e a tabela de palavras reservadas (que são reconhecidas pelo mesmo caminho de `ID`):
>
> ```python
> TRANSICOES = {
>     ("q0", "LETRA"): "q_id",
>     ("q_id", "LETRA"): "q_id", ("q_id", "DIGITO"): "q_id",
>     ("q0", "DIGITO"): "q_int",
>     ("q_int", "DIGITO"): "q_int",
>     ("q0", "+"): "q_mais", ("q0", "-"): "q_menos", ("q0", "*"): "q_mult",
>     # ... parênteses, chaves, ';'
>     ("q0", "="): "q_atrib", ("q_atrib", "="): "q_igual",
>     ("q0", "<"): "q_menor", ("q_menor", "="): "q_menor_ig",
>     ("q0", ">"): "q_maior", ("q_maior", "="): "q_maior_ig",
>     ("q0", "!"): "q_bang", ("q_bang", "="): "q_dif",
> }
>
> FINAIS = {
>     "q_id": "ID", "q_int": "INT",
>     "q_mais": "MAIS", "q_menos": "MENOS", "q_mult": "MULT", "q_div": "DIV",
>     # ...
>     "q_atrib": "ATRIB", "q_igual": "IGUAL", "q_dif": "DIFERENTE",
> }
> ```
>
> O laço principal parte de `q0`, segue transições enquanto existirem e memoriza em `ultimo` o último estado final visitado. Quando o autômato trava, emite o token desse estado final e recomeça logo depois do lexema (é o maximal munch: `==` vence `=`, `whiled` vence `while`):
>
> ```python
>             estado, j, ultimo = "q0", i, None
>             while j < n:
>                 prox = proximo_estado(estado, classe(src[j]))
>                 if prox is None:
>                     break
>                 estado, j = prox, j + 1
>                 if estado in FINAIS:
>                     ultimo = (estado, j)
>
>             est, fim = ultimo
>             lexema = src[i:fim]
>             tipo = FINAIS[est]
>             if tipo == "ID":
>                 tipo = RESERVADAS.get(lexema, "ID")
> ```

**Decisão do grupo:** aceito como base. A estrutura (classes de caractere, `TRANSICOES`, `FINAIS`, `proximo_estado`, `Token`) ficou no código final. Porém, ao rodar os casos inválidos da `docs/gramatica.md`, encontramos os problemas das Entradas 4 e 5.

---

## Entrada 5: Correção do número malformado `1x` (`q_numruim` / `L002`)

**Arquivo:** `src/lexer.py` · **Teste:** `tests/invalidos/test_lexer_invalido.py`

### 5.1 Detecção do problema

**Prompt do estudante:**

> Testei o lexer com `x = 1x;` e ele não deu erro léxico. Saiu isto:
>
> ```
> Token(ID, 'x', 1:1)
> Token(ATRIB, '=', 1:3)
> Token(INT, '1', 1:5)
> Token(ID, 'x', 1:6)
> Token(PONTO_VIRGULA, ';', 1:7)
> Token(EOF, '', 1:8)
> ```
>
> O erro só apareceu no parser: `[S001] Erro sintático (linha 1, coluna 6): esperado ';' ao final da atribuição, encontrado 'x'`. Mas na nossa `gramatica.md` o `INT` é `digito+` e **não pode ser seguido de letra**. O lexer não deveria rejeitar `1x`?

**Resposta da IA:**

> O comportamento vem da tabela: o estado `q_int` só tem transição com `DIGITO`. Ao ler o `x`, não há transição, o autômato para e faz o retrocesso para o último estado final visitado, que é `q_int` com o lexema `1`. Na rodada seguinte, o `x` parte de `q0` e vira `ID`.
>
> Isso é o maximal munch "com retrocesso" funcionando como foi escrito: o maior prefixo que forma um token válido é `1`. Muitas linguagens fazem isso e deixam o parser reclamar.
>
> Mas a especificação da MiniLang diz que `INT` não pode ser seguido de letra. Ou seja, `1x` é um **lexema malformado**, e o lexer atual está dividindo uma sequência lexicalmente inválida em dois tokens aparentemente válidos. O resultado é um erro menos preciso, na fase errada (sintática, `S001`) e apontando para a coluna do `x`, não para o início do número.

### 5.2 Pedido de correção

**Prompt do estudante:**

> Quero corrigir no próprio autômato: quando estiver em `q_int` e aparecer uma letra, ir para um estado de erro `q_numruim`, que gera o erro léxico `L002` (número malformado) com o lexema inteiro na mensagem e a posição do início do número. Como fica a transição e por que isso continua sendo um AFD com maximal munch?

**Resposta da IA:**

> Acrescente uma única transição na tabela:
>
> ```python
>     # inteiros (e numero malformado: 1x)
>     ("q0", "DIGITO"): "q_int",
>     ("q_int", "DIGITO"): "q_int",
>     ("q_int", "LETRA"): "q_numruim",
> ```
>
> `q_numruim` **não** entra em `FINAIS`, então nunca vira token. No laço de varredura, assim que o autômato entra nesse estado, o lexer consome o resto dos caracteres alfanuméricos só para montar a mensagem e levanta `L002` com a linha e a coluna do início do lexema:
>
> ```python
>                 estado, j = prox, j + 1
>                 if estado == "q_numruim":
>                     k = j
>                     while k < n and classe(src[k]) in ("LETRA", "DIGITO"):
>                         k += 1
>                     raise ErroLexico(
>                         "L002",
>                         f"número malformado '{src[i:k]}': dígitos seguidos de letra",
>                         linha, col)
> ```
>
> **Trecho da tabela antes e depois:**
>
> | Estado | `DIGITO` | `LETRA` | outro |
> |---|---|---|---|
> | `q_int` (antes) | `q_int` | *sem transição → retrocede e emite `INT`* | emite `INT` |
> | `q_int` (depois) | `q_int` | **`q_numruim` → `L002`** | emite `INT` |
>
> **Por que continua sendo um AFD:** para cada par (estado, classe) existe no máximo uma transição. Só preenchemos uma célula que antes estava vazia; nenhuma transição ficou ambígua.
>
> **Por que continua sendo maximal munch:** o autômato segue lendo enquanto há transição. Como agora existe a transição `q_int --LETRA--> q_numruim`, o maior lexema lido passa a ser `1x` inteiro, e não `1`. Como o estado alcançado não é final, o resultado é um erro léxico, em vez de um retrocesso para `INT(1)`.
>
> **Ligação com a teoria:** a ER `INT = [0-9]+` sozinha aceita `1` como prefixo de `1x`. A regra "não pode ser seguido de letra" é um *lookahead negativo*, algo como `[0-9]+(?![A-Za-z_0-9])`, que a ER pura e o retrocesso não expressam. No AFD, esse lookahead vira um estado de erro explícito.

### 5.3 Verificação

**Prompt do estudante:**

> Apliquei a correção. Que testes coloco para garantir que o `1x` fica rejeitado e que não quebrei os casos válidos?

**Resposta da IA:**

> Teste os dois lados da fronteira. No arquivo de inválidos, verifique código, linha e coluna do início do lexema:
>
> ```python
> @pytest.mark.parametrize("fonte,codigo,linha,coluna", [
>     # ...
>     ("x = 1x;", "L002", 1, 5),
>     ("2abc", "L002", 1, 1),
>     # ...
> ])
> def test_erros_lexicos(fonte, codigo, linha, coluna):
>     with pytest.raises(ErroLexico) as e:
>         tokenizar(fonte)
>     assert (e.value.codigo, e.value.linha, e.value.coluna) == (codigo, linha, coluna)
>
>
> def test_numero_malformado_nao_vira_dois_tokens():
>     # Armadilha classica: sem o estado q_numruim, 'maximal munch com retrocesso'
>     # aceitaria INT(1) seguido de ID(x). A MiniLang deve REJEITAR.
>     with pytest.raises(ErroLexico) as e:
>         tokenizar("1x")
>     assert "1x" in e.value.mensagem
> ```
>
> E confirme que continuam válidos: `x1` (letra seguida de dígito é `ID`), `1 x` (o espaço separa os tokens) e `1+x`.

**Resultado obtido pelo grupo:** com `x = 1x;`, a saída passou a ser:

```
[L002] Erro léxico (linha 1, coluna 5): número malformado '1x': dígitos seguidos de letra
```

O teste `test_numero_malformado_nao_vira_dois_tokens` falha na versão ingênua e passa na corrigida. A transição `q_int + LETRA → q_numruim` também foi registrada na tabela do AFD em `docs/gramatica.md` e na seção "Análise léxica" do relatório.

### 5.4 Conceitos teóricos envolvidos

- **Autômato finito determinístico:** o lexer é um AFD tabelado (`TRANSICOES`). A correção foi uma nova transição e um novo estado não final (`q_numruim`), sem introduzir não determinismo.
- **Reconhecimento de tokens:** cada token corresponde a um estado final em `FINAIS`; `q_numruim` é deliberadamente não final e produz erro.
- **Maximal munch (correspondência mais longa):** o lexer consome o maior lexema possível. Com a nova transição, o maior lexema passa a ser `1x`, e não `1`.

### 5.5 Lição aprendida

A primeira versão sugerida pela IA seguia um padrão comum e correto para muitas linguagens, mas **não para a MiniLang**. A falha só apareceu porque testamos o lexer contra a especificação formal, com entradas inválidas. A correção impede que uma sequência lexicalmente inválida seja dividida em tokens aparentemente válidos e produza um erro menos preciso no parser. Isso mostra a importância de verificar o código sugerido pela IA com base na especificação formal da linguagem.

---

## Entrada 6: Comentário não fechado (`L003`) e `!` isolado (`L001`)

**Arquivo:** `src/lexer.py`

**Prompt do estudante:**

> Depois do `1x`, testamos `/* abc` (comentário que nunca fecha). O lexer emitiu `DIV` e depois tokens soltos para `*` e `abc`. E também precisamos tratar o `!` sozinho, já que só existe `!=`. Como corrigir isso no AFD?

**Resposta da IA:**

> É o mesmo tipo de armadilha da Entrada 4. Em `/* abc`, o último estado final visitado foi `q_div` (o `/`). Ao chegar ao fim do arquivo dentro do comentário, a lógica de retrocesso volta para `q_div` e emite `DIV`. A correção é verificar, **antes** do retrocesso, se a varredura terminou em um estado de comentário aberto:
>
> ```python
> COMENTARIO_ABERTO = {"q_combloco", "q_comstar"}  # nao finais: faltou fechar */
>
>             if estado in COMENTARIO_ABERTO:  # chegou ao EOF dentro de /* ... */
>                 raise ErroLexico("L003", "comentário de bloco '/*' não fechado", linha, col)
> ```
>
> As transições dos comentários usam o curinga `ANY`, resolvido em `proximo_estado`:
>
> ```python
>     ("q_div", "/"): "q_comlinha",
>     ("q_div", "*"): "q_combloco",
>     ("q_comlinha", "NL"): None, ("q_comlinha", "ANY"): "q_comlinha",
>     ("q_combloco", "*"): "q_comstar", ("q_combloco", "ANY"): "q_combloco",
>     ("q_comstar", "*"): "q_comstar", ("q_comstar", "/"): "q_comfim",
>     ("q_comstar", "ANY"): "q_combloco",
> ```
>
> Para o `!`, o estado `q_bang` não é final. Se nenhum estado final foi visitado, o lexer gera `L001`, com uma dica quando o caractere é `!`:
>
> ```python
>             if ultimo is None:
>                 dica = " (você quis dizer '!='?)" if src[i] == "!" else ""
>                 raise ErroLexico("L001", f"caractere inválido {src[i]!r}{dica}", linha, col)
> ```

**Decisão do grupo:** reescrito conforme a sugestão. Conceito: a correspondência mais longa só vale para estados finais; um estado não final alcançado no fim da entrada indica um prefixo de token incompleto, ou seja, erro léxico. Teste: `test_comentario_bloco_nao_fechado_nao_vira_divisao`.

---

## Entrada 7: Parser descendente recursivo LL(1)

**Arquivo:** `src/parser.py`

**Prompt do estudante:**

> Com a gramática da `gramatica.md`, gere um parser descendente recursivo preditivo (LL(1)), com uma função por não terminal, que construa a AST diretamente. As mensagens de erro precisam dizer o que era esperado e o que foi encontrado, com linha e coluna.

**Resposta da IA:**

> A escolha de produção em `comando` depende só do token atual, porque os conjuntos FIRST são disjuntos: `{ID}`, `{print}`, `{if}`, `{while}`, `{for}`, `{"{"}`. Utilidades:
>
> ```python
>     def esperar(self, tipo, contexto=""):
>         if self.atual.tipo != tipo:
>             extra = f" {contexto}" if contexto else ""
>             self.erro("S001", f"esperado {DESCRICAO[tipo]}{extra}, encontrado {desc(self.atual)}")
>         return self.avancar()
>
>     def comando(self):
>         t = self.atual.tipo
>         if t == "ID":
>             a = self.atribuicao()
>             self.esperar("PONTO_VIRGULA", "ao final da atribuição")
>             return a
>         if t == "PRINT":
>             return self.impressao()
>         # ... IF, WHILE, FOR, LBRACE
>         self.erro("S003", f"comando esperado, encontrado {desc(self.atual)}")
> ```
>
> Em `fator`, se o token não está em FIRST(fator), gere `S002` (expressão esperada). Em `bloco`, gere `S005` quando faltar `{` depois de `if/while/for` e `S006` quando o arquivo terminar com um bloco aberto.

**Decisão do grupo:** aceito. Conferimos FIRST/FOLLOW à mão e decidimos usar **fail-fast** (para no primeiro erro) em vez de recuperação em modo pânico, para evitar erros em cascata confusos. Códigos finais: `S001` token esperado, `S002` expressão esperada, `S003` comando esperado ou `}` sobrando, `S004` `for` mal formado, `S005` bloco obrigatório, `S006` bloco não fechado.

---

## Entrada 8: Correção da associatividade da subtração

**Arquivo:** `src/parser.py` · **Testes:** `test_associatividade_esquerda_subtracao/divisao`

**Prompt do estudante:**

> O programa `print(10 - 4 - 3);` imprimiu `9`, mas o certo é `3`. A função `soma` que você sugeriu primeiro foi esta:
>
> ```python
> def soma(self):
>     e = self.termo()
>     if self.atual.tipo in ("MAIS", "MENOS"):
>         op = self.avancar()
>         return BinOp(op.lexema, e, self.soma())
>     return e
> ```
>
> O que está errado?

**Resposta da IA:**

> Essa versão evita a recursão à esquerda, mas é **recursiva à direita**: `10 - 4 - 3` vira `10 - (4 - 3)`. A gramática diz `soma = termo { ("+" | "-") termo }`, ou seja, repetição, que deve ser montada como uma dobra à esquerda. Uma função genérica serve para todos os níveis:
>
> ```python
>     def _binario(self, proximo_nivel, ops):
>         esq = proximo_nivel()
>         while self.atual.tipo in ops:           # { op nivel }  => associatividade a esquerda
>             op = self.avancar()
>             dir_ = proximo_nivel()
>             esq = BinOp(op.lexema, esq, dir_, linha=op.linha, coluna=op.coluna)
>         return esq
>
>     def soma(self):
>         return self._binario(self.termo, ("MAIS", "MENOS"))
> ```

**Decisão do grupo:** reescrito. Conceito: eliminar a recursão à esquerda com a repetição EBNF e construir a árvore com dobra à esquerda preserva a associatividade. O `-` unário continua recursivo à direita (`--x = -(-x)`), como manda a tabela de precedência.

---

## Entrada 9: Laço `for` com três cláusulas obrigatórias (`S004`)

**Arquivo:** `src/parser.py` · **Exemplo:** `exemplos/programa_invalido.ml`

**Prompt do estudante:**

> No `for`, as três cláusulas são obrigatórias: inicialização (atribuição), condição (expressão) e atualização (atribuição). Para `for (i = 0; i < 10) { ... }`, o parser hoje dá um `S001` genérico. Quero um erro específico `S004` que explique o que faltou.

**Resposta da IA:**

> Trate o `for` passo a passo e verifique cada separador com mensagens próprias:
>
> ```python
>     def para(self):
>         tok = self.esperar("FOR")
>         self.esperar("LPAREN", "após 'for'")
>         init = self._clausula_atrib("inicialização")
>         if self.atual.tipo != "PONTO_VIRGULA":
>             self.erro("S004", "'for' exige 3 cláusulas separadas por ';': "
>                               f"faltou ';' após a inicialização, encontrado {desc(self.atual)}")
>         self.avancar()
>         if self.atual.tipo == "PONTO_VIRGULA":
>             self.erro("S004", "cláusula de condição vazia no 'for' (não permitido nesta versão)")
>         cond = self.expressao()
>         if self.atual.tipo != "PONTO_VIRGULA":
>             self.erro("S004", "'for' exige 3 cláusulas: faltou ';' após a condição "
>                               f"(a cláusula de atualização é obrigatória), encontrado {desc(self.atual)}")
>         self.avancar()
>         upd = self._clausula_atrib("atualização")
>         self.esperar("RPAREN", "ao final das cláusulas do for")
>         return For(init, cond, upd, self.bloco("for"), linha=tok.linha, coluna=tok.coluna)
> ```
>
> Em `_clausula_atrib`, olhe um token à frente: se não for `ID` seguido de `ATRIB`, a cláusula está vazia ou inválida.

**Decisão do grupo:** aceito com ajustes nas mensagens. O `exemplos/programa_invalido.ml` passou a produzir `[S004] ... faltou ';' após a condição (a cláusula de atualização é obrigatória)`.

---

## Entrada 10: Nós da AST e formatador

**Arquivo:** `src/ast_nodes.py`

**Prompt do estudante:**

> Defina os nós da AST com `dataclass`. Quero comparar árvores nos testes sem me preocupar com linha e coluna, e quero uma função que imprima a árvore indentada para o relatório.

**Resposta da IA:**

> Coloque `linha` e `coluna` em uma classe base, fora da comparação, e como argumentos somente nomeados para não atrapalhar a ordem dos campos das subclasses:
>
> ```python
> @dataclass
> class Node:
>     linha: int = field(default=0, compare=False, kw_only=True)
>     coluna: int = field(default=0, compare=False, kw_only=True)
>
> @dataclass
> class For(Node):
>     inicializacao: Atribuicao
>     condicao: Node
>     atualizacao: Atribuicao
>     corpo: Bloco
>
> @dataclass
> class BinOp(Node):
>     op: str          # + - * / < > <= >= == !=
>     esq: Node
>     dir: Node
> ```
>
> A função `formatar_ast` percorre os campos com `dataclasses.fields`, imprime os escalares entre parênteses e desce nos filhos com indentação.

**Decisão do grupo:** aceito. As árvores do `while` e do `for` no relatório foram geradas com `formatar_ast`.

---

## Entrada 11: Interpretador e tabela de símbolos

**Arquivo:** `src/interpreter.py`

**Prompt do estudante:**

> Agora o interpretador que percorre a AST. Regras semânticas: variável precisa ser atribuída antes de ser lida (`M001`), o tipo de uma variável fica fixo na primeira atribuição (`M005`), operadores aritméticos e relacionais só aceitam inteiros (`M003`) e as condições de `if/while/for` precisam ser booleanas (`M004`). Escopo único.

**Resposta da IA:**

> Tabela de símbolos como dicionário `nome -> (tipo, valor)`:
>
> ```python
> class TabelaSimbolos:
>     def __init__(self):
>         self._tab = {}
>
>     def inserir(self, nome, valor, no):
>         t = tipo_de(valor)
>         if nome in self._tab and self._tab[nome][0] != t:
>             raise ErroSemantico("M005", ...)
>         self._tab[nome] = (t, valor)
>
>     def buscar(self, nome, no):
>         if nome not in self._tab:
>             raise ErroSemantico("M001", f"variável '{nome}' não definida", no.linha, no.coluna)
>         return self._tab[nome][1]
> ```
>
> O `Interpretador` despacha por nome de classe (`exec_Programa`, `exec_If`, `exec_While`, `exec_For`...), e as condições passam por um verificador comum:
>
> ```python
>     def _condicao(self, expr, comando):
>         v = self.avaliar(expr)
>         if tipo_de(v) != "bool":
>             raise ErroSemantico("M004", f"a condição do '{comando}' deve ser booleana, "
>                                         f"mas é {tipo_de(v)}", expr.linha, expr.coluna)
>         return v
> ```
>
> O `for` executa a inicialização e depois funciona como um `while`: condição, corpo, atualização.

**Decisão do grupo:** aceito como base. A primeira versão de `tipo_de`, porém, tinha o problema da Entrada 11.

---

## Entrada 12: Correção do booleano tratado como inteiro e da divisão

**Arquivo:** `src/interpreter.py` · **Testes:** `test_erros_semanticos[M003/M004]`, `print(-7 / 2)`

**Prompt do estudante:**

> `print(1 + true);` imprimiu `2` e `while (1) { ... }` foi aceito, mas deviam dar `M003` e `M004`. E `print(-7 / 2);` imprimiu `-4`, quando a nossa semântica diz que a divisão trunca em direção a zero (`-3`). A checagem de tipo que você sugeriu era `isinstance(v, int)`.

**Resposta da IA:**

> Em Python, `bool` é subclasse de `int`, então `isinstance(True, int)` é verdadeiro e a checagem aceita booleanos como inteiros. Teste `bool` primeiro:
>
> ```python
> def tipo_de(v):
>     return "bool" if isinstance(v, bool) else "int"   # bool e subclasse de int em Python!
> ```
>
> Sobre a divisão: o operador `//` do Python arredonda para baixo (`-7 // 2 == -4`). Para truncar em direção a zero, divida os módulos e ajuste o sinal, e verifique a divisão por zero (`M002`):
>
> ```python
>         if op == "/":
>             if b == 0:
>                 raise ErroSemantico("M002", "divisão por zero", no.linha, no.coluna)
>             q = abs(a) // abs(b)                      # truncamento em direcao a zero
>             return q if (a >= 0) == (b >= 0) else -q
> ```

**Decisão do grupo:** reescrito. Conceito: a semântica da MiniLang separa `int` e `bool`, mas a linguagem hospedeira não impõe essa separação, então ela precisa ser implementada explicitamente. O mesmo vale para a regra de arredondamento da divisão.

---

## Entrada 13: Proteção contra laço infinito (`M006`)

**Arquivo:** `src/interpreter.py` · **Teste:** `tests/invalidos/test_laco_infinito.py`

**Prompt do estudante:**

> Um teste com `while (true) { }` travou a suíte inteira. Como evito isso sem mudar a linguagem?

**Resposta da IA:**

> Conte as iterações de cada execução de laço e pare com um erro quando passar de um limite configurável:
>
> ```python
> LIMITE_PADRAO = 100_000  # iteracoes por execucao de laco
>
>     def _guarda(self, contador, no, nome):
>         if contador > self.max_iteracoes:
>             raise ErroSemantico("M006", f"limite de {self.max_iteracoes} iterações excedido "
>                                         f"no '{nome}' (possível laço infinito)", no.linha, no.coluna)
> ```
>
> Nos testes, passe um limite pequeno com `executar_fonte(fonte, max_iteracoes=1000)` e cubra a borda: exatamente 1000 iterações é permitido, 1001 dispara `M006`.

**Decisão do grupo:** aceito. Deixamos claro no relatório que isso é uma proteção de execução, não uma decisão da parada (que é indecidível em geral).

---

## Entrada 14: Testes e linha de comando

**Arquivos:** `tests/validos/`, `tests/invalidos/`, `src/interpreter.py` (`main`), `pytest.ini`

**Prompt do estudante:**

> Organize a suíte de testes separando válidos e inválidos por fase, com casos de borda dos laços. E crie o ponto de entrada `python -m src.interpreter arquivo.ml`, que imprime o erro no formato padrão e sai com código 1.

**Resposta da IA:**

> Estrutura:
>
> ```
> tests/validos/    test_lexer_valido.py, test_parser_valido.py, test_ast.py,
>                   test_interpreter_valido.py, test_lacos.py
> tests/invalidos/  test_lexer_invalido.py, test_parser_invalido.py,
>                   test_interpreter_invalido.py, test_laco_infinito.py
> ```
>
> Use `pytest.mark.parametrize` com tabelas `(fonte, codigo, linha, coluna)` nos inválidos. Na linha de comando:
>
> ```python
> def main(argv=None):
>     argv = sys.argv[1:] if argv is None else argv
>     if len(argv) != 1:
>         print("uso: python -m src.interpreter <arquivo.ml>", file=sys.stderr)
>         return 2
>     with open(argv[0], encoding="utf-8") as f:
>         fonte = f.read()
>     try:
>         executar_fonte(fonte, escrever=print)
>     except MiniLangError as e:
>         print(e, file=sys.stderr)
>         return 1
>     return 0
> ```

**Decisão do grupo:** aceito, com os resultados esperados conferidos à mão contra a gramática. A suíte final tem **155 casos, todos passando** (`pytest`). Cada correção das Entradas 4, 5, 7 e 11 tem um teste que falharia na versão ingênua.

---

## Entrada 15: Reflexão final sobre o uso da IA

| Etapa | Utilidade da IA | Correção humana necessária |
|---|---|---|
| Boilerplate (AST, erros, CLI) | Alta | Baixa: revisão de nomes e campos |
| Casos de teste | Alta | Conferir os resultados esperados contra a gramática |
| Parser | Alta para a estrutura | Associatividade (Entrada 7) e mensagens do `for` (Entrada 8) |
| Lexer / AFD | Média: bom ponto de partida | `1x` → `q_numruim`/`L002` (Entrada 4) e `/*` não fechado (Entrada 5) |
| Semântica | Média | `bool` × `int` e divisão (Entrada 11) |

**Conclusão:** a IA foi mais útil nas partes mecânicas e bem especificadas. Ela errou onde a correção depende de propriedades formais que o código não expressa sozinho: estados de erro e lookahead no AFD, associatividade e a distinção de tipos que o Python não impõe. Em todos os casos, o erro só foi encontrado porque havia uma especificação formal para comparar e testes de borda. O caso do `1x` resume bem a lição: o código parecia correto e até seguia uma interpretação legítima do maximal munch, mas violava a especificação da MiniLang.
