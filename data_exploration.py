
import pandas as pd

# Load extracted messages
df = pd.read_csv("data/messages.csv")

# 1. Basic dataset information
print("\n===== DATASET OVERVIEW =====")

print("Total messages:", len(df))
print("Total columns:", len(df.columns))
print("Total conversations:", df["conversation_id"].nunique())

# 2. Column information
print("\n===== COLUMN INFORMATION =====")

print(df.info())

# 3. Missing values
print("\n===== MISSING VALUES =====")

print(df.isnull().sum())

# 4. Message sender distribution
print("\n===== MESSAGE OWNER DISTRIBUTION =====")

print(df["owner"].value_counts(dropna=False))

# 5. Message type distribution
print("\n===== MESSAGE TYPE DISTRIBUTION =====")

print(df["type"].value_counts(dropna=False))

# 6. Event type distribution
print("\n===== EVENT TYPE DISTRIBUTION =====")

print(df["event_type"].value_counts(dropna=False))

# 7. Message status distribution
print("\n===== MESSAGE STATUS DISTRIBUTION =====")

print(df["status"].value_counts(dropna=False))

# 8. Timestamp information
df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce",
    utc=True
)

print("\n===== TIMESTAMP RANGE =====")

print("Earliest:", df["timestamp"].min())
print("Latest:", df["timestamp"].max())

# 9. Duplicate messages
print("\n===== DUPLICATE CHECK =====")

print("Duplicate message IDs:", df["id"].duplicated().sum())

print("\nExploration completed!")
