# Document Validation Lab

[English](README.md) · [Código em Python](validator.py) · [Testes](test_validator.py) · [Portfólio](https://mayalajesus.github.io/)

Uma nota fiscal informa **R$ 1.250,00** e o modelo extrai **R$ 125,00**. Os dois valores parecem plausíveis. O fluxo pode salvar o registro?

Este exemplo compara a extração com o texto de origem. Quando encontra uma divergência, encaminha o registro para revisão humana e indica o motivo. Tudo roda localmente com quatro notas fictícias e a biblioteca padrão do Python.

## Como testar

Use Python 3.10 ou superior na raiz do repositório.

```sh
python validator.py examples.json
python -m unittest -v
```

| [Exemplo](examples.json) | Evidência | Rota | Motivo |
| --- | --- | --- | --- |
| 1 | Referência, moeda e valor conferem | `continue` | Todas as verificações passaram |
| 2 | O valor extraído é dez vezes menor | `review` | `amount_mismatch` |
| 3 | Duas linhas indicam o total | `review` | `ambiguous_total` |
| 4 | O texto de origem não tem total | `review` | `missing_total` |

No segundo registro, troque `amount_cents` de `12500` para `125000`. Execute o primeiro comando de novo. Só a linha 2 deve mudar. Restaure o exemplo antes de rodar os testes de regressão.

## Como o fluxo decide

```mermaid
flowchart LR
  A[Texto de origem] --> C{Validar campos}
  B[Extração proposta] --> C
  C -->|Campos conferem| D[Seguir no fluxo]
  C -->|Problema encontrado| E[Revisão humana]
```

- **Evidência.** O texto precisa ter uma única linha de referência e uma de total. Subtotais são ignorados. Campos duplicados exigem revisão, mesmo quando os valores coincidem.
- **Valores.** O código usa centavos inteiros. O exemplo aceita BRL, EUR e USD com ponto decimal, duas casas e sem separador de milhar.
- **Revisão.** A saída contém o número da linha, a rota e os códigos de motivo. O sistema que chamou o validador mantém os documentos de origem.

## Limites

Esta demonstração independente usa dados sintéticos e ilustra a validação após OCR ou extração por IA. Ela funciona sem rede e sem modelo, com código criado para o exemplo e sem dados de clientes.

Quando os campos conferem, ainda existe a possibilidade de o OCR e o modelo repetirem o mesmo erro. Para medir a precisão em produção, seria preciso comparar os resultados com documentos revisados de forma independente.

[Conheça o caso do Document Pipeline](https://mayalajesus.github.io/projects/document-pipeline/)
