

from datetime import datetime, timedelta
import ast

# ==================================
# POWERWATCH - ELECTRICITY TRACKER
# ==================================

records = []


# 1. CALCULATE ELECTRICITY BILL

def calculate_bill(units):

    if units <= 100:
        rate = 3
        status = "Normal Consumption"

    elif units <= 200:
        rate = 5
        status = "Moderate Consumption"

    else:
        rate = 7
        status = "High Consumption"

    bill = units * rate

    return bill, status


# 2. SAVE RECORDS TO FILE

def save_records():

    try:
        with open("powerwatch.txt", "w") as file:

            for record in records:
                file.write(str(record) + "\n")

        print("Records Saved Successfully")

    except OSError:
        print("Unable to Save Records")


# 3. LOAD PREVIOUS RECORDS

def load_records():

    try:
        with open("powerwatch.txt", "r") as file:

            for line in file:

                try:
                    record = ast.literal_eval(line.strip())

                    if not isinstance(record, dict):
                        continue

                    required_keys = [
                        "date", "previous", "current",
                        "units", "bill", "status"
                    ]

                    if not all(key in record for key in required_keys):
                        continue

                    datetime.strptime(record["date"], "%d-%m-%Y")

                    if not all(
                        type(record[key]) == int
                        for key in ["previous", "current", "units", "bill"]
                    ):
                        continue

                    if record["previous"] < 0:
                        continue

                    if record["current"] < record["previous"]:
                        continue

                    if record["units"] != record["current"] - record["previous"]:
                        continue

                    if any(old["date"] == record["date"] for old in records):
                        continue

                    records.append(record)

                except (ValueError, SyntaxError, TypeError):
                    print("Skipping an Invalid File Record")

        print("Previous Records Loaded:", len(records))

    except FileNotFoundError:
        print("No Previous Records Found. Starting New.")

    except OSError:
        print("Unable to Read Records")


# 4. ADD ELECTRICITY RECORD

def add_record():

    date = input("Enter Date (DD-MM-YYYY): ")

    try:
        datetime.strptime(date, "%d-%m-%Y")
    except ValueError:
        print("Invalid Date Format")
        return

    for record in records:
        if record["date"] == date:
            print("Record Already Exists")
            return

    try:
        previous = int(input("Enter Previous Reading: "))
        current = int(input("Enter Current Reading: "))

        if previous < 0 or current < 0:
            print("Negative Readings Not Allowed")

        elif current < previous:
            print("Invalid Meter Reading")

        else:
            units = current - previous

            bill, status = calculate_bill(units)

            record = {
                "date": date,
                "previous": previous,
                "current": current,
                "units": units,
                "bill": bill,
                "status": status
            }

            records.append(record)

            print("\nRecord Added Successfully")
            print("Units:", units)
            print("Bill: Rs.", bill)
            print("Status:", status)

            save_records()

    except ValueError:
        print("Please Enter Numbers Only")


# 5. VIEW ALL RECORDS

def view_records():

    if len(records) == 0:
        print("No Records Available")
        return

    for record in records:

        print("\n-------------------------")
        print("Date:", record["date"])
        print("Previous Reading:", record["previous"])
        print("Current Reading:", record["current"])
        print("Units:", record["units"])
        print("Bill: Rs.", record["bill"])
        print("Status:", record["status"])


# 6. WEEKLY REPORT

def weekly_report():

    today = datetime.today().date()
    start_date = today - timedelta(days=6)

    total = 0
    count = 0

    for record in records:

        record_date = datetime.strptime(
            record["date"], "%d-%m-%Y"
        ).date()

        if start_date <= record_date <= today:

            total = total + record["units"]
            count = count + 1

    if count > 0:

        average = total / count

        print("\n===== WEEKLY REPORT =====")
        print("Total Consumption:", total)
        print("Average Per Recorded Day:", round(average, 2))

    else:
        print("No Records Found for Last 7 Days")


# 7. MONTHLY REPORT

def monthly_report():

    month = input("Enter Month (MM): ")
    year = input("Enter Year (YYYY): ")

    if not month.isdigit() or not 1 <= int(month) <= 12:
        print("Invalid Month")
        return

    if not year.isdigit() or len(year) != 4:
        print("Invalid Year")
        return

    month = month.zfill(2)

    total = 0
    count = 0

    for record in records:

        record_date = datetime.strptime(
            record["date"], "%d-%m-%Y"
        )

        if (record_date.strftime("%m") == month
                and record_date.strftime("%Y") == year):

            total = total + record["units"]
            count = count + 1

    if count > 0:

        average = total / count

        print("\n===== MONTHLY REPORT =====")
        print("Total Consumption:", total)
        print("Average Per Recorded Day:", round(average, 2))

    else:
        print("No Records Found")


