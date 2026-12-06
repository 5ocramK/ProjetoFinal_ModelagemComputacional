"""
Converte o arquivo .zip exportado do Roboflow (formato COCO JSON ou YOLOv8)
para a estrutura padrão do projeto em data/yolo_dataset/ e inclui as imagens
negativas (nuvens sem pluma) de data/raw/nuvens/ no conjunto de teste.
"""

import glob
import json
import shutil
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
YOLO_DIR = DATA_DIR / "yolo_dataset"
CLOUDS_DIR = DATA_DIR / "raw" / "nuvens"


def convert_coco_zip_to_yolo(zip_path: Path, target_dir: Path, plume_class_names=("pluma", "plume")):
    extract_tmp = DATA_DIR / "_tmp_roboflow_extract"
    if extract_tmp.exists():
        shutil.rmtree(extract_tmp)
    extract_tmp.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_tmp)

    # Limpar imagens/labels anteriores para evitar mistura de versões
    for split in ("train", "val", "test"):
        for sub in ("images", "labels"):
            d = target_dir / sub / split
            d.mkdir(parents=True, exist_ok=True)
            for f in d.glob("*"):
                if f.is_file() and f.name != ".gitkeep":
                    f.unlink()

    split_map = {"train": "train", "valid": "val", "val": "val", "test": "test"}
    summary = {}

    for src_split, dst_split in split_map.items():
        coco_json = extract_tmp / src_split / "_annotations.coco.json"
        if not coco_json.exists():
            continue

        coco = json.loads(coco_json.read_text(encoding="utf-8"))
        # Identificar os IDs de categoria que correspondem a "pluma"
        plume_cat_ids = {
            c["id"]
            for c in coco.get("categories", [])
            if c.get("name", "").strip().lower() in plume_class_names
        }

        img_by_id = {img["id"]: img for img in coco.get("images", [])}
        anns_by_img = {img_id: [] for img_id in img_by_id}
        for ann in coco.get("annotations", []):
            if ann["category_id"] in plume_cat_ids and ann["image_id"] in anns_by_img:
                anns_by_img[ann["image_id"]].append(ann)

        n_imgs = 0
        n_boxes = 0
        for img_id, img_info in img_by_id.items():
            fname = img_info["file_name"]
            src_img = extract_tmp / src_split / fname
            if not src_img.exists():
                continue

            dst_img = target_dir / "images" / dst_split / fname
            shutil.copy2(src_img, dst_img)

            w = float(img_info["width"])
            h = float(img_info["height"])
            lines = []
            for ann in anns_by_img[img_id]:
                x, y, bw, bh = ann["bbox"]  # COCO: [x_min, y_min, width, height] em pixels
                cx = max(0.0, min(1.0, (x + bw / 2.0) / w))
                cy = max(0.0, min(1.0, (y + bh / 2.0) / h))
                nw = max(0.0, min(1.0, bw / w))
                nh = max(0.0, min(1.0, bh / h))
                if nw > 0 and nh > 0:
                    lines.append(f"0 {cx:.6f} {cy:.6f} {nw:.6f} {nh:.6f}")
                    n_boxes += 1

            label_path = target_dir / "labels" / dst_split / (Path(fname).stem + ".txt")
            label_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
            n_imgs += 1

        summary[dst_split] = {"images": n_imgs, "plume_boxes": n_boxes}

    # Adicionar fotos de nuvens capturadas pelo usuário como negativos (sem pluma) no conjunto de teste
    n_clouds = 0
    if CLOUDS_DIR.exists():
        for cloud_img in sorted(CLOUDS_DIR.glob("*")):
            if cloud_img.suffix.lower() in (".jpg", ".jpeg", ".png"):
                dst_img = target_dir / "images" / "test" / cloud_img.name
                shutil.copy2(cloud_img, dst_img)
                # Label vazio = imagem negativa (background / não-pluma) para testar falsos positivos
                label_path = target_dir / "labels" / "test" / (cloud_img.stem + ".txt")
                label_path.write_text("", encoding="utf-8")
                n_clouds += 1

    shutil.rmtree(extract_tmp)
    print("Conversão COCO -> YOLO concluída com sucesso!")
    for s, info in summary.items():
        print(f"  - {s}: {info['images']} imagens | {info['plume_boxes']} caixas de 'pluma'")
    if n_clouds:
        print(f"  - test (negativos próprios): +{n_clouds} imagens de nuvens adicionadas sem caixa (para avaliar falsos positivos)")


def main():
    zips = sorted(DATA_DIR.glob("*.zip"))
    if not zips:
        print("Nenhum arquivo .zip encontrado em data/.")
        return
    zip_path = zips[-1]
    print(f"Processando arquivo Roboflow: {zip_path.name}")
    convert_coco_zip_to_yolo(zip_path, YOLO_DIR)


if __name__ == "__main__":
    main()
