# Declaração de uso de IA generativa (Portaria CNPq nº 2.664/2026)

**Projeto:** MiniLang — Compilador-Interpretador · Linguagens Formais e Compiladores · Turma GP0029V NO07A
**Integrantes:** 

## Uso de IA: SIM

**(i) Ferramenta e modelo:** 
- **ChatGPT (GPT-6.2):**
- **Claude (Sonnet 5.5):**
- **Claude (Opus 5.5):**

**(ii) Etapas e (iii) finalidade específica em cada etapa:**

| Etapa | Finalidade do uso da IA |
|---|---|
| Definição da linguagem (gramática, precedência) | Geração de rascunho da EBNF, da tabela de precedência e dos exemplos; revisado e ajustado pelo grupo |
| Lexer (`src/lexer.py`) | Geração de implementação do AFD dirigido por tabela e da tabela de transições; revisão contra as ER dos tokens |
| Parser (`src/parser.py`) | Geração da estrutura descendente recursiva e das mensagens de erro de laço |
| AST (`src/ast_nodes.py`) | Geração das classes e do formatador de árvore |
| Interpretador (`src/interpreter.py`) | Geração da tabela de símbolos e das regras de execução; correção de tipos (bool × int) e da divisão |
| Testes (`tests/`) | Geração de casos válidos, inválidos e de borda (incluindo laços e laço infinito) |
| Documentação (`docs/`, README) | Rascunho de justificativas formais, catálogo de erros e relatório; revisão pelo grupo |

Todo código, gramática e artefato gerado por IA foi revisado, testado (`pytest`) e explicado pelos integrantes. O uso está registrado em `docs/diario_de_bordo.md` e analisado em `docs/relatorio.pdf`. Esta declaração não substitui o diário, o relatório nem a defesa oral individual.
