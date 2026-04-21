import pandas as pd

# Create a DataFrame
data = {
    "Name": ["Ajith", "Rahul", "Sneha", "Priya"],
    "Age": [21, 22, 20, 23],
    "City": ["Bengaluru", "Mumbai", "Delhi", "Chennai"]
}

df = pd.DataFrame(data)

# Display DataFrame
print("Original DataFrame:")
print(df)

# Show first 2 rows
print("\nFirst 2 Rows:")
print(df.head(2))

# Filter rows where Age > 21
print("\nPeople with Age > 21:")
print(df[df["Age"] > 21])

# Add new column
df["Status"] = ["Student", "Employee", "Student", "Employee"]

print("\nUpdated DataFrame:")
print(df)

# Save to CSV
df.to_csv("students.csv", index=False)
print("\nCSV file saved as students.csv")