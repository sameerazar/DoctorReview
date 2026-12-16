
import json
import os

# Get the project folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# JSON file location
json_file = os.path.join(BASE_DIR, "prime_hospital.json")

# Read JSON file
with open(json_file, "r", encoding="utf-8") as file:
    data = json.load(file)

print("JSON loaded successfully!")

print("\nTop-level keys:")
print(data.keys())

page_props = data["pageProps"]

print("\nPageProps keys:")
print(page_props.keys())


# Get doctor records
doctors = data["pageProps"]["practiceSpecialists"]

print("\nTotal Specialists:", data["pageProps"]["totalSpecialists"])
print("Doctors available in this JSON:", len(doctors))

print("\nFirst doctor record:")

print(doctors[0])

print("\nFirst 5 doctors:\n")

for doctor in doctors[:5]:

    name = doctor.get("fullName", {}).get("en", "")
    doctor_id = doctor.get("id", "")
    rating = doctor.get("averageRating", "")
    slug = doctor.get("slug", "")

    print("Doctor ID:", doctor_id)
    print("Doctor Name:", name)
    print("Rating:", rating)
    print("Profile URL:", "https://www.doctify.com/en-ae/specialist/" + slug)
    print("-" * 50)



import pandas as pd

doctor_list = []

for doctor in doctors:

    name = doctor.get("fullName", {}).get("en", "")
    doctor_id = doctor.get("id", "")
    rating = doctor.get("averageRating", "")
    slug = doctor.get("slug", "")
    title = doctor.get("title", {}).get("en", "")

    specialties = []

    for keyword in doctor.get("keywords", []):
        if keyword.get("keywordType") == "specialty":
            specialty = keyword.get("name", {}).get("en", "")
            if specialty:
                specialties.append(specialty)

    doctor_list.append({
        "Doctor ID": doctor_id,
        "Doctor Name": name,
        "Title": title,
        "Specialty": ", ".join(specialties),
        "Rating": rating,
        "Profile URL": "https://www.doctify.com/en-ae/specialist/" + slug
    })

df = pd.DataFrame(doctor_list)

output_file = os.path.join(BASE_DIR, "PRIME_Hospital_Doctors.xlsx")

df.to_excel(output_file, index=False)

print("\nExcel created successfully!")
print("Total Doctors:", len(df))
print("File:", output_file)

page_props = data["pageProps"]

print("\nTotal Specialists reported by Doctify:",
      page_props.get("totalSpecialists"))

print("Specialist records downloaded:",
      len(page_props.get("practiceSpecialists", [])))

print("\nPractice specialist data type:")
print(type(doctors))

print("\nFirst specialist keys:")
print(doctors[0].keys())

print("\nPractice details keys:")
print(data["pageProps"]["practice"].keys())


# Inspect specialists inside practice

practice_specialists = data["pageProps"]["practice"]["specialists"]

print("\nPractice specialists type:")
print(type(practice_specialists))

print("\nPractice specialists count:")
print(len(practice_specialists))

print("\nFirst practice specialist:")
print(practice_specialists[0])

with open("prime_hospital.json", "r", encoding="utf-8") as file:
    data = json.load(file)

doctors = data["pageProps"]["practiceSpecialists"]

print("Total specialists reported:", data["pageProps"]["totalSpecialists"])
print("Doctors available in JSON:", len(doctors))

for doctor in doctors:
    print(doctor["fullName"]["en"])PYTHO 