# 8. SEARCH RECORD

def search_record():

    search_date = input("Enter Date to Search: ")

    try:
        datetime.strptime(search_date, "%d-%m-%Y")
    except ValueError:
        print("Invalid Date Format")
        return

    for record in records:

        if record["date"] == search_date:

            print("\nRecord Found!")
            print(record)
            return

    print("Record Not Found")


# 9. DELETE RECORD

def delete_record():

    delete_date = input("Enter Date to Delete: ")

    try:
        datetime.strptime(delete_date, "%d-%m-%Y")
    except ValueError:
        print("Invalid Date Format")
        return

    for record in records:

        if record["date"] == delete_date:

            records.remove(record)

            print("Record Deleted Successfully")
            save_records()
            return

    print("Record Not Found")


# 10. UPDATE RECORD

def update_record():

    update_date = input("Enter Date to Update: ")

    try:
        datetime.strptime(update_date, "%d-%m-%Y")
    except ValueError:
        print("Invalid Date Format")
        return

    for record in records:

        if record["date"] == update_date:

            try:
                new_current = int(
                    input("Enter New Current Reading: ")
                )

                if new_current < 0:
                    print("Negative Reading Not Allowed")
                    return

                elif new_current < record["previous"]:
                    print("Invalid Meter Reading")
                    return

                units = new_current - record["previous"]

                bill, status = calculate_bill(units)

                record["current"] = new_current
                record["units"] = units
                record["bill"] = bill
                record["status"] = status

                print("Record Updated Successfully")
                save_records()
                return

            except ValueError:
                print("Please Enter Numbers Only")
                return

    print("Record Not Found")


# 11. PREDICT NEXT BILL

def predict_bill():

    if len(records) == 0:
        print("No Previous Records Available")
        return

    sorted_records = sorted(
        records,
        key=lambda record: datetime.strptime(
            record["date"], "%d-%m-%Y"
        ),
        reverse=True
    )

    latest_records = sorted_records[:3]

    total = 0

    for record in latest_records:
        total = total + record["units"]

    average = total / len(latest_records)

    predicted_units = round(average)

    predicted_bill, status = calculate_bill(predicted_units)

    print("\n===== BILL PREDICTION =====")
    print("Records Considered:", len(latest_records))
    print("Average Consumption:", round(average, 2))
    print("Predicted Units:", predicted_units)
    print("Predicted Bill: Rs.", predicted_bill)
    print("Consumption Status:", status)


# 12. HIGH CONSUMPTION ALERT

def high_consumption_alert():

    if len(records) == 0:
        print("No Records Available")
        return

    found = False

    for record in records:

        if record["units"] > 200:

            print("\nHIGH CONSUMPTION ALERT!")
            print("Date:", record["date"])
            print("Units:", record["units"])

            found = True

    if found == False:
        print("No High Consumption Records Found")


# ==================================
# MAIN PROGRAM
# ==================================

load_records()

while True:

    print("\n========== POWERWATCH ==========")
    print("1. Add Electricity Reading")
    print("2. View All Records")
    print("3. Weekly Consumption Report")
    print("4. Monthly Consumption Report")
    print("5. Save Records")
    print("6. Search Record")
    print("7. Delete Record")
    print("8. Update Record")
    print("9. Predict Next Bill")
    print("10. High Consumption Alert")
    print("11. Exit")

    try:
        choice = int(input("Enter Your Choice: "))

        if choice == 1:
            add_record()

        elif choice == 2:
            view_records()

        elif choice == 3:
            weekly_report()

        elif choice == 4:
            monthly_report()

        elif choice == 5:
            save_records()

        elif choice == 6:
            search_record()

        elif choice == 7:
            delete_record()

        elif choice == 8:
            update_record()

        elif choice == 9:
            predict_bill()

        elif choice == 10:
            high_consumption_alert()

        elif choice == 11:
            save_records()
            print("Thank You for Using PowerWatch!")
            break

        else:
            print("Please Select a Valid Option")

    except ValueError:
        print("Please Enter a Number")





















