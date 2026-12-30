import math
import re
import pandas as pd
import datetime as dt
import os
import sys
from openpyxl import load_workbook

# ------------------------------------------------------------
# File Paths
# ------------------------------------------------------------

#DATA_DIR = "/home/pi/data/tests/rain"
DATA_DIR = "/Users/Tori/Desktop/work_stuff/calculate_rim/rainfall_data"

#workbook_path = '3d_paws/data/rainfall/'
workbook_path = 'C:/Users/Tori/Desktop/work_stuff/rim_calculations.xlsx'

# ------------------------------------------------------------
# Variables
# ------------------------------------------------------------

min_grams_per_tip = 5
max_grams_per_tip = 7.5
min_ml_per_tip = 5
max_ml_per_tip = 7.5
h = 0.2  # Rainfall depth per tip (mm)

date_of_calculation = dt.date.today()

# ------------------------------------------------------------
# USER INPUT: Request device ID, Operator, and Volume per Tip for left and right side. Calculates percent difference
# ------------------------------------------------------------

while True:
    print("What is your device id?")
    device_id = input()

    if device_id == '':
        print("No input detected.")

    else:
        break

while True:
    print("Who is the operator?")
    operator = input()

    if operator == '':
        print("No input detected.")

    else:
        break

while True:
    try:
        print("What is your calculated average volume per tip in mL on the left side? Ideal values are between 5.5-6.5 mL.")
        left_volume_per_tip = float(input())

        if left_volume_per_tip <= 0:
            print("Average volume per tip must be greater than 0.")

        elif not (min_ml_per_tip <= left_volume_per_tip <= max_ml_per_tip):
            print(f"Warning: {left_volume_per_tip:.2f}mL per tip is outside the expected {min_ml_per_tip}-{max_ml_per_tip}mL range.")
            sys.exit(1)

        else:
            break
        
    except ValueError:
        print("Please enter a valid number.")

while True:
    try:
        print("What is your calculated average volume per tip in mL on the right side? Ideal values are between 5.5-6.5 mL.")
        right_volume_per_tip = float(input())

        if right_volume_per_tip <= 0:
            print("Average volume per tip must be greater than 0.")

        elif not (min_ml_per_tip <= right_volume_per_tip <= max_ml_per_tip):
            print(f"Warning: {right_volume_per_tip:.2f}mL per tip is outside the expected {min_ml_per_tip}-{max_ml_per_tip}mL range.")
            sys.exit(1)

        else:
            break

    except ValueError:
        print("Please enter a valid number.")

#Percent difference is the difference divided by the average of the two sides of the bucket.
percent_difference = abs(left_volume_per_tip - right_volume_per_tip) / ((left_volume_per_tip + right_volume_per_tip) / 2) * 100 
percent_difference = round(percent_difference, 2)

if percent_difference >= 5:
    print(f"Warning: left and right buckets differe by {percent_difference}%. Rebalance the bucket before calibrating.")

# ------------------------------------------------------------
# FUNCTION: Request and validate dates
# ------------------------------------------------------------

def get_date(prompt, minimum_date=None):

    while True:
        date_input = input(prompt)

        try:
            # Require exact YYYY-MM-DD format
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_input):
                raise ValueError

            # Validate actual calendar date
            date_obj = dt.datetime.strptime(
                date_input, "%Y-%m-%d"
            ).date()

            if minimum_date is not None and date_obj < minimum_date:
                print("End date cannot be before start date. Please re-enter the date.")
                continue

            # Construct file path
            file_path = (
                f"{DATA_DIR}/rain_{date_obj.strftime('%Y_%m_%d')}.dat"
            )

            # Read file
            df_date = pd.read_csv(
                file_path,
                sep=r"\s+",
                names=["Date", "Rainfall"]
            )

            return date_obj, df_date

        except ValueError:
            print("Invalid date. Please enter the date as YYYY-MM-DD.")

        except FileNotFoundError:
            print("File not found.")

# ------------------------------------------------------------
# FUNCTION: Request and validate times
# ------------------------------------------------------------

def get_time(prompt, date_obj, df, minimum_position=None, pick='first'):

    while True:
        time_input = input(prompt)

        try:
            # Require exact HH:MM format
            if not re.fullmatch(r"\d{2}:\d{2}", time_input):
                raise ValueError

            # Validate actual time
            dt.datetime.strptime(time_input, "%H:%M")

            # Find first dataframe entry matching date and HH:MM
            search_string = (
                f"{date_obj.strftime('%Y-%m-%d')}_{time_input}"
            )

            matches = df.index[
                df["Date"].astype(str).str.startswith(search_string)
            ]

            if len(matches) == 0:
                print("Time not found. Please re-enter the time.")
                continue

            # Select first matching record
            position = matches[0] if pick == "first" else matches[-1]

            # Ensure end time is not before start time
            if minimum_position is not None and position < minimum_position:
                print("End time cannot be before start time. Please re-enter the time.")
                continue

            return search_string, position

        except ValueError:
            print("Invalid time. Please enter the time as HH:MM.")


# ------------------------------------------------------------
# REQUEST START AND END DATES
# ------------------------------------------------------------

