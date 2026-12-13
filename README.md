# Forever Tiers

No ar em **https://forevertiers.github.io**.

Tier list de specs e pré-BiS do **World of Warcraft: Forever**, em português e inglês.
Site estático (HTML, CSS e JS puros), pronto para o GitHub Pages.

## Estrutura

```
index.html            página única (rotas por hash: #/ e #/spec/<id>)
assets/css/style.css  design system
assets/js/specs.js    classes, specs, tiers e textos "por que esse tier" (PT/EN)
assets/js/i18n.js     textos da interface (PT/EN)
assets/js/app.js      renderização, filtros, efeitos 3D, tooltips
data/bis.json         pré-BiS por spec (slot → itens com rank e fonte)
data/items.json       nome (EN/PT), qualidade e ícone de cada item
```

## Fontes dos dados

- **Tier lists:** tier lists PvE do Wowhead para o Forever (DPS, Tanque e Curador).
- **Pré-BiS:** guias de BiS da Fase 1 do Wowhead, um por spec.
- **Itens e tooltips:** banco de dados do Forever no Wowhead (`dataEnv=classicplus`), extraído do cliente oficial.
  Os links apontam para `wowhead.com/forever/item=ID`; o script `tooltips.js` do Wowhead mostra o tooltip.

A Blizzard não publica tier list nem BiS. Ela tem uma API oficial de itens (Battle.net Game Data API),
mas exige chave OAuth secreta, então não dá para usar direto num site estático.

## Idioma

O idioma é detectado pelo navegador (`pt*` → português, qualquer outro → inglês).
O botão PT/EN troca o idioma e guarda a escolha no `localStorage`.

## Rodar localmente

```
python -m http.server 5173
```

Depois abra http://localhost:5173. Abrir o `index.html` direto pelo arquivo não funciona,
porque o navegador bloqueia o `fetch` dos JSON.

## Publicar no GitHub Pages

1. Crie um repositório no GitHub e envie o conteúdo desta pasta para a branch `main`.
2. No repositório: **Settings → Pages → Source: GitHub Actions**. O workflow `Deploy site` publica a cada push e depois de cada atualização dos números.
3. O site sai em `https://<seu-usuário>.github.io/<repositório>/`. Este repositório se chama `forevertiers.github.io` dentro da organização `forevertiers`, então o site fica na raiz: https://forevertiers.github.io.

O arquivo `.nojekyll` faz o GitHub servir os arquivos como estão.

## Atualizar tiers e BiS

- Tier de uma spec: troque o campo `tier` em `assets/js/specs.js`.
- Pré-BiS: `python tools/bis/build_bis.py SPEC [SPEC ...]` lê de novo o guia de BiS do Wowhead de cada spec e atualiza
  `data/bis.json` (os 5 primeiros itens de cada slot, com rank e fonte), os itens novos em `data/items.json` e a data em
  `tools/guides/synced.json`. Use `--check` antes para ver o que muda. Um item que já estava mantém a fonte salva.
  Nomes de facção não vêm do Wowhead por script: se o script pedir, adicione em `tools/bis/names.json`.
- Talentos: `python tools/talents/refresh.py [classe/spec ...]` lê os guias "Talent Builds" do Wowhead para
  `tools/talents/wowhead_raw.txt`; depois rode `tools/talents/build_guides.py AAAA-MM-DD`. O push dispara a Action
  de sims de novo, porque os sims usam esses talentos (confira os índices `wh` em `tools/sims/builds.py`).
- Quando sair o BiS de raide da Fase 2, a aba "BiS de raide" já está pronta na página da spec.

## Prioridade de atributos

Vem dos guias "Stat Priority" do Wowhead Forever
(`/forever/guide/classes/<classe>/<spec>/stat-priority-pve-<dps|tank|healer>`).

1. `python tools/stats/refresh.py [SPEC ...]` lê as listas do guia, em inglês como o Wowhead escreve, para
   `tools/stats/wowhead_stats.json` (`speculative: true` quando o guia diz que a lista ainda é especulativa).
2. Rode `python tools/stats/build_stats.py AAAA-MM-DD`. Ele traduz para português e gera `data/stats.json`.
   Se aparecer uma frase nova que ele não sabe traduzir, o script para e mostra qual é: adicione-a à lista `PT` do script.

