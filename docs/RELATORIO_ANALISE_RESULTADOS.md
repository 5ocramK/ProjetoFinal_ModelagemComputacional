# Relatório de Análise e Resultados — Detecção e Caracterização Espaço-Temporal de Plumas

**Disciplina:** Modelagem Computacional — Profa. Dra. Raquel Lobosco (UNIFESP)  
**Execução registrada (UTC):** `2026-12-07T01:28Z` (GPU `Tesla T4`, `PyTorch 2.14.1+cu130`, `OpenCV 4.14.0`, `SEED = 42`)

---

## 1. Resumo dos Dados, Metadados e Divisão (Seções 3 e 4)

### 1.1 Banco de Imagens Anotado (YOLO)
Foram coletadas **36 imagens reais de plumas industriais e de vapor** via API oficial do Wikimedia Commons (com licenças Creative Commons, câmera, resolução, data e coordenadas documentadas em [`data/metadata_plumas_wikimedia.csv`](../data/metadata_plumas_wikimedia.csv)) e anotadas no Roboflow. Adicionalmente, foram capturadas **2 imagens reais de nuvens sem pluma** em São José dos Campos – SP (`Nuvens-06-12-26.jpeg` e `Nuvens1-06-12-26.jpeg`) para avaliação explícita de falsos positivos (Seção 3.1).

A divisão prévia do dataset (preservando sequências independentes no conjunto de teste — ex.: par noturno `pluma_024`/`pluma_025` e usina diurna `pluma_031` exclusivos do teste) ficou estruturada em:

| Conjunto (`split`) | Imagens | Caixas de `pluma` | Composição |
| :--- | :---: | :---: | :--- |
| **`train`** | 22 | 42 | Plumas industriais e de vapor em condições diurnas, crepusculares e noturnas |
| **`val`** | 6 | 17 | Sequências independentes de validação durante o treinamento |
| **`test`** | 5 | 12 | 3 imagens reais de plumas (`pluma_024`, `pluma_025`, `pluma_031`) + 2 negativos próprios (`Nuvens-06-12-26.jpeg`, `Nuvens1-06-12-26.jpeg`) |

### 1.2 Vídeo Próprio de Validação (Seções 3.1 e 3.2)
- **Arquivo:** [`data/raw/videoVapor-VentoEra5.mp4`](../data/raw/videoVapor-VentoEra5.mp4) (`360×640`, `30 FPS`, duração `~4,0 s`, **18 frames extraídos** a ~4 FPS em `data/frames_manifest.csv`).
- **Localização:** Rua Cisne, Jardim Satélite, São José dos Campos – SP (`lat = -23.2217`, `lon = -45.8906`, incerteza espacial estimada `±50 m`).
- **Horário:** `2026-12-06 16:00:00` (`America/Sao_Paulo`, UTC-3) → **`2026-12-06T19:00:00Z` (UTC)**.
- **Condição observada:** Vapor d'água fino saindo de uma caneca ao ar livre sob céu nublado e fundo urbano claro (cenário propositalmente desafiador de **baixo contraste** e mudança de domínio em relação às chaminés industriais de treino).

---

## 2. Respostas às 5 Perguntas de Pesquisa (Seção 2)

### Pergunta 1: O detector identifica a pluma em diferentes condições de iluminação, distância, contraste e fundo?

**Configuração do detector YOLO (`yolov8n.pt`):** `imgsz = 640`, `batch = 4`, `epochs = 100` (parada antecipada *early stopping* na época `47`, melhor época na `7`), `seed = 42`. Os pesos finais foram salvos em [`results/yolo_runs/plume_detector_v1/weights/best.pt`](../results/yolo_runs/plume_detector_v1/weights/best.pt).

**Métricas quantitativas no conjunto de teste independente (`results/metrics/yolo_test_metrics.json`):**