while True:
    start_date, df1 = get_date(
        "What is your start date? Enter as YYYY-MM-DD: "
    )

    end_date, df2 = get_date(
        "What is your end date? Enter as YYYY-MM-DD: ",
        minimum_date=start_date
    )

    #Read every day's file from the start date to the end date
    dfs = []
    missing = None
    for d in pd.date_range(start_date, end_date):
        path = f"{DATA_DIR}/rain_{d.strftime('%Y_%m_%d')}.dat"
        try:
            df_day = pd.read_csv(
            path,
            sep=r"\s+",
            names=["Date", "Rainfall"]
        )

            dfs.append(df_day)

        except FileNotFoundError:
            missing = path
            print(f"File not found. {path}")
            break

    if missing is None:
        df = pd.concat(dfs, ignore_index=True)
        break

    else:
        print(f"Cannot find {missing}.")

# ------------------------------------------------------------
# REQUEST START TIME
# ------------------------------------------------------------

start_date_and_time, df_start_row = get_time(
    "What is your start time? Enter as HH:MM - ",
    start_date,
    df
)

# ------------------------------------------------------------
# REQUEST END TIME
# ------------------------------------------------------------

end_date_and_time, df_end_row = get_time(
    "What is your end time? Enter as HH:MM - ",
    end_date,
    df,
    minimum_position=df_start_row,
    pick = 'last'
)

# ------------------------------------------------------------
# SELECT DATA BETWEEN START AND END TIMES
# ------------------------------------------------------------

# Include both the start and end records
df_select = df.iloc[df_start_row:df_end_row + 1].copy()

# ------------------------------------------------------------
# CALCULATE TOTAL RAINFALL
# ------------------------------------------------------------

rainfall_sum = df_select["Rainfall"].sum()
num_tips = int(round(rainfall_sum / h))

if rainfall_sum == 0:
    print("No rainfall found.")
    raise SystemExit

# ------------------------------------------------------------
# REQUEST BUCKET WEIGHTS
# ------------------------------------------------------------

while True:
    while True:
        try:
            bucket_and_water_weight = float(
                input("What is your bucket + water weight (g)? ")
            )
            if bucket_and_water_weight <= 0:
                print("Bucket + water weight must be greater than 0.")

            else:
                break
        
        except ValueError:
            print("Please enter a valid number.")


    while True:
        try:
            empty_bucket_weight = float(
                input("What is your empty bucket weight (g)? ")
            )
            if empty_bucket_weight <= 0:
                print("Empty bucket weight must be greater than 0.")
            else:
                break
        except ValueError:
            print("Please enter a valid number.")

    global water_weight 
    water_weight = bucket_and_water_weight - empty_bucket_weight

    if water_weight <= 0:
        print("The water weight must be more than zero: check the two weights.")

    elif (water_weight < 500 and water_weight > 0):
        print("Warning: less than 500g of water. Collect more tips for a reliable radius.")
        raise SystemExit

    else:
        break

# ------------------------------------------------------------
# CALCULATE AVERAGE RATE
# ------------------------------------------------------------

start_dt = dt.datetime.strptime(start_date_and_time, "%Y-%m-%d_%H:%M")
end_dt = dt.datetime.strptime(end_date_and_time, "%Y-%m-%d_%H:%M")
hours = (end_dt - start_dt).total_seconds() / 3600
avg_rate = num_tips * h / hours if hours > 0 else float("nan")

# ------------------------------------------------------------
# CALCULATE RADIUS
# ------------------------------------------------------------

grams_per_tip = water_weight / num_tips

if not (min_grams_per_tip <= grams_per_tip <= max_grams_per_tip):
    print(f"Warning: {grams_per_tip:.2f}g per tip is outside the expected {min_grams_per_tip}-{max_grams_per_tip}g range.")
    sys.exit(1)

water_density = 0.998

volume = grams_per_tip / water_density * 1000 

radius = math.sqrt(volume / (math.pi * h))

# ------------------------------------------------------------
# OUTPUT
# ------------------------------------------------------------

print("\n--------------------------------")
print("Rainfall calculation complete!")
print("--------------------------------")

print(f"Number of tips: {num_tips}")
print(f"Water weight: {water_weight:.2f} g")
print(f"Grams per tip: {grams_per_tip:.3f} g")
print(f"Volume per tip: {volume:.3f} mm^3")
print(f"Calculated radius: {radius:.3f} mm")

# ------------------------------------------------------------
# APPEND WORKBOOK FILE WITH VALUES
# ------------------------------------------------------------

dictionary = dict(
            A = device_id, 
            C = operator,
            E = str(date_of_calculation),
            H = str(left_volume_per_tip),
            M = str(right_volume_per_tip),
            R = str(percent_difference),
            W = str(start_date_and_time), 
            AA = str(end_date_and_time),  
            AE = str(rainfall_sum), 
            AH = str(avg_rate),
            AK = str(num_tips), 
            AN = str(empty_bucket_weight),
            AR = str(water_weight), 
            AU = str(grams_per_tip),
            AX = str(volume), 
            BA = str(radius))

wb = load_workbook(workbook_path)
ws = wb.active

header_rows = 1

# First row below the headers where column A is empty
target_row = next(
    (r for r in range(header_rows + 1, ws.max_row + 1) if ws.cell(r=r, column=1).value is None),
    ws.max_row + 1,
)

for col, value in dictionary.items():
    ws[f"{col}{target_row}"] = value

wb.save(workbook_path)