# Um pedido, uma produção

Use esta referência a partir de qualquer uma das três skills. A skill de entrada coordena. Leia os SKILL.md pertinentes uma vez e execute uma etapa por vez no mesmo trabalho. Não reinicie o fluxo ao encontrar um link de volta. Não peça ao usuário que chame a próxima skill.

| Pedido | Execução |
| --- | --- |
| Ideia para vídeo narrativo falado | Motor → Direção de vozes → Animação → revisão e vídeo |
| Roteiro ou áudio aprovado para vídeo | Preserve o aprovado. Complete somente dados ausentes, dirija as falas pendentes e anime |
| História com áudio, sem vídeo | Motor → Direção de vozes. Pare na entrega do áudio |
| Só história, só voz ou só seleção | Execute apenas a especialidade e o escopo pedidos |
| Obra muda | Motor quando necessário → Animação sem síntese |

Respeite planejamento, auditoria em cópia e restrições explícitas. Para produção falada, use uma pasta própria. Se precisar do inicializador de Animação, execute-o em pasta nova **antes** de preencher o projeto. Remova da montagem as referências do exemplo Oficina. Nunca use a pasta instalada como pasta de produção.

## 1. História

Leia [Motor de Histórias](../../motor-de-historias/SKILL.md). Reaproveite texto, intenção, elenco e IDs existentes. Faça a auditoria de roteiro. Em trabalho combinado, use `producao.json` como registro compartilhado da montagem, salvo se já houver registro equivalente que possa ser convertido. Exemplo mínimo de uma fala **antes** do elenco:

```json
{
  "alvo": 8,
  "cenas": [{"id":"C01","inicio":0,"fim":8}],
  "elenco": {"NARRADOR":{"perfil":"Conversado, curioso e com projeção estável"}},
  "falas": [
    {"id":"F01","cena":"C01","papel":"NARRADOR","at":0.4,
     "texto":"Às três da manhã, João trancou a porta. Então… quem girou a chave por dentro?",
     "intencao":"Começa como relato e deixa a dúvida aparecer só na pergunta"}
  ]
}
```

Cada cena cobre um intervalo contínuo do vídeo em segundos. Inclua silêncios. Cada fala conserva o ID no roteiro, áudio e plano. `at` é a entrada absoluta. Guarde a indicação de pausa separada do texto. No começo, os tempos são estimativas. Recalcule depois de ouvir as tomadas.

## 2. Direção de vozes

Leia [Direção de vozes](../SKILL.md). Para série, recupere a ficha de elenco do projeto anterior antes de procurar novas vozes. Mantenha o mesmo ID de cada papel. Sem acesso à ficha anterior, sinalize a lacuna se a continuidade depender dela.

1. Complete cada entrada do elenco com `voice_id`, `model_id` e `evidencia` da seleção. Para NARRADOR copie os dados de [narrador.json](narrador.json). Uma troca explicitamente autorizada é registrada em `excecao_autorizada`. Para material externo sem ID do provedor use uma referência local estável e modelo `externo` apenas no projeto. Nunca passe esse valor ao conector. Narração externa já fixada pelo usuário é uma exceção local. Se dois papéis partilharem voz intencionalmente, explique em `compartilhamento`.
2. Para fala visível, inclua `actor` na fala com o ID do rig, igual ao papel ou ao campo `actor` do elenco. Para pensamento ou personagem fora de quadro, omita o ator e indique `fora_de_quadro: true`. NARRADOR é sempre fora de quadro. Um personagem que narra em cena usa o próprio papel quando o roteiro exigir.
3. Aplique [transições de interpretação](interpretacao.md) quando houver mudança de atitude. Guarde o texto limpo em `texto` e a direção com tags em `prompt`. Execute a verificação de elenco. Para pedidos autorizados, siga [produção e custos](mcp.md). Registre testes e execuções no mesmo arquivo, preservando o histórico. Só marque uma tomada como aprovada depois de ouvi-la, comparar a fala e atender qualquer aprovação exigida pelo usuário. Registre quem aprovou. Um piloto ou prévia de catálogo não entra automaticamente no vídeo.
4. Em cada fala inclua `tomada` com `id`, `file` relativo à produção, `aprovada` booleano, `voice_id`, `model_id`, `texto` e `intencao` da versão efetivamente gravada. Se a fala tiver `prompt`, preserve o mesmo campo na tomada. Preserve essa cópia ao alterar o roteiro para detectar divergências. Use `in` e `out` para recortes em segundos do arquivo fonte. Em `words` guarde apenas palavras do recorte como `{"text":"João","start":1.20,"end":1.56}`, nos mesmos segundos do arquivo. Não copie tempos ilustrativos.
5. Marque `exige_palavras: true` na raiz se o trabalho exigir legendas automáticas ou marcas por palavra. Sem tempos confiáveis, mantenha a pendência ou use revisão e alinhamento manual. Só use `atravessa_corte: true` para uma fala que continua intencionalmente na cena seguinte.

## 3. Vídeo e entrega

Leia [Animação](../../animacao-25d-3d/SKILL.md) e [revisão](../../animacao-25d-3d/references/revisao.md). Preencha `project.json` com os planos autorais. Cada plano inclui `cena` referindo o ID do Motor. Divida um plano que atravesse o limite entre cenas em trechos contíguos para a validação. Ligue gestos e câmera à fala por `beats[].word` como `F01.0` para a primeira palavra de F01, ou use `at` absoluto. O verificador substitui o mapa de palavras na cópia derivada. Preserve outras marcas por tempo absoluto. Use `controls` na raiz da produção para ajustes manuais de boca compatíveis com voice.py.

Execute os comandos **em cada etapa correspondente**, na pasta da produção, com Python 3.10+, NumPy e FFmpeg para vídeo. Resolva a pasta instalada se estiver em outro local.

```powershell
$fluxo = "$HOME/.codex/skills/direcao-de-vozes-elevenlabs/scripts/fluxo.py"
python -X utf8 $fluxo historia producao.json
python -X utf8 $fluxo elenco producao.json
python -X utf8 $fluxo video producao.json
```

- **historia** chama o verificador temporal do Motor e verifica a ligação de cada fala ao papel e à cena.
- **elenco** exige identidade, modelo e evidência. Bloqueia troca do narrador sem exceção documentada. Não prova qualidade auditiva nem autorização de gasto.
- **video** roda as etapas anteriores e ainda mede o áudio decodificado, verifica cada tomada, calcula tempos absolutos, chama os scripts project.py e voice.py da Animação e atualiza seis arquivos derivados. Reserve esses nomes. Não edite essas saídas manualmente.
- Use `project.voz.json` e `timetable.voz.json` como direção sincronizada. Conecte `dialogo.json` aos controles do rig, `dialogo.wav` à mixagem e `dialogo.srt` às legendas revisadas. `cues.json` permite reconstruir a trilha. Música e efeitos seguem separados. Sem palavras, a boca é aproximada por volume e a legenda pode estar incompleta. **Ainda é preciso animar, renderizar, revisar e entregar o vídeo.**
- Se o comando falhar, não publique derivados anteriores. Corrija a causa e repita a partir da etapa afetada. Em retomada, verifique texto, intenção, tomada, mídias e registros de custo antes de gerar. Se faltar autorização, avance no bloqueio visual. Ao trocar voz ou corte, recalcule os tempos e revise a junção, o áudio final e as duas orientações quando pedidas. Entregue apenas os itens solicitados.
