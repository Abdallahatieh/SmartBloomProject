import os
import shutil
from glob import glob
import yaml

# -------------------------------------------------------
# CONFIG — Modify to your folder names
# -------------------------------------------------------
PLANTDOC = "PlantDoc"
MULTICROP = "Multi-Crop Disease Dataset"
OUTPUT = "PlantDisease_MERGED"

# -------------------------------------------------------
# UNIFIED CLASSES (50 total)
# -------------------------------------------------------
FINAL_CLASSES = [
    # PlantDoc (30)
    "Apple Scab Leaf", "Apple leaf", "Apple rust leaf",
    "Bell_pepper leaf spot", "Bell_pepper leaf",
    "Blueberry leaf", "Cherry leaf",
    "Corn Gray leaf spot", "Corn leaf blight", "Corn rust leaf",
    "Peach leaf",
    "Potato leaf early blight", "Potato leaf late blight", "Potato leaf",
    "Raspberry leaf",
    "Soyabean leaf", "Soybean leaf",
    "Squash Powdery mildew leaf",
    "Strawberry leaf",
    "Tomato Early blight leaf", "Tomato Septoria leaf spot",
    "Tomato leaf bacterial spot", "Tomato leaf late blight",
    "Tomato leaf mosaic virus", "Tomato leaf yellow virus", "Tomato leaf",
    "Tomato mold leaf", "Tomato two spotted spider mites leaf",
    "grape leaf black rot", "grape leaf",

    # Banana (9)
    "banana_bract_mosaic_virus", "banana_cordana", "banana_healthy",
    "banana_insectpest", "banana_moko", "banana_panama",
    "banana_pestalotiopsis", "banana_sigatoka", "banana_yb_sigatoka",

    # Chilli (6)
    "chilli_anthracnose", "chilli_healthy", "chilli_leafcurl",
    "chilli_leafspot", "chilli_whitefly", "chilli_yellowish",

    # Radish (5)
    "radish_black_leaf_spot", "radish_downey_mildew",
    "radish_flea_beetle", "radish_healthy", "radish_mosaic"
]

CLASS_TO_ID = {c: i for i, c in enumerate(FINAL_CLASSES)}

# -------------------------------------------------------
# Create output folders (train + valid + test)
# -------------------------------------------------------
for split in ["train", "valid", "test"]:
    os.makedirs(f"{OUTPUT}/images/{split}", exist_ok=True)
    os.makedirs(f"{OUTPUT}/labels/{split}", exist_ok=True)


# -------------------------------------------------------
# Helper — merge datasets with split names
# -------------------------------------------------------
def merge_dataset(root_path, yaml_path):
    print(f"\nProcessing dataset: {root_path}")
    print("depug",yaml_path)
    # Load class names
    with open(yaml_path, "r") as f:
        data = yaml.safe_load(f)
        print("12312312",data)

    old_classes = data["names"]
    old_class_map = {
        i: CLASS_TO_ID[c] for i, c in enumerate(old_classes)
        if c in CLASS_TO_ID
    }

    for split in ["train", "valid", "test"]:
        img_dir = f"{root_path}/{split}/images"
        lbl_dir = f"{root_path}/{split}/labels"

        if not os.path.exists(img_dir):
            continue

        for lbl_path in glob(f"{lbl_dir}/*.txt"):
            img_path = lbl_path.replace("labels", "images").replace(".txt", ".jpg")

            if not os.path.exists(img_path):
                continue

            # Remap labels
            new_lines = []
            with open(lbl_path, "r") as f:
                for line in f.readlines():
                    parts = line.strip().split()
                    cid = int(parts[0])

                    if cid not in old_class_map:
                        continue

                    new_cid = old_class_map[cid]
                    rest = " ".join(parts[1:])
                    new_lines.append(f"{new_cid} {rest}")

            if not new_lines:
                continue

            out_img = f"{OUTPUT}/images/{split}/{os.path.basename(img_path)}"
            out_lbl = f"{OUTPUT}/labels/{split}/{os.path.basename(lbl_path)}"

            # Copy image safely
            try:
                shutil.copy(img_path, out_img)
            except:
                print(f"⚠ Skipped corrupted image: {img_path}")
                continue

            # Save remapped labels
            with open(out_lbl, "w") as f:
                f.write("\n".join(new_lines))


# -------------------------------------------------------
# MERGE BOTH DATASETS
# -------------------------------------------------------
merge_dataset(PLANTDOC, f"{PLANTDOC}/data.yaml")
merge_dataset(MULTICROP, f"{MULTICROP}/data.yaml")

print("\n✅ MERGE COMPLETE!")
print(f"Total classes: {len(FINAL_CLASSES)}")


# -------------------------------------------------------
# WRITE FINAL data.yaml
# -------------------------------------------------------
data_yaml = {
    "train": f"{OUTPUT}/images/train",
    "val": f"{OUTPUT}/images/valid",
    "test": f"{OUTPUT}/images/test",
    "nc": len(FINAL_CLASSES),
    "names": FINAL_CLASSES
}

with open(f"{OUTPUT}/data.yaml", "w") as f:
    yaml.dump(data_yaml, f)

print("✅ data.yaml created successfully")
