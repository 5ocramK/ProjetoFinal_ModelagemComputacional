# Projeto Final — Detecção e Análise Espaço-Temporal de Plumas

**Disciplina:** Modelagem Computacional — Profa. Dra. Raquel Lobosco  
**Instituição:** Universidade Federal de São Paulo (UNIFESP)  

---

## 📌 Resumo e Objetivo

Este repositório implementa um fluxo computacional completo e reprodutível para **detectar, segmentar e caracterizar plumas em vídeos e sequências de imagens**, acompanhando sua evolução geométrica e espaço-temporal e integrando as observações visuais com variáveis meteorológicas georreferenciadas do **Copernicus ERA5** (componentes do vento $u$ e $v$, temperatura do ar, umidade e precipitação).

O projeto foi estruturado para execução direta no **Google Colab** (com suporte a GPU) e documenta explicitamente as incertezas associadas à resolução espacial/temporal das imagens, à projeção 2D da câmera sem calibração métrica e à diferença de escala frente à grade meteorológica do ERA5.

---

## 🚀 Executar no Google Colab

Todo o pipeline (pré-processamento, Super-Resolução, treinamento e inferência do detector YOLO, segmentação assistida por SAM, rastreamento temporal do centroide e integração com o ERA5) está consolidado no notebook principal:

- 📓 **[`notebooks/ProjetoFinal_Deteccao_Analise_Pluma_Colab.ipynb`](notebooks/ProjetoFinal_Deteccao_Analise_Pluma_Colab.ipynb)**

### Como rodar passo a passo após coletar seus vídeos/imagens:
1. Abra o arquivo `notebooks/ProjetoFinal_Deteccao_Analise_Pluma_Colab.ipynb` no **Google Colab** (`Arquivo > Fazer upload de notebook` ou diretamente via link do GitHub no Colab).
2. Ative a GPU em `Ambiente de execução > Alterar o tipo de ambiente de execução > GPU T4`.
3. Na **Seção 1** do notebook, preencha o dicionário `VIDEO_METADATA` com os dados reais da sua gravação:
   - Nome do arquivo de vídeo (`filename`), data e horário local + horário convertido para **UTC** (`capture_datetime_utc`);
   - Coordenadas geográficas (`latitude`, `longitude`), incerteza em metros (`location_uncertainty_m`) e azimute da câmera (`camera_azimuth_deg`).
4. Faça o upload do seu vídeo (`.mp4`) e do seu dataset anotado no formato YOLO (`.zip`) na célula interativa de upload (ou teste imediatamente o pipeline completo ativando `USE_SYNTHETIC_DEMO = True`).
5. Execute todas as células (`Ambiente de execução > Executar tudo`).
6. Ao final (**Seção 10**), o notebook faz o download automático do arquivo `resultados_projeto_pluma.zip` contendo todas as tabelas `.csv`, métricas `.json`, figuras `.png`, máscaras do SAM e pesos `best.pt` para você extrair na raiz deste repositório e fazer `git push`.

---

## 📂 Estrutura do Repositório

```text
ProjetoFinal_ModelagemComputacional/
├── ProjetoFinal_Enunciado.pdf                 # Enunciado oficial do projeto
├── README.md                                  # Documentação principal e instruções de reprodutibilidade
├── requirements.txt                           # Dependências Python com versões definidas
├── notebooks/
│   └── ProjetoFinal_Deteccao_Analise_Pluma_Colab.ipynb  # Notebook completo para Google Colab
├── docs/
│   └── GUIA_COLETA_E_RELATORIO.md             # Checklist de gravação e template das 5 Perguntas de Pesquisa
├── data/
│   ├── metadata_videos.csv                    # Registro documentado de vídeos, horários UTC, coordenadas e câmera
│   ├── raw/                                   # Vídeos originais brutos (preservados sem alteração)
│   ├── frames/                                # Quadros extraídos com timestamp UTC vinculado
│   ├── super_res/                             # Quadros ampliados por Super-Resolução (vinculados aos originais)
│   ├── yolo_dataset/                          # Dataset dividido por sequência em train/, val/ e test/ + dataset.yaml
│   └── era5/                                  # Dados meteorológicos extraídos do Copernicus ERA5
└── results/
    ├── yolo_runs/                             # Pesos treinados (best.pt), curvas de perda e predições do YOLO
    ├── sam_masks/                             # Imagens com sobreposição de bounding box YOLO, máscara SAM e centroide
    ├── figures/                               # Painéis gráficos de evolução temporal e comparação com vento ERA5
    └── metrics/                               # Configurações (seed, versões), métricas mAP e séries temporais (.csv/.json)
```

