# Planta GLP — P&ID Virtual com 4 Tanques

Simulador educacional de instrumentação e P&ID de GLP em Python/Tkinter: diagrama clicável com 4 tanques interligados, 8 válvulas virtuais e compressor virtual. Valores e alarmes são fictícios, somente para treinamento.

## Como rodar

```bash
python3 planta_glp_4_tanques.py
```

Precisa de ambiente com tela (Tkinter). Clique nas válvulas do diagrama para abrir/fechar.

## Correções nesta versão

- **4 válvulas fantasmas:** a lista de estados mostrava as válvulas V-109 a V-112 como "FECHADA" para sempre — elas não existem no diagrama e não tinham como ser clicadas. Agora só existem as 8 válvulas reais (V-101 a V-108)
- **O compressor não fazia nada:** ligar o compressor não mudava nenhum valor. Agora, com o compressor ligado e a válvula do ramal (V-108) aberta, a pressão dos tanques sobe aos poucos, como o diagrama sugere
- "Compressor ligado" aparecia na lista de **alarmes**; agora ele tem linha própria de estado

## Estrutura

- `planta_glp_4_tanques.py` — programa completo (classe `App`)
