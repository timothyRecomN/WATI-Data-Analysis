
import json
import pandas as pd
from pathlib import Path

FILE_PATH = Path("data/raw/conversations.json")

# Check whether the file exists
if not FILE_PATH.exists():
    raise FileNotFoundError("conversations.json not found.")

# Load conversation data
with open(FILE_PATH, "r", encoding="utf-8") as file:
    conversations = json.load(file)

df = pd.DataFrame(conversations)

if df.empty:
    raise ValueError("The conversation dataset is empty.")

# 1. Dataset overview
print("\n===== CONVERSATION SUMMARY =====")

print("Total records:", len(df))
print("Unique conversations:", df["id"].nunique())
print("Unique contacts:", df["contact_id"].nunique())
print("Duplicate IDs:", df["id"].duplicated().sum())

# 2. Available columns
print("\n===== AVAILABLE COLUMNS =====")

print(df.columns.tolist())

# 3. Missing values
print("\n===== MISSING VALUES =====")

summary = pd.DataFrame({
    "Missing Count": df.isnull().sum(),
    "Missing Percentage": (
        df.isnull().mean() * 100
    ).round(2)
})

print(summary)

# 4. Channel distribution
print("\n===== CHANNEL DISTRIBUTION =====")

print(df["channel_type"].value_counts(dropna=False))

# 5. Convert timestamps
df["started_date"] = pd.to_datetime(
    df["started_date"],
    errors="coerce",
    utc=True
).dt.tz_convert("Asia/Kuala_Lumpur")

df["last_updated"] = pd.to_datetime(
    df["last_updated"],
    errors="coerce",
    utc=True
).dt.tz_convert("Asia/Kuala_Lumpur")

# 6. Date range
print("\n===== DATE RANGE (MALAYSIA TIME) =====")

print("Earliest conversation:", df["started_date"].min())
print("Latest conversation:", df["started_date"].max())
print("Latest activity:", df["last_updated"].max())

print("Invalid started dates:", df["started_date"].isna().sum())
print("Invalid updated dates:", df["last_updated"].isna().sum())

# 7. Monthly conversation distribution
print("\n===== MONTHLY CONVERSATIONS =====")

monthly = (
    df["started_date"]
    .dt.strftime("%Y-%m")
    .value_counts()
    .sort_index()
)

print(monthly)

# 8. Yearly conversation distribution
print("\n===== YEARLY CONVERSATIONS =====")

yearly = (
    df["started_date"]
    .dt.year
    .value_counts()
    .sort_index()
)

print(yearly)

# 9. File size
print("\n===== FILE INFORMATION =====")

print("File size:", round(
    FILE_PATH.stat().st_size / (1024 ** 2), 2
), "MB")

print("\nConversation data checking completed!")