| Métrica | Validação (melhor época 7) | Teste Independente (`conf=0.20`) |
| :--- | :---: | :---: |
| **`mAP@50`** | `0.0435` | `0.0178` |
| **`mAP@50-95`** | `0.0144` | `0.0089` |
| **`Precision`** | `0.1715` | `0.1632` |
| **`Recall`** | `0.1765` | `0.0833` |
| **Falsos positivos em fotos de nuvens** | — | `2 / 2` imagens (em telhado/muro claros, não nas nuvens do céu) |

**Análise crítica por cenário (`results/metrics/yolo_test_per_image.csv`):**
1. **Cenário diurno de bom contraste (`pluma_031`):** O detector localizou corretamente a pluma principal (`3` detecções com `conf >= 0.25`, confiança máxima `0.4805`).
2. **Cenário noturno de baixo contraste (`pluma_024` e `pluma_025`):** Em `pluma_024`, a detecção teve baixa precisão espacial (`conf = 0.3387`), englobando parte da planta industrial iluminada; em `pluma_025`, nenhuma caixa superou o limiar `0.25` (máximo `0.1854`).
3. **Imagens negativas próprias (`Nuvens-06-12-26.jpeg` e `Nuvens1-06-12-26.jpeg`):** Embora o detector **não** tenha confundido as nuvens acinzentadas do céu com plumas, gerou falsos positivos em superfícies urbanas claras no primeiro plano (telhado em `Nuvens-06-12-26.jpeg` com `conf = 0.3320` e muro inclinado em `Nuvens1-06-12-26.jpeg` com `conf = 0.6048`).
4. **Conclusão:** Com apenas 22 imagens de treino e alta variabilidade de cenas (dia, noite, distância e fundo urbano), o detector consegue localizar plumas diurnas grandes e bem contrastadas, mas apresenta **limitação severa de generalização** sob iluminação noturna, baixo contraste e cenários urbanos distintos.

---

### Pergunta 2: A segmentação representa de maneira consistente a forma visível da pluma?

![Painel YOLO + SAM no Teste Independente](../results/figures/painel_teste_real_yolo_sam.png)

A partir das caixas do YOLO utilizadas como *prompts* para o **Segment Anything Model (`sam_b.pt`)**, foram extraídos os atributos aparentes em pixels ([`results/metrics/test_images_sam_attributes.csv`](../results/metrics/test_images_sam_attributes.csv)):

| Imagem (Teste Independente) | Conf. YOLO | Área Aparente (px) | Largura × Altura (px) | Razão L/A | Centroide $(u, v)$ (px) | Orientação (°) | Proporção da Imagem |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`pluma_031` (pluma diurna nítida)** | `0.4805` | `932.602` | `1051 × 1271` | `0.8269` | `(802.7, 539.9)` | `-85.72°` | `42.46%` |
| **`pluma_024` (cena noturna)** | `0.3387` | `141.660` | `1206 × 145` | `8.3172` | `(580.1, 655.5)` | `-0.40°` | `15.37%` |
| **`pluma_025` (cena noturna)** | `0.0000` | — | — | — | — | — | — |
| **`Nuvens-06-12-26` (falso positivo)** | `0.3320` | `142.756` | `509 × 311` | `1.6367` | `(239.9, 1442.6)` | `-3.10°` | `7.44%` |
| **`Nuvens1-06-12-26` (falso positivo)** | `0.6048` | `342.287` | `867 × 709` | `1.2228` | `(321.3, 1359.9)` | `+29.58°` | `17.83%` |

**Análise crítica (Seção 7):**
- Quando a *bounding box* do YOLO enquadra corretamente uma pluma de alto contraste (`pluma_031`), o **SAM reproduz com fidelidade impressionante o contorno real da pluma**, separando-a do céu de fundo e da chaminé.
- Entretanto, o SAM é altamente dependente da qualidade da caixa proposta pelo YOLO e do contraste local: na cena noturna (`pluma_024`), a caixa muito ampla fez o SAM segmentar o chão escuro em vez do fino filamento iluminado no topo. Isso confirma a diretriz da Seção 7 de que a máscara automática deve ser tratada como **uma proposta a revisar**, e não como referência perfeita.

---