---

## 🔬 Metodologia e Conformidade com o Enunciado

| Etapa do Enunciado | Implementação no Projeto | Artefatos Gerados |
| :--- | :--- | :--- |
| **1–3. Dados e Metadados** | Registro de origem, câmera, resolução, coordenadas $(\text{lat}, \text{lon})$, incerteza (m) e horários padronizados em **UTC**. Inclusão de cenas com estruturas semelhantes não-pluma. | `data/metadata_videos.csv`, `data/frames_manifest.csv` |
| **4. Divisão dos Dados** | Separação prévia em `train`, `val` e `test` agrupada por sequência/vídeo e data, impedindo que quadros consecutivos fiquem divididos entre treino e teste (*data leakage*). | `data/yolo_dataset/dataset.yaml` |
| **5. Pré-processamento e Super-Resolução** | Manutenção dos arquivos originais intocados, geração de versões ampliadas $2\times$ vinculadas e avaliação comparativa direta (com vs. sem SR) em conjunto de teste independente. | `data/sr_linked_manifest.csv`, `results/metrics/super_resolution_comparison.csv` |
| **6. Detector YOLO** | Treinamento do detector YOLO para a classe `pluma` com semente fixa (`SEED = 42`), resolução, épocas e *data augmentation* documentados. | `results/metrics/yolo_hyperparameters.json`, `results/metrics/yolo_test_metrics.json` |
| **7. Segmentação SAM e Atributos Visuais** | Uso das caixas preditas pelo YOLO como *prompts* para o **Segment Anything Model (SAM)** e extração de: área aparente (px), largura, altura, razão largura/altura, centroide $(u_t, v_t)$, orientação principal (°) e proporção da imagem. | `results/sam_masks/`, `results/metrics/temporal_plume_characterization.csv` |
| **8. Análise Temporal e Deslocamento Aparente** | Associação entre quadros consecutivos, cálculo de $\Delta \mathbf{c}_t = \mathbf{c}_{t+1} - \mathbf{c}_t$ em pixels e registro explícito de lacunas sem detecção (`sem_deteccao` / `reinicio_apos_lacuna`), sem interpolar intervalos longos. | `results/metrics/temporal_plume_characterization.csv` |
| **9. Integração Meteorológica ERA5** | Extração das componentes do vento $u_{10}$ e $v_{10}$ ($\text{m/s}$), temperatura a $2\text{ m}$ ($^\circ\text{C}$), umidade relativa e precipitação no mesmo horário UTC e célula de grade mais próxima, com comparação direcional e discussão das diferenças de escala. | `data/era5/era5_hourly_extracted.csv`, `results/metrics/integrated_plume_era5.csv`, `results/figures/painel_analise_pluma_era5.png` |
| **10. Reprodutibilidade** | Sementes aleatórias fixadas (`random`, `numpy`, `torch`), registro automático de versões de software/GPU e hiperparâmetros em JSON. | `results/metrics/experiment_config.json` |

---

## ⚠️ Incertezas e Limites Metodológicos Explicitados

1. **Medidas Aparentes vs. Grandezas Físicas (Seções 7 e 8):** Sem calibração intrínseca/extrínseca da câmera e distância exata câmera-pluma, a área ($A_t$) e o vetor de deslocamento aparente ($\Delta \mathbf{c}_t = \mathbf{c}_{t+1} - \mathbf{c}_t$) representam projeções bidimensionais no plano do sensor (em pixels e $\text{pixels/s}$), não correspondendo diretamente a áreas em $\text{m}^2$ ou velocidades físicas do escoamento em $\text{m/s}$.
2. **Contornos Difusos na Segmentação (Seção 7):** Plumas reais apresentam gradiente contínuo de opacidade nas bordas devido à difusão turbulenta. As máscaras geradas pelo SAM são tratadas como estimativas da envoltória visível de maior contraste.
3. **Escala de Grade do ERA5 vs. Microambiente Local (Seção 9):** Os dados de reanálise do Copernicus ERA5 possuem resolução espacial de grade ($\sim 0.25^\circ \approx 28\text{ km}$) e resolução temporal horária. Portanto, descrevem o escoamento sinótico/mesoescala médio da célula e podem divergir de flutuações turbulentas locais, efeitos de topografia/edificações e do empuxo térmico inicial da pluma.
