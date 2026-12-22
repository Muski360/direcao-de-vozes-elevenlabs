---
name: direcao-de-vozes-elevenlabs
description: >-
  Escolha e dirija vozes pelo MCP ElevenLabs para narração, locução, dublagem, diálogo falado, elenco e sincronização de personagens em PT-BR ou outros idiomas. Use para tags de áudio e transições de interpretação com Gabriel como narrador fixo. Use também para “narre”, “dê voz”, “gere o áudio” e vídeos animados a partir de ideias ou roteiros, mesmo sem citar ElevenLabs. Integra Motor de Histórias e Animação 2,5D e 3D. Roteiro sem áudio fica no Motor.
---

# Direção de vozes com ElevenLabs

## 1. Comece na etapa que falta

Leia o [fluxo comum](references/fluxo.md) para pedidos combinados, episódios e retomadas. Para vídeo narrativo, leia também [Motor de Histórias](../motor-de-historias/SKILL.md) e [Animação](../animacao-25d-3d/SKILL.md). Use uma única produção. Passe da ideia à história, dirija a voz e finalize o vídeo no mesmo pedido. Não devolva apenas o roteiro se o usuário pediu o vídeo.

Em voz avulsa, use o texto recebido e entregue só o áudio e as marcações solicitadas. Se faltar o texto e houver pedido de criação, escreva-o com o Motor. Pedidos de elenco, auditoria, planejamento ou prévias não autorizam produção. Para vídeo mudo, pule o áudio falado. Preserve escolhas explícitas, arquivos fornecidos e tomadas aprovadas.

## 2. Escolha quem fala

- **Narrador.** Use Gabriel – Casual, escolhido pelo usuário. Leia [narrador.json](references/narrador.json) em todos os projetos. Use a mesma identidade, inclusive em pedidos avulsos. Ajuste intenção e ritmo à história. Uma exceção local não altera o padrão. Só mude o registro global por solicitação explícita de troca permanente. Se o ID ficar indisponível, reaproveite tomadas válidas e sinalize a troca antes de sintetizar com outra voz.
- **Personagens.** Para cada papel, identifique desejo, o que esconde, relação com o ouvinte e como reage sob pressão. Defina timbre, registro, ritmo, articulação e um hábito audível. Exemplo: alguém que simula coragem articula cada sílaba, mas encurta o fim das frases quando está com medo. Mantenha a identidade ao mudar de emoção. Diferencie vozes que contracenam em pelo menos dois traços perceptíveis, salvo semelhança intencional.
- **Continuidade.** Consulte o elenco da série antes da busca. Reutilize a associação estável de personagem, voz e modelo. Reuse o áudio final quando texto, intenção, montagem e direitos permitirem. Versione trocas. Não atribua a voz do narrador a todos os papéis por conveniência.

## 3. Faça a seleção pelo MCP

Use as ferramentas `creative_*` da ElevenLabs. Leia o esquema disponível nesta sessão. O guia do modelo e as ferramentas ativas prevalecem sobre exemplos antigos do plugin. Não exija chave de API quando o conector funcionar.

1. Consulte `creative_list_voices` com `languages: ["pt"]` para português. Para voz fixada, procure pelo nome e confira o ID exato ou use o ID dado pelo usuário. Para papel novo, combine `voice_category: "high_quality"` com `use_cases` como `characters_animation`, `conversational` ou `narrative_story`. Busque também por estilo, traços e experiência multilíngue. Paginar com o cursor e os mesmos filtros quando faltar opção. Amplie um filtro por vez. Um filtro de sotaque isolado pode excluir boas opções.
2. Priorize vozes multilíngues de estúdio com evidência de atuação no idioma de destino. Confira descrição, etiquetas e áudio. Compatibilidade do modelo com português não comprova dicção da voz. Não escolha pela primeira posição, popularidade, nome, país ou gênero. Trate dados ausentes como incertos.
3. Quando houver alternativas, ouça duas ou três prévias existentes por papel novo. Compare clareza e naturalidade em PT-BR, intenção, contraste e estabilidade. Descarte ruído, sotaque involuntário, sílabas engolidas e atuação incompatível. Registre em uma frase a evidência e o motivo da escolha. Se só puder ler metadados, deixe a escuta pendente e ofereça as prévias. Não declare uma avaliação que não fez.
4. Se faltar evidência relevante para uma voz nova, siga o [limite de teste](references/mcp.md). Não crie, clone ou salve vozes na conta como substituição automática. Se não houver opção adequada, relate a lacuna e avance no que independe dela.

## 4. Dirija, escute e entregue

Para geração com tags, mudanças de emoção ou adaptação de tom, siga [transições de interpretação](references/interpretacao.md). Evite por padrão `[whisper]`, `[whispers]`, `[voz fraca]` e equivalentes em qualquer idioma. Sustente projeção e clareza. Mude a intenção na palavra que motiva a virada. Só aceite exceção pedida explicitamente para a fala.

Leia [produção e custos](references/mcp.md) antes de qualquer chamada de síntese. Preserve o texto original. Dirija cada fala pela mudança que o personagem quer causar no outro. Escute em sequência e, se possível, sem imagem. Verifique se é possível reconhecer quem fala, o que sente e onde muda de intenção. Confira nomes, números, pausas, palavras cortadas e consistência de volume.

Para vídeo, aplique o [fluxo comum](references/fluxo.md) até a revisão do arquivo final. Para áudio isolado, entregue a tomada escolhida em arquivo reproduzível, identifique voz e modelo e informe gastos conhecidos, estimativas e limites de verificação separadamente. Não exponha chaves ou links assinados como referência permanente.
