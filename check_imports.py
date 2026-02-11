modules = [
    "ttkthemes",
    "flask",
    "supabase",
    "bs4",
    "openpyxl",
    "cv2",
    "selenium",
    "google",
    "googleapiclient",
    "google.auth",
    "google.cloud.storage",
    "google.cloud.documentai",
    "google_auth_oauthlib",
]

for m in modules:
    try:
        __import__(m)
        print(f"OK  - {m}")
    except Exception as e:
        print(f"FAIL - {m}: {e}")
