import pandas as pd

# 🔹 Load Excel file
file_path = "clean_data.xlsx"
df = pd.read_excel(file_path)

# 🔹 Show basic info
print("\n✅ FILE LOADED SUCCESSFULLY")
print("Total Rows:", len(df))
print("Total Columns:", len(df.columns))
print("Columns:", list(df.columns))

# 🔹 Show first & last data
print("\n🔹 FIRST 5 ROWS:\n")
print(df.head())

print("\n🔹 LAST 5 ROWS:\n")
print(df.tail())

# 🔹 Show random data
print("\n🔹 RANDOM 5 ROWS:\n")
print(df.sample(5))

# 🔹 Show FULL DATA (⚠️ large output)
show_all = input("\nDo you want to print FULL data? (yes/no): ").lower()

if show_all == "yes":
    pd.set_option('display.max_rows', None)
    pd.set_option('display.max_columns', None)
    print("\n🔹 FULL DATA:\n")
    print(df)

# 🔹 Save as CSV (faster to open)
save_csv = input("\nDo you want to save as CSV? (yes/no): ").lower()

if save_csv == "yes":
    df.to_csv("clean_data.csv", index=False)
    print("✅ CSV file saved as clean_data.csv")

# 🔹 Simple search/filter
search = input("\nEnter material to filter (Gold/Silver/Iron/Wood or press Enter to skip): ").title()

if search:
    result = df[df['Material'] == search]
    print(f"\n🔍 Showing data for Material = {search}\n")
    print(result.head(20))  # show top 20 results

# 🔹 Done
print("\n✅ DONE")