A prioridade aparece embaixo da árvore de talentos, em uma linha, e acompanha a build escolhida.
Nos tanques com listas defensiva/equilibrada/ofensiva, `BY_BUILD` no script diz qual lista vai com cada build do guia de talentos.

## Encantamentos e consumíveis

Vêm dos guias "Enchants & Consumables" do Wowhead Forever
(`/forever/guide/classes/<classe>/<spec>/enchants-consumables-pve-<dps|tank|healer>`), só as tabelas de nível 60.

1. `python tools/enchants/refresh.py [SPEC ...]` lê as tabelas do guia ([tools/enchants/parse.py](tools/enchants/parse.py))
   para `tools/enchants/wowhead_enchants.json`: para cada spec, linhas `[grupo, rótulo, melhores, alternativas]`,
   com os itens/feitiços como `["i"|"s", id]`.
2. Rode `python tools/enchants/build_enchants.py AAAA-MM-DD`. Ele traduz os rótulos, busca nomes (EN e PT) e ícones nos
   tooltips do Wowhead (salvos em `data/spells.json`) e gera `data/enchants.json`. Se aparecer um rótulo novo sem tradução,
   o script para e mostra qual é: adicione-o ao dicionário `PT`.

Nos tanques, os encantamentos "Defensivo"/"Ofensivo" seguem a build escolhida nos talentos, igual à prioridade de atributos.

## Aviso de guias atualizados

Uma vez por dia, a Action [check-guides.yml](.github/workflows/check-guides.yml) roda
[tools/guides/check.py](tools/guides/check.py). Ele compara a data de edição (`dateModified`) de cada guia do Wowhead
que o site usa com a data em que copiamos os dados:

- prioridade de atributos, encantamentos e talentos: o campo `updated` de cada spec em `data/*.json`;
- pré-BiS: [tools/guides/synced.json](tools/guides/synced.json), gravado por `tools/bis/build_bis.py`;
- tier lists: `tier` no mesmo arquivo (atualize à mão depois de revisar as tier lists).

Se algum guia mudou:

1. [tools/guides/update.py](tools/guides/update.py) relê os guias editados com os scripts de cada seção (atributos,
   encantamentos, talentos, pré-BiS) e a Action abre o pull request "Dados novos dos guias do Wowhead" no branch
   `auto/guias` (nas execuções seguintes ela só atualiza o mesmo pull request). Confira em **Files changed** e clique em
   **Merge**: o site publica sozinho.
2. Ela abre a issue "Guias do Wowhead atualizados" com a lista e o link do pull request. Quando aparece um guia novo na
   lista, ela comenta na issue. Depois do merge, tudo volta a ficar em dia e ela fecha a issue.

Ficam na issue, para uma pessoa: as tier lists (mudar uma spec de tier é decisão sua) e qualquer seção que o script não
conseguiu refazer (o guia mudou de formato, ou apareceu uma frase sem tradução: o erro aparece na issue).

Para a Action abrir o pull request, marque **Allow GitHub Actions to create and approve pull requests** em
Settings → Actions → General. Sem isso, ela deixa os dados prontos no branch e põe na issue um link para abrir o pull
request com um clique.

Todos os scripts que leem o Wowhead usam [tools/guides/wowhead.py](tools/guides/wowhead.py). Para testar sem rede, aponte
`WOWHEAD_CACHE` para uma pasta com as páginas salvas (veja o próprio arquivo).

## Números (DPS, HPS, dano recebido)

