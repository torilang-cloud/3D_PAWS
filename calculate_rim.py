import math
import re
import pandas as pd
import datetime as dt


# ------------------------------------------------------------
# FUNCTION: Request and validate dates
# ------------------------------------------------------------

DATA_DIR = "/home/pi/data/tests/rain"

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

def get_time(prompt, date_obj, df, minimum_position=None):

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
                f"{date_obj.strftime('%Y-%m-%d')}_{time_input}:"
            )

            matches = df.index[
                df["Date"].astype(str).str.startswith(search_string)
            ]

            if len(matches) == 0:
                print("Time not found. Please re-enter the time.")
                continue

            # Select first matching record
            position = matches[0]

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
            dfs.append(pd.read_csv(path, sep=r"\s+", names=["Date", "Rainfall"]))
        except FileNotFoundError:
            missing = path
            print("File not found. {path}")
        break

    if missing is None:
        df = pd.concat(dfs, ignore_index=True)
        break
    break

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
    minimum_position=df_start_row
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

if rainfall_sum == 0:
    print("No rainfall found.")
    raise SystemExit

else:
    h = 0.2  # Rainfall depth per tip (mm)
    num_tips = int(round(rainfall_sum / h))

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

            elif (water_weight <= 500 and water_weight > 0):
                print("Warning: less than 500g of water. Collect more tips for a reliable radius.")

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
        print("The water weight must be more than zero: check the two weight.")

    else:
        break


# ------------------------------------------------------------
# CALCULATE RADIUS
# ------------------------------------------------------------

grams_per_tip = water_weight / num_tips

volume = grams_per_tip * 1000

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