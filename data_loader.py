import os
import arff
import pandas as pd

def load_wisdm_from_folder(folder_path):
    all_dfs = []

    for file in sorted(os.listdir(folder_path)):
        if file.endswith(".arff"):
            file_path = os.path.join(folder_path, file)
            print(f"Loading {file}")

            with open(file_path, "r") as f:
                data = arff.load(f)

            df = pd.DataFrame(
                data["data"],
                columns=[attr[0] for attr in data["attributes"]]
            )

            all_dfs.append(df)

    if not all_dfs:
        raise RuntimeError("No ARFF files found")

    return pd.concat(all_dfs, ignore_index=True)
