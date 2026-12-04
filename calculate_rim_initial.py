import math
import re
import pandas as pd
import os
import glob


"""
folder_path = 'rainfall_data'
files = glob.glob(os.path.join(folder_path, "*.dat"))

dfs = []

for file in files:
    data = pd.read_csv(file, delimiter = ' ', names = ["Date", "Rainfall"])
    dfs.append(data)
    global df
    df = pd.concat(dfs, ignore_index = True)
"""


while True: 
    while True:
        print('What is your start date? Enter as YYYY-MM-DD')
        start_date = input()
        global date_pattern
        date_pattern = r"[\d]{4}-[\d]{2}-[\d]{2}" 
        if re.match(date_pattern, start_date):
            break
        else:
            print('Correct format not detected.')

    parse_start_date = re.split(r"-",start_date)
    global start_year, start_month, start_day
    start_year, start_month, start_day = parse_start_date[0], parse_start_date[1], parse_start_date[2]

    while True:
        print('What is your end date? Enter as YYYY-MM-DD')
        end_date = input()

        if re.match(date_pattern, end_date):
            break
        else:
            print('Correct format not detected.')

    parse_end_date = re.split(r"-",end_date)
    global end_year, end_month, end_day
    end_year, end_month, end_day = parse_end_date[0], parse_end_date[1], parse_end_date[2]

    try: 

        global start_file_path
        start_file_path = f"rainfall_data/rain_{start_year}_{start_month}_{start_day}.dat"
        global end_file_path
        end_file_path = f"rainfall_data/rain_{end_year}_{end_month}_{end_day}.dat"

        if start_file_path == end_file_path:
            global df
            df = pd.read_csv(start_file_path, delimiter = ' ', names = ['Date', 'Rainfall'])
            pd.to_datetime(df['Date'], format = '%Y-%m-%d_%H:%M:%S')

        else:
            df1 = pd.read_csv(start_file_path, delimiter = ' ', names = ['Date', 'Rainfall'])
            df2 = pd.read_csv(end_file_path, delimiter = ' ', names = ['Date', 'Rainfall'])
            df = pd.concat([df1, df2])
            pd.to_datetime(df['Date'], format = '%Y-%m-%d_%H:%M:%S')
            df_temp = df.iloc[1:15]
            print(df_temp)

        break

    except FileNotFoundError:

        print("File not found. Please re-enter start and end date.")

########################################################################################################################

while True:
    while True:
        print('What is your start time? Enter seconds exactly as shown. Example: 10:00:0 or 10:00:10.')
        start_time = input()
        global hourly_pattern
        hourly_pattern = r"[\d]{2}:[\d]{2}:[\d]{2}" 

        if re.match(hourly_pattern, start_time):
            parse_start_time = re.split(r":",start_time)
            global start_hour, start_minute, start_second
            start_hour, start_minute, start_second = parse_start_time[0], parse_start_time[1], parse_start_time[2]

            global start_date_and_time
            start_date_and_time = f"{start_year}-{start_month}-{start_day}_{start_hour}:{start_minute}:{start_second}"

            if start_date_and_time in df.values :
                break

            else:
                print("Start time not found.")

        else:
            print("Correct format not detected.")



    while True:
        print('What is your end time? Enter seconds exactly as shown. Example: 10:00:0 or 10:00:10.')
        end_time = input()

        if re.match(hourly_pattern, end_time):
            parse_end_time = re.split(r":",end_time)
            global end_hour, end_minute, end_second
            end_hour, end_minute, end_second = parse_end_time[0], parse_end_time[1], parse_end_time[2]   

            global end_date_and_time
            end_date_and_time = f"{end_year}-{end_month}-{end_day}_{end_hour}:{end_minute}:{end_second}"

            if end_date_and_time in df.values :
                break

            else:
                print("End time not found.")

        else:
            print("Correct format not detected.")

    break


######################################################################################################################


df_start_row = df[df['Date'].str.contains(start_date_and_time)].index.astype(int)[0]
df_end_row = df[df['Date'].str.contains(end_date_and_time)].index.astype(int)[0]

print(df_start_row, df_end_row)

df_select = df.iloc[df_start_row:df_end_row]
print(df_select.info)
print(df_select)

rainfall_sum = df_select['Rainfall'].sum()

h = 0.2
num_tips = rainfall_sum/h

print('What is your bucket + water weight (g)?')
bucket_and_water_weight = int(input())

print('What is your empty bucket weight?')
empty_bucket_weight = int(input())

water_weight = bucket_and_water_weight - empty_bucket_weight

grams_per_tip = water_weight / num_tips 

volume = grams_per_tip * 1000
radius = math.sqrt(volume/(math.pi*h))

print('Your radius is ', radius) 