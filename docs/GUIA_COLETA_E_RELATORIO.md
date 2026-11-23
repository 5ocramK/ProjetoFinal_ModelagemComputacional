# Guia de Coleta de Vídeo, Anotação e Discussão das Perguntas de Pesquisa

Este documento serve como guia prático para quando você gravar o vídeo da pluma e como template para preencher as respostas das **5 Perguntas de Pesquisa** exigidas na Seção 2 do enunciado.

---

## 1. Checklist de Coleta do Vídeo e Imagens (Seção 3)

Quando for gravar o vídeo da pluma (ex.: chaminé industrial, fumaça, vapor de torre de resfriamento) e coletar imagens de treino:

1. **Anote na hora da gravação:**
   - **Data e Horário exato de início** (e fuso horário, ex.: `UTC-3` para converter para `UTC`).
   - **Coordenadas GPS** (Latitude e Longitude do local da câmera ou da fonte da pluma, facilmente obtidas pelo Google Maps no celular) + precisão aproximada (ex.: `±15 m`).
   - **Direção para onde a câmera aponta (Azimute):** Ex.: Câmera apontando para o Sul (`180°`), para que o lado esquerdo da imagem seja o Leste (`90°`) e o lado direito seja o Oeste (`270°`). Isso é fundamental para comparar o deslocamento horizontal na imagem com os componentes $u$ (Leste-Oeste) e $v$ (Norte-Sul) do vento no ERA5!
   - **Modelo da câmera/celular**, resolução (ex.: `1920x1080`) e taxa de quadros (ex.: `30 FPS`).
2. **Inclua estruturas semelhantes que NÃO sejam plumas (Negativos / Hard Negatives):**
   - Certifique-se de que nos vídeos/imagens apareçam nuvens, prédios claros, postes ou reflexos para avaliar se o YOLO confunde essas estruturas com a pluma.
3. **Como anotar rapidamente para o YOLO:**
   - Você pode usar o [Roboflow](https://roboflow.com/) ou [CVAT](https://www.cvat.ai/):
     - Crie um projeto de **Object Detection** com a classe `pluma`.
     - Suba os frames extraídos de vídeos de **treino**, **validação** e **teste** (lembre-se da **Seção 4**: mantenha vídeos/sequências diferentes separados entre treino e teste para que quadros quase idênticos da mesma sequência não fiquem misturados entre treino e teste).
     - Exporte no formato **YOLOv8** (`.zip`) e suba no notebook do Google Colab!

---

## 2. Template de Respostas às Perguntas de Pesquisa (Seção 2)

Após rodar o notebook com seus dados, preencha os resultados abaixo com base nos arquivos gerados em `results/metrics/` e `results/figures/`:

### Pergunta 1: O detector identifica a pluma em diferentes condições de iluminação, distância, contraste e fundo?
- **Métricas obtidas no conjunto de teste independente (`results/metrics/yolo_test_metrics.json`):**
  - `mAP@50`: `[PREENCHER]`
  - `mAP@50-95`: `[PREENCHER]`
  - `Precision`: `[PREENCHER]` | `Recall`: `[PREENCHER]`
- **Análise qualitativa e falsos positivos:** Discutir como o detector se comportou diante de nuvens ou fundos claros e em regiões onde a pluma se torna mais translúcida/difusa.

### Pergunta 2: A segmentação representa de maneira consistente a forma visível da pluma?
- **Análise das máscaras SAM (`results/sam_masks/`):**
  - O uso das caixas do YOLO como *prompt* para o SAM permitiu isolar o núcleo denso da pluma de forma consistente.
  - **Limitações observadas:** Nas bordas superiores/finais onde a fumaça/vapor se dissipa no ar (baixo contraste e contorno difuso), a máscara automática tende a truncar a região translúcida ou incluir parte do céu de fundo, exigindo revisão crítica conforme apontado na Seção 7.

### Pergunta 3: Como a área aparente, a orientação e o centroide da pluma variam entre imagens consecutivas?
- **Tabelas e Figuras de referência:** `results/metrics/temporal_plume_characterization.csv` e `results/figures/painel_analise_pluma_era5.png`.
- **Comportamento observado:**
  - Descrever a média e o desvio-padrão da área aparente (`area_px`) e da orientação (`orientation_deg`).
  - Destacar que todas as medidas estão expressas em **unidades aparentes de imagem (pixels e proporção da área total)** devido à ausência de calibração fotogramétrica 3D câmera-objeto.

### Pergunta 4: A direção de deslocamento observada na imagem é compatível com o vento associado à localização e ao horário?
- **Dados integrados (`results/metrics/integrated_plume_era5.csv`):**
  - Vetor médio de deslocamento aparente na imagem: $\Delta \mathbf{c}_t = (\Delta u, \Delta v) = $ `[PREENCHER] px/frame`.
  - Vento ERA5 a 10 m no horário UTC correspondente: $u_{10} = $ `[PREENCHER] m/s`, $v_{10} = $ `[PREENCHER] m/s` (Velocidade escalar: `[PREENCHER] m/s`, soprando para o azimute `[PREENCHER]°`).
- **Discussão física e de incertezas (Seções 8 e 9):**
  1. **Diferença conceitual:** $\Delta \mathbf{c}_t$ mede a mudança da projeção 2D do centroide de massa visível da pluma em pixels, não uma velocidade física lagrangiana de uma parcela de ar em $\text{m/s}$.
  2. **Diferença de escala espacial e vertical:** O Copernicus ERA5 possui resolução horizontal de grade de $\sim 0.25^\circ$ ($\approx 28\text{ km}$) e vento a $10\text{ m}$ (ou níveis de pressão), enquanto a imagem registra o microambiente local sujeito a turbulência, empuxo térmico inicial da pluma (*buoyancy*) e obstáculos próximos.

### Pergunta 5: A super-resolução melhora a detecção ou a segmentação em imagens de baixa resolução, sem introduzir erros relevantes?
- **Tabela comparativa (`results/metrics/super_resolution_comparison.csv`):**
  - Diferença média de confiança do YOLO (`conf_diff`): `[PREENCHER]`
  - Diferença na proporção de área segmentada (`mask_proportion_original` vs. `mask_proportion_super_res`): `[PREENCHER]`
- **Conclusão:** Avaliar se o ganho de resolução facilitou a detecção em plumas pequenas ou se o realce de bordas introduziu artefatos visuais nas regiões difusas da pluma.
