# Projeto Final — Detecção e Análise Espaço-Temporal de Plumas

**Disciplina:** Modelagem Computacional — Profa. Dra. Raquel Lobosco  
**Instituição:** Universidade Federal de São Paulo (UNIFESP)  

[![Abrir no Google Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/5ocramK/ProjetoFinal_ModelagemComputacional/blob/main/notebooks/ProjetoFinal_Deteccao_Analise_Pluma_Colab.ipynb)

---

## 📌 Resumo e Objetivo

Este repositório apresenta um fluxo computacional reprodutível para **detectar, segmentar e caracterizar plumas em imagens e vídeos**, integrando visão computacional (**YOLO + SAM + Super-Resolução**), rastreamento temporal do centroide e dados meteorológicos georreferenciados do **Copernicus ERA5** (componentes do vento $u_{10}$ e $v_{10}$, temperatura a $2\text{ m}$, umidade relativa e precipitação).

O relatório completo com todas as métricas, tabelas e respostas detalhadas às **5 Perguntas de Pesquisa** do enunciado está em:
- 📄 **[`docs/RELATORIO_ANALISE_RESULTADOS.md`](docs/RELATORIO_ANALISE_RESULTADOS.md)**

---

## 📊 Principais Resultados Visuais

### 1. Detecção YOLO + Segmentação SAM no Conjunto de Teste Independente (Plumas Reais e Fotos Negativas de Nuvens)
![Painel YOLO + SAM no Teste Independente](results/figures/painel_teste_real_yolo_sam.png)

### 2. Análise Temporal do Vídeo Próprio (`videoVapor-VentoEra5.mp4`, SJC/SP) e Vetor de Vento Copernicus ERA5 (`2026-12-06T19:00:00Z`)
![Painel Análise Temporal e ERA5](results/figures/painel_analise_pluma_era5.png)

---

## 🔬 Síntese Quantitativa dos Experimentos

- **Dataset de imagens reais:** 36 fotos de plumas industriais/vapor coletadas via API do Wikimedia Commons (`data/metadata_plumas_wikimedia.csv`) + 2 fotos próprias de nuvens negativas (`data/raw/nuvens/`), anotadas no Roboflow e divididas em `train` (22 imgs / 42 caixas), `val` (6 imgs / 17 caixas) e `test` independente (3 plumas + 2 negativos de nuvens).
- **Vídeo próprio de validação:** `data/raw/videoVapor-VentoEra5.mp4` capturado na **Rua Cisne, Jardim Satélite, São José dos Campos – SP** (`lat = -23.2217`, `lon = -45.8906`, `2026-12-06 16:00 BRT` / `19:00 UTC`), com 18 quadros extraídos.
- **Detector YOLO (`yolov8n.pt`, `imgsz=640`, `batch=4`, `seed=42`):**
  - Convergência excelente em plumas diurnas de alto contraste (`pluma_031`: `conf = 0.4805`, máscara SAM de `932.602 px`, ocupando `42,5%` da imagem).
  - Limitações explicitadas sob baixa iluminação noturna (`pluma_024`/`pluma_025`), falsos positivos em superfícies urbanas claras nas fotos de teste negativas (`mAP@50 = 0.0178`, `Precision = 0.1632`, `Recall = 0.0833`) e *domain shift* / baixo contraste no vapor translúcido do vídeo próprio.
- **Super-Resolução 2x (`results/metrics/super_resolution_comparison.csv`):** Ganho discreto em confiança nas imagens de teste (`+0.0032` em média, elevando `pluma_025` de `0.1854` para `0.2033`), porém sem resolver baixo contraste real e podendo intensificar falsos positivos em bordas artificiais (`-0.0150` em média no vídeo próprio).
- **Copernicus ERA5 (`2026-12-06T19:00:00Z`, célula `-23.2337, -45.8491`):** Vento a 10 m de `2.10 m/s` soprando de `38°` (NE) para `218°` (SW) ($u_{10} = -1.293\text{ m/s}$, $v_{10} = -1.655\text{ m/s}$), temperatura `22.6 °C`, umidade `82.0%` e precipitação `0.0 mm`.

---

## 📂 Estrutura do Repositório

```text
ProjetoFinal_ModelagemComputacional/
├── ProjetoFinal_Enunciado.pdf                              # Enunciado oficial da disciplina
├── README.md                                               # Visão geral, resultados e reprodutibilidade
├── requirements.txt                                        # Dependências Python
├── docs/
│   └── RELATORIO_ANALISE_RESULTADOS.md                     # Respostas às 5 Perguntas de Pesquisa e análise de incertezas
├── notebooks/
│   └── ProjetoFinal_Deteccao_Analise_Pluma_Colab.ipynb     # Pipeline completo executável no Google Colab (GPU T4)
├── scripts/
│   ├── download_wikimedia_plumes.py                        # Coleta reprodutível das 36 imagens via API Wikimedia Commons
│   └── prepare_roboflow_dataset.py                         # Conversão COCO -> YOLO e inclusão dos negativos de nuvens
├── data/
│   ├── metadata_videos.csv                                 # Metadados geográficos e temporais (UTC) das mídias próprias
│   ├── metadata_plumas_wikimedia.csv                       # Fonte, licença, câmera, data e GPS das 36 plumas
│   ├── frames_manifest.csv                                 # Índice de quadros extraídos do vídeo com timestamps UTC
│   ├── sr_linked_manifest.csv                              # Vínculo entre imagens originais e versões Super-Resolução 2x
│   ├── era5/era5_hourly_extracted.csv                      # Série horária Copernicus ERA5 extraída para SJC/SP
│   ├── raw/                                                # Vídeo próprio (.mp4), fotos de nuvens e 36 fotos brutas de plumas
│   └── yolo_dataset/                                       # Dataset dividido em images/{train,val,test} e labels/{train,val,test}
└── results/
    ├── figures/                                            # Painéis gráficos finais (.png)
    ├── metrics/                                            # Configurações (seed/versões), métricas JSON e séries CSV
    ├── sam_masks/                                          # Máscaras SAM + caixas YOLO + centroides (teste real e vídeo)
    └── yolo_runs/
        ├── plume_detector_v1/                              # Peso treinado (weights/best.pt), curvas de perda e matriz de confusão
        └── test_predictions/                               # Predições visuais do YOLO no conjunto de teste independente
```

---

## ▶️ Como Reproduzir no Google Colab

1. Clique no selo **"Abrir no Google Colab"** no topo deste README.
2. Ative a GPU em `Ambiente de execução > Alterar o tipo de ambiente de execução > GPU T4`.
3. Clique em `Ambiente de execução > Executar tudo` — o notebook clona automaticamente este repositório com os dados brutos, treina o YOLO com `SEED = 42`, executa a segmentação SAM, avalia a Super-Resolução 2x, consulta o Copernicus ERA5 e gera todos os gráficos e métricas.
