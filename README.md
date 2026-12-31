# Planejador didático de mudanças de TI

CLI Python offline que recebe um registro JSON fictício, pontua fatores transparentes de risco, confere pré-requisitos e gera relatório. Projeto de portfólio pessoal de estudo, criado com apoio de IA; exemplos inventados. Não é ferramenta corporativa, projeto oficial, fluxo de aprovação nem autorização para executar mudanças. Não executa comandos, alterações, deploy ou ações em sistemas.

## Requisitos e execução

Python 3.9+ e somente biblioteca padrão:

```bash
python planejador_mudancas.py exemplo.json
python planejador_mudancas.py exemplo.json --json
python -m unittest discover -s tests -v
```

O exemplo propositalmente deixa `backup_validado` pendente; relatório deve apontar pendência e bloquear a recomendação.

## Campos de entrada

`change_id`, `title`, `planned_start`, `planned_end`, `impact` (`baixo`/`medio`/`alto`), `complexity` (1 a 3), `blast_radius` (`local`/`equipe`/`organizacao`), booleanos `rollback_documented`, `monitoring_ready`, `tested` e lista `prerequisites`. Cada pré-requisito tem `name` e booleano `done`. Instantes exigem ISO 8601 com fuso explícito; fim deve ser posterior ao início.

## Regras didáticas de risco

Pontuação aditiva, exposta por fator no relatório: impacto baixo/médio/alto = 1/2/3; complexidade = 1/2/3; abrangência local/equipe/organização = 1/2/3; retorno não documentado = +2; monitoramento não pronto = +1; teste não executado = +2. Total até 6 = baixo, 7–10 = médio, acima de 10 = alto. Valores e cortes são convenções educativas deste exemplo, não padrão de mercado.

Pré-requisitos obrigatórios: `responsavel`, `aprovacao`, `plano_de_teste`, `plano_de_retorno`, `backup_validado`, cada qual marcado `done: true`. Qualquer pendência bloqueia a recomendação; sem pendências, risco alto pede revisão adicional; risco baixo/médio fica apenas apto à avaliação humana, não autorizado.

## Limites

Não substitui processo de gestão de mudanças, análise de impacto, política interna, CAB, avaliação técnica, janela aprovada, plano de rollback real nem julgamento humano. Não valida evidências, dependências, conflito de agenda, criticidade real, compliance ou segurança dos dados. Conteúdo é educacional, limitado ao JSON informado e não realiza nenhuma mudança.
