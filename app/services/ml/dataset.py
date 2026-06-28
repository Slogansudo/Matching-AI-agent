import numpy as np
import pandas as pd

RANDOM_SEED = 42

YUK_TURLARI = ["umumiy", "sovutgich", "og_ir", "xavfli", "qurilish"]
MASHINA_TURLARI = ["yuk_mashinasi", "refrizherator", "kran", "tanker", "mikroavtobus"]

TUR_MOSLIK_MATRITSA = {
    ("umumiy", "yuk_mashinasi"): 1,
    ("umumiy", "refrizherator"): 1,
    ("umumiy", "kran"): 0,
    ("umumiy", "tanker"): 0,
    ("umumiy", "mikroavtobus"): 1,
    ("sovutgich", "yuk_mashinasi"): 0,
    ("sovutgich", "refrizherator"): 1,
    ("sovutgich", "kran"): 0,
    ("sovutgich", "tanker"): 0,
    ("sovutgich", "mikroavtobus"): 0,
    ("og_ir", "yuk_mashinasi"): 1,
    ("og_ir", "refrizherator"): 0,
    ("og_ir", "kran"): 1,
    ("og_ir", "tanker"): 0,
    ("og_ir", "mikroavtobus"): 0,
    ("xavfli", "yuk_mashinasi"): 0,
    ("xavfli", "refrizherator"): 0,
    ("xavfli", "kran"): 0,
    ("xavfli", "tanker"): 1,
    ("xavfli", "mikroavtobus"): 0,
    ("qurilish", "yuk_mashinasi"): 1,
    ("qurilish", "refrizherator"): 0,
    ("qurilish", "kran"): 1,
    ("qurilish", "tanker"): 0,
    ("qurilish", "mikroavtobus"): 0,
}

def tur_mos_mi(yuk_turi: str, mashina_turi: str) -> int:
    return TUR_MOSLIK_MATRITSA.get((yuk_turi, mashina_turi), 0)

def generate_dataset(n_samples: int = 10_000, seed: int = RANDOM_SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    distance_km = rng.exponential(scale=40, size=n_samples)
    distance_km = np.clip(distance_km, 0.5, 500)

    same_region_prob = np.clip(1.2 - distance_km / 60, 0.02, 0.95)
    same_region = (rng.random(n_samples) < same_region_prob).astype(int)

    delay_minutes = rng.exponential(scale=3, size=n_samples)
    delay_minutes = np.clip(delay_minutes, 0, 60)

    yuk_vazni_tonna = rng.exponential(scale=3.0, size=n_samples)
    yuk_vazni_tonna = np.clip(yuk_vazni_tonna, 0.1, 30.0)

    sig_im_tonna = rng.exponential(scale=5.0, size=n_samples)
    sig_im_tonna = np.clip(sig_im_tonna, 0.5, 40.0)

    capacity_ratio = yuk_vazni_tonna / sig_im_tonna

    yuk_hajmi_m3 = rng.exponential(scale=5.0, size=n_samples)
    yuk_hajmi_m3 = np.clip(yuk_hajmi_m3, 0.1, 80.0)

    hajm_m3 = rng.exponential(scale=8.0, size=n_samples)
    hajm_m3 = np.clip(hajm_m3, 1.0, 120.0)

    volume_ratio = yuk_hajmi_m3 / hajm_m3

    yuk_turlari_arr = rng.choice(YUK_TURLARI, size=n_samples)
    mashina_turlari_arr = rng.choice(MASHINA_TURLARI, size=n_samples)
    tur_mos_arr = np.array([
        tur_mos_mi(yt, mt) for yt, mt in zip(yuk_turlari_arr, mashina_turlari_arr)
    ])

    logit = (
        1.5
        - 0.035 * distance_km
        + 1.1 * same_region
        - 0.08 * delay_minutes
        - 1.2 * np.clip(capacity_ratio - 1.0, 0, None)
        - 0.6 * np.clip(volume_ratio - 1.0, 0, None)
        + 0.4 * np.clip(1.0 - capacity_ratio, 0, None)
        + 1.8 * tur_mos_arr
    )
    true_prob = 1 / (1 + np.exp(-logit))
    accepted = (rng.random(n_samples) < true_prob).astype(int)

    df = pd.DataFrame({
        "distance_km": distance_km.round(2),
        "same_region": same_region,
        "delay_minutes": delay_minutes.round(2),
        "yuk_vazni_tonna": yuk_vazni_tonna.round(2),
        "sig_im_tonna": sig_im_tonna.round(2),
        "capacity_ratio": capacity_ratio.round(4),
        "yuk_hajmi_m3": yuk_hajmi_m3.round(2),
        "hajm_m3": hajm_m3.round(2),
        "volume_ratio": volume_ratio.round(4),
        "tur_mos": tur_mos_arr,
        "accepted": accepted,
    })
    return df

if __name__ == "__main__":
    df = generate_dataset()
    print(df.describe())
    print("\naccepted taqsimoti:")
    print(df["accepted"].value_counts(normalize=True))