Os números vêm do [WoWSims Forever](https://github.com/wowsims/forever) (licença MIT), o simulador open source da comunidade.
O script [tools/sims/run.py](tools/sims/run.py) roda cada build de [tools/sims/builds.py](tools/sims/builds.py) no mesmo
cenário de raide (buffs de raide completos, os mesmos para todas as specs; 1 alvo nível 63; 3 min; 25.000 lutas) e grava
`data/sims.json`. Os nomes e ícones das habilidades vêm dos tooltips do Wowhead e ficam em `data/spells.json`.

- DPS: dano por segundo.
- Healers: cura por segundo somando escudos (absorção). Hoje o simulador só tem rotação de cura para o Priest (em teste).
- Tanques: dano recebido por segundo (menos é melhor), mais ameaça, autocura e chance de morrer.
- Builds experimentais (`exp`) aparecem na linha EXP da tier list.

### PvP (consenso)

Ninguém mede PvP com números no Forever: o simulador e o Warcraft Logs só cobrem PvE, e não há arena. O modo **PvP**
da tier list junta as tier lists de PvP de sites de fãs em `data/pvp.json` (a letra de cada site, a data e a fonte) e
mostra a média (S = 4, A = 3, B = 2, C = 1, D/F = 0). Cortes: S ≥ 3,3, A ≥ 2,75, B ≥ 2, C ≥ 1,4. "Divergente" marca as
specs em que um site está 3 letras ou mais longe de outro. Specs com menos de 3 fontes ficam sem média.
A atualização é manual: quando um site mudar a lista, troque a letra e a data em `data/pvp.json`.

### Talentos

[tools/sims/talents.py](tools/sims/talents.py) monta `data/talents.json` com as árvores do Forever (posição, pontos
máximos e pré-requisitos, dos arquivos de árvore do WoWSims) e o nome PT/EN e ícone de cada talento (tooltips do
Wowhead).

A página de cada spec mostra as builds dos guias de talentos do Wowhead para o Forever, com um seletor **PvE / PvP**
(no PvE, separadas em raide e masmorra). Os números são simulados com os talentos dessas builds de PvE: cada build em
[tools/sims/builds.py](tools/sims/builds.py) aponta para a build do guia correspondente (`wh`), e a página marca essa
build com um frasco. Uma build sem correspondente no guia (o Caçador Sobrevivência à distância) mantém os talentos do
preset do WoWSims e aparece à parte, como "Simulador".

As builds do Wowhead ficam em `data/talent-builds.json`, gerado por
[tools/talents/build_guides.py](tools/talents/build_guides.py) a partir de `tools/talents/wowhead_raw.txt`. O Wowhead
bloqueia leitura automática, então a atualização é manual: abra a página `talent-builds-pve-<função>` de cada spec num
navegador e copie o código de cada build **já convertido** (o link `talent-calc/<classe>/vgakgd…` que a página mostra,
não o `[talent=…]` do texto, que pode estar num formato antigo com outra ordem de talentos). Cada linha do arquivo é
`página|título|aba|código|data`. O script confere cada código contra as árvores e recusa os que não fecham.

### Atualização automática

O workflow [.github/workflows/update-sims.yml](.github/workflows/update-sims.yml) checa a cada 6 horas se saiu versão nova
do simulador (ele lança versão a cada patch e hotfix). Se saiu, roda todas as builds, atualiza as árvores de talentos, faz commit de `data/sims.json` e `data/talents.json` e o
GitHub Pages publica o site de novo. Para rodar na hora: aba **Actions** → **Update sim numbers** → **Run workflow**.
Se alguma build falhar (por exemplo, o simulador renomeou um preset), ela mantém o número anterior marcado como `stale`
e o workflow fica vermelho para avisar.

Rodar localmente (com o `wowsimcli` baixado dos releases e a pasta `ui/specs` da mesma versão):

```
python tools/sims/run.py --cli caminho/wowsimcli --specs caminho/wowsims/ui/specs --version v1.0.36
```

## Specs sem simulação

Resto Druid, Resto Shaman e Holy Paladin aparecem como "sem sim", porque no WoWSims Forever elas são só planejador de
equipamento, sem nenhuma cura implementada. O Shaman Tank não existe no simulador. A cada versão nova do WoWSims, a Action
de sims roda [tools/sims/watch.py](tools/sims/watch.py) e abre uma issue ("WoWSims agora simula …" ou "WoWSims tem uma
spec nova: …") quando uma delas passar a ser simulada. Aí é só adicionar a build em `tools/sims/builds.py`.

## Copyright

© 2026 Forever Tiers. Todos os direitos reservados: veja [LICENSE](LICENSE). World of Warcraft, WoW Forever, logos, ícones
e nomes de itens são © Blizzard Entertainment. Este é um site de fãs, sem vínculo com a Blizzard.
