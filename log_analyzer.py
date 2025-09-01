import pandas as pd
import matplotlib.pyplot as plt

# Load feeder log
try:
    df = pd.read_csv("feeder_log.csv")
except FileNotFoundError:
    print("❌ No log file found. Run the feeder first to generate logs.")
    exit()

print("✅ Log file loaded successfully!")
print(df.head())

# Summary stats
print("\n--- Summary ---")
print("Total Entries:", len(df))
print("Feeds Dispensed:", len(df[df['action'] == 'FEED']))
print("Idle Detections:", len(df[df['prediction'] == 'idle']))
print("Active Detections:", len(df[df['prediction'] == 'active']))
print("No Pet Detections:", len(df[df['prediction'] == 'no_pet']))

# Visualization 1: Bar chart of actions
plt.figure(figsize=(6,4))
df['action'].value_counts().plot(kind='bar', color=['green', 'red'])
plt.title("Feed vs No Feed Actions")
plt.xlabel("Action")
plt.ylabel("Count")
plt.show()

# Visualization 2: Timeline of events
plt.figure(figsize=(10,5))
df['timestamp'] = pd.to_datetime(df['timestamp'])
plt.plot(df['timestamp'], df['prediction'], 'o-', label="Predictions")
plt.title("Pet Activity Timeline")
plt.xlabel("Time")
plt.ylabel("Prediction")
plt.xticks(rotation=45)
plt.legend()
plt.tight_layout()
plt.show()
