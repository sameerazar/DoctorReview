
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
import pandas as pd

from doctify_api import get_doctors, get_all_doctor_reviews


# -------------------------------
# REVIEW CACHE FOLDER
# -------------------------------

BASE_DIR = Path(__file__).resolve().parent
CACHE_DIR = BASE_DIR / "review_cache"

CACHE_DIR.mkdir(exist_ok=True)


def get_file_id(doctor_id):
    return re.sub(r"[^A-Za-z0-9_-]", "_", str(doctor_id).strip())


# -------------------------------
# LOAD DOCTORS
# -------------------------------

doctors = get_doctors()

doctor_records = list(
    doctors[["Doctor ID", "Doctor Name"]]
    .dropna()
    .itertuples(index=False, name=None)
)
# Save doctor data locally
doctors_file = BASE_DIR / "doctors_cache.csv"

doctors.to_csv(
    doctors_file,
    index=False,
    encoding="utf-8-sig"
)

print("Doctor data saved:", doctors_file)

# Skip doctors whose reviews are already downloaded
pending = []

for doctor_id, doctor_name in doctor_records:

    file_id = get_file_id(doctor_id)
    done_file = CACHE_DIR / f"doctor_{file_id}.done"

    if not done_file.exists():
        pending.append((doctor_id, doctor_name))


print("Total doctors:", len(doctor_records))
print("Doctors remaining:", len(pending))


# -------------------------------
# DOWNLOAD REVIEWS
# -------------------------------

def download_reviews(doctor_id):
    return get_all_doctor_reviews(doctor_id)


with ThreadPoolExecutor(max_workers=3) as executor:

    futures = {
        executor.submit(download_reviews, doctor_id):
        (doctor_id, doctor_name)

        for doctor_id, doctor_name in pending
    }

    for number, future in enumerate(as_completed(futures), 1):

        doctor_id, doctor_name = futures[future]

        file_id = get_file_id(doctor_id)

        csv_file = CACHE_DIR / f"doctor_{file_id}.csv"
        done_file = CACHE_DIR / f"doctor_{file_id}.done"

        try:

            reviews = future.result()

            if reviews is None:
                raise ValueError("Review API returned no DataFrame")

            if not reviews.empty:

                # Verify that the returned reviews belong to this doctor
                if "Doctor Name" in reviews.columns:

                    returned_name = str(
                        reviews.iloc[0]["Doctor Name"]
                    ).strip().casefold()

                    expected_name = str(
                        doctor_name
                    ).strip().casefold()

                    if returned_name != expected_name:
                        print("Name mismatch:", doctor_name)
                        continue

                reviews = reviews.copy()
                reviews["Doctor ID"] = str(doctor_id)

                reviews.to_csv(
                    csv_file,
                    index=False,
                    encoding="utf-8-sig"
                )

            # Mark completed, including doctors with no reviews
            done_file.write_text("completed", encoding="utf-8")

            print(
                f"{number}/{len(pending)} - "
                f"{doctor_name}: {len(reviews)} reviews"
            )

        except Exception as e:

            print(f"Error: {doctor_name} - {e}")


print("Review download process completed.")
