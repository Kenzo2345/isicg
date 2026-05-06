import pandas as pd
import matplotlib.pyplot as plt
import subprocess
import os
from datetime import datetime


# pip install pandas

#
#python3 -m venv env
#source env/bin/activate
#pip install "numpy<2" pandas matplotlib
#python benchmark.py


IMAGE_SIZES = ["512x512", "1024x1024", "2048x2048"]  
NUM_RUNS = 10  
OUTPUT_DIR = "benchmarks"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def run_benchmark(program, image_path):
    """Exécute le programme et retourne le temps d'exécution"""
    cmd = [program, "-f", image_path]
    start = datetime.now()
    subprocess.run(cmd, check=True)
    elapsed = (datetime.now() - start).total_seconds() * 1000  # ms
    return elapsed

def collect_data():
    stego_dir = os.path.join("images", "stego")
    image_files = [f for f in os.listdir(stego_dir) if f.lower().endswith((".png", ".jpg", ".jpeg"))]

    data = []
    for image_file in image_files:
        image_path = os.path.join(stego_dir, image_file)
        for _ in range(NUM_RUNS):
            try:
                # Version CPU
                cpu_time = run_benchmark("./build/stegano_cpu", image_path)
                # Version GPU
                gpu_time = run_benchmark("./build/stegano_gpu", image_path)

                data.append({
                    "image": image_file,
                    "cpu_time": cpu_time,
                    "gpu_time": gpu_time,
                    "speedup": cpu_time / gpu_time if gpu_time > 0 else float('inf')
                })
            except subprocess.CalledProcessError as e:
                print(f"Erreur lors de l'exécution sur {image_file}: {e}")

    df = pd.DataFrame(data)
    df.to_csv(f"{OUTPUT_DIR}/results.csv", index=False)
    return df


def generate_plots(df):
    avg_df = df.groupby("image").mean().reset_index()

    # Graphique 1 : Temps d'exécution
    plt.figure(figsize=(12, 6))
    x = range(len(avg_df["image"]))
    plt.bar(x, avg_df["cpu_time"], label="CPU", width=0.4)
    plt.bar([i + 0.4 for i in x], avg_df["gpu_time"], label="GPU", width=0.4)
    plt.xticks([i + 0.2 for i in x], avg_df["image"], rotation=45, ha="right")
    plt.xlabel("Image")
    plt.ylabel("Temps (ms)")
    plt.title("Comparaison CPU vs GPU par image")
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/execution_time.png")

    # Graphique 2 : Accélération
    plt.figure(figsize=(12, 6))
    plt.plot(avg_df["image"], avg_df["speedup"], "o-", color="red")
    plt.xticks(rotation=45, ha="right")
    plt.xlabel("Image")
    plt.ylabel("Accélération (CPU/GPU)")
    plt.title("Gain de performance GPU par image")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/speedup.png")


if __name__ == "__main__":
    df = collect_data()
    generate_plots(df)
    print("Benchmarks terminés ! Résultats dans le dossier", OUTPUT_DIR)