### Pergunta 3: Como a área aparente, a orientação e o centroide da pluma variam entre imagens consecutivas?

![Painel de Análise Temporal e ERA5](../results/figures/painel_analise_pluma_era5.png)

No vídeo próprio [`videoVapor-VentoEra5.mp4`](../data/raw/videoVapor-VentoEra5.mp4) (18 quadros extraídos ao longo de `4,0 s`, $\Delta t \approx 0.235\text{ s}$ entre quadros consecutivos, tabela completa em [`results/metrics/temporal_plume_characterization.csv`](../results/metrics/temporal_plume_characterization.csv)):
- Devido à **extrema translucidez do vapor d'água** frente ao fundo claro urbano e à mudança de domínio (*domain shift* entre chaminés industriais e uma caneca em primeiro plano), a inspeção visual das máscaras geradas em [`results/sam_masks/`](../results/sam_masks/) revelou que o YOLO não isolou o vapor fino, alternando falsas detecções entre **dois objetos estáticos distintos**:
  1. **Corpo da caneca em primeiro plano** (frames `0, 70, 84, 91`): área aparente entre `209.085` e `225.575 px` (~`35%–38%` da imagem), centroide próximo a `(244, 799)` e orientação próxima a `-4°`.
  2. **Borda clara da parede/beiral à direita** (demais frames): área aparente entre `6.853` e `16.897 px` (~`1.2%–2.9%` da imagem), centroide entre `(515–547, 622–822)` e orientação predominante em torno de `+76° a +82°`.
- Consequentemente, os grandes saltos aparentes registrados no vetor $\Delta \mathbf{c}_t$ (até `340 px/frame`) **não representam deslocamento físico de uma pluma**, mas sim a **troca de alvo (*target switching*)** do detector quando o sinal visual da pluma real fica abaixo do limiar de contraste do modelo.
- **Limitação dimensional:** Todas as grandezas são mantidas em **unidades aparentes de imagem (pixels e proporções da imagem)**, pois não houve calibração geométrica intrínseca/extrínseca da câmera para conversão em metros.

---

### Pergunta 4: A direção de deslocamento observada na imagem é compatível com o vento associado à localização e ao horário?

**Dados meteorológicos extraídos do Copernicus ERA5 (`data/era5/era5_hourly_extracted.csv` e `results/metrics/integrated_plume_era5.csv`):**
- **Produto:** Copernicus ERA5-Seamless / Open-Meteo Grid (`~0.25° × 0.25°`, ~28 km, resolução temporal horária).
- **Célula de grade mais próxima:** `lat = -23.2337`, `lon = -45.8491` (associada à Rua Cisne, Jardim Satélite, SJC – SP).
- **Horário UTC sincronizado:** **`2026-12-06T19:00:00Z`** (exato em relação ao início do vídeo às `16:00` BRT).
- **Variáveis atmosféricas no instante da captura:**
  - **Vento a 10 m:** velocidade escalar `2.10 m/s`, soprando **de Nordeste (`38°`) para Sudoeste (`218°`)**, com componentes:
    $$u_{10} = -1.293\text{ m/s} \quad (\text{para Oeste}), \qquad v_{10} = -1.655\text{ m/s} \quad (\text{para Sul})$$
  - **Temperatura do ar a 2 m:** `22.6 °C`
  - **Umidade relativa a 2 m:** `82.0%`
  - **Precipitação:** `0.0 mm`

