
import requests
import pandas as pd


BASE_URL = (
    "https://www.doctify.com/webapi/en-ae/"
    "practices/prime-hospital/specialists"
)
REVIEWS_URL = (
    "https://www.doctify.com/webapi/en-ae/reviews/"
)


def get_doctors():

    all_doctors = []

    limit = 100
    offset = 0
    total_count = 0

    # Reuse the HTTP connection
    with requests.Session() as session:

        while True:

            params = {
                "limit": limit,
                "offset": offset,
                "sort": "popular"
            }

            response = session.get(
                BASE_URL,
                params=params,
                timeout=30
            )

            response.raise_for_status()

            data = response.json()

            doctors = data.get("result", [])

            total_count = int(data.get("totalCount") or 0)

            print(
                f"API offset: {offset} | "
                f"Doctors received: {len(doctors)}"
            )

            if not doctors:
                break

            for doctor in doctors:

                full_name = doctor.get("fullName") or {}
                images = doctor.get("images") or {}

                specialties = [
                    (keyword.get("name") or {}).get("en", "")
                    for keyword in (doctor.get("keywords") or [])
                    if keyword.get("keywordType") == "specialty"
                ]

                all_doctors.append({

                    "Doctor ID": doctor.get("id"),
                    "Doctor Name": full_name.get("en", ""),
                    "Rating": doctor.get("averageRating"),
                    "Total Reviews": doctor.get("reviewsTotal"),
                    "Profile Image": images.get("logo"),

                    "Specialties": ", ".join(
                        specialty
                        for specialty in specialties
                        if specialty
                    ),

                    "Overall Experience": doctor.get("overallExperience"),
                    "Bedside Manner": doctor.get("bedsideManner"),
                    "Explanation": doctor.get("explanation")

                })

            # Advance by actual number received
            offset += len(doctors)

            if total_count and offset >= total_count:
                break

    print(f"Total doctors loaded: {len(all_doctors)}")

    return pd.DataFrame(all_doctors)


# --------------------------------
# GET DOCTOR PATIENT REVIEWS
# --------------------------------

# --------------------------------
# GET DOCTOR PATIENT REVIEWS
# --------------------------------

def get_doctor_reviews(specialist_id, limit=100, offset=0, session=None):

    params = {
        "language": "en",
        "specialistId": specialist_id,
        "sort": "desc",
        "limit": limit,
        "offset": offset
    }

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
        "Referer": "https://www.doctify.com/"
    }

    client = session if session is not None else requests

    response = client.get(
        REVIEWS_URL,
        params=params,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    reviews = []

    for item in data.get("result", []):

        rating = item.get("rating") or {}
        specialist = item.get("specialist") or {}

        first_name = (
            (specialist.get("firstName") or {}).get("en", "")
        )

        last_name = (
            (specialist.get("lastName") or {}).get("en", "")
        )

        keywords = [
            (keyword.get("fullName") or {}).get("en", "")
            for keyword in rating.get("reasonKeywords", [])
        ]

        reviews.append({

            "Review ID": item.get("id"),

            "Doctor Name": f"{first_name} {last_name}".strip(),

            "Comment": item.get("text", ""),

            "Rating": item.get("averageRating"),

            "Review Date": item.get("createdAt"),

            "Overall Experience": rating.get("overallExperience"),

            "Bedside Manner": rating.get("bedsideManner"),

            "Explanation": rating.get("explanation"),

            "Specialty / Condition": ", ".join(
                keyword for keyword in keywords if keyword
            ),

            "Blurred": item.get("isBlur")
        })

    return pd.DataFrame(reviews), int(data.get("totalCount") or 0)


# --------------------------------
# GET ALL REVIEWS FOR A DOCTOR
# --------------------------------

def get_all_doctor_reviews(specialist_id):

    all_reviews = []
    seen_ids = set()

    limit = 100
    offset = 0

    with requests.Session() as session:

        while True:

            reviews_df, total_reviews = get_doctor_reviews(
                specialist_id=specialist_id,
                limit=limit,
                offset=offset,
                session=session
            )

            if reviews_df.empty:
                break

            # Detect whether the API is returning repeated pages
            if "Review ID" in reviews_df.columns:

                new_reviews = reviews_df[
                    ~reviews_df["Review ID"].isin(seen_ids)
                ].copy()

                if new_reviews.empty:
                    print(
                        f"Repeated page detected for specialist "
                        f"{specialist_id}. Check API pagination."
                    )
                    break

                seen_ids.update(new_reviews["Review ID"].tolist())

                all_reviews.append(new_reviews)

            else:
                all_reviews.append(reviews_df)

            offset += len(reviews_df)

            if total_reviews and offset >= total_reviews:
                break

    if all_reviews:

        return pd.concat(
            all_reviews,
            ignore_index=True
        ).drop_duplicates(subset=["Review ID"])

    return pd.DataFrame()