**Análise comparativa e incertezas (Seções 8 e 9):**
- O vetor médio de deslocamento aparente obtido automaticamente na imagem (seta vermelha no painel 4) apontou para a direita (`+u`) devido ao *target switching* da caneca (`u ≈ 244 px`) para a parede direita (`u ≈ 545 px`), **não sendo fisicamente compatível** com o escoamento real do ERA5 a 10 m (seta verde, soprando para Sudoeste: `u = -1.29 m/s, v = -1.66 m/s`).
- Mesmo que o rastreamento do vapor da caneca tivesse sido perfeito, três fontes fundamentais de incerteza impediriam inferência causal direta:
  1. **Diferença de escala espacial:** A grade do ERA5 (~28 km) representa o vento médio de mesoescala a `10 m` de altura, enquanto o vídeo registra o microambiente a `~1 m` de uma janela/muro urbano, fortemente afetado por bloqueio aerodinâmico de edificações e empuxo térmico vertical do vapor quente.
  2. **Projeção 2D e perspectiva da câmera:** Um movimento horizontal na imagem depende do azimute exato da câmera e projeta o vetor 3D $(u, v, w)$ sobre apenas 2 eixos $(u_{\text{img}}, v_{\text{img}})$.
  3. **Separação conceitual (Seção 8):** Deslocamento aparente em pixels ($\Delta \mathbf{c}_t$), vento de reanálise meteorológica $(u_{10}, v_{10})$ e trajetória prevista por modelo físico de dispersão são grandezas distintas e não equivalentes.

---

### Pergunta 5: A super-resolução melhora a detecção ou a segmentação em imagens de baixa resolução, sem introduzir erros relevantes?

A comparação pareada (`Original` vs. versão degradada `0.5x` restaurada via **Super-Resolução `2x`**) está documentada em [`results/metrics/super_resolution_comparison.csv`](../results/metrics/super_resolution_comparison.csv):

| Grupo Avaliado | Conf. Média Original | Conf. Média Super-Resolução 2x | Diferença Média ($\Delta\text{conf}$) |
| :--- | :---: | :---: | :---: |
| **Teste Independente (5 imagens reais)** | `0.3883` | `0.3915` | **`+0.0032`** |
| **Vídeo Próprio (18 frames reais)** | `0.4770` | `0.4620` | **`-0.0150`** |

**Destaques caso a caso:**
- **Benefício pontual em baixa visibilidade (`pluma_025` e `pluma_024`):** Nas imagens noturnas, a Super-Resolução aumentou levemente a confiança de detecção (`pluma_025`: `0.1854 → 0.2033`, `+0.0180`; `pluma_024`: `0.3387 → 0.3419`, `+0.0032`), mantendo a proporção da máscara do SAM bastante estável (`0.2244 → 0.2260`).
- **Risco de artefatos e instabilidade (`Nuvens-06-12-26` e frames do vídeo):** Na foto negativa `Nuvens-06-12-26.jpeg`, o realce de bordas da Super-Resolução **elevou a confiança do falso positivo** (`0.3320 → 0.3786`, `+0.0466`). Além disso, em quadros de baixo contraste do vídeo (`frame 0`, `28` e `70`), pequenas mudanças nas bordas fizeram a caixa escolhida alternar de objeto, alterando drasticamente a proporção da máscara (`0.382 → 0.013` no frame 0).
- **Conclusão:** A Super-Resolução produziu ganhos marginais na detecção em cenas noturnas de baixa resolução, mas **não resolve a falta de contraste real nem a ausência de dados de treino**, podendo inclusive amplificar falsos positivos ao acentuar bordas artificiais.

---

## 3. Reprodutibilidade (Seção 10)

Todos os artefatos necessários para repetir integralmente coleta, preparo, treinamento, inferência e análise estão versionados neste repositório:
- **Coleta e preparo dos dados:** [`scripts/download_wikimedia_plumes.py`](../scripts/download_wikimedia_plumes.py) e [`scripts/prepare_roboflow_dataset.py`](../scripts/prepare_roboflow_dataset.py).
- **Execução completa no Colab:** [`notebooks/ProjetoFinal_Deteccao_Analise_Pluma_Colab.ipynb`](../notebooks/ProjetoFinal_Deteccao_Analise_Pluma_Colab.ipynb).
- **Configurações, sementes e pesos treinados:** [`results/metrics/experiment_config.json`](../results/metrics/experiment_config.json), [`results/metrics/yolo_hyperparameters.json`](../results/metrics/yolo_hyperparameters.json) e [`results/yolo_runs/plume_detector_v1/weights/best.pt`](../results/yolo_runs/plume_detector_v1/weights/best.pt).
