# populate the database

import os, csv
from datetime import datetime, timedelta, time, timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dairyflat_airlines.settings')
import django

django.setup()

import flights.models as models


def set_airports():
    flights_airports = [
        ('NZNE', 'North Shore Dairy Flat Airport', 'Auckland North Shore'),
        ('NZRO', 'Rotorua Airport', 'Rotorua / Bay of Plenty'),
        ('NZCI', 'Tuuta Airport', 'Chatham Islands'),
        ('NZGB', 'Claris Airport', 'Great Barrier Island'),
        ('NZTL', 'Lake Tekapo Airport', 'Mackenzie District'),
        ('YMML', 'Melbourne Airport', 'Victoria, Australia'),
    ]
    for info in flights_airports:
        print(info)
        a = models.Airport(*info)
        a.save()


def set_aircraft():
    flights_aircraft = [
        ('SJ30', 'SyberJet SJ30i', 6),
        ('SF50-A', 'Cirrus SF50', 4),  # ended up not using
        ('SF50-B', 'Cirrus SF50', 4),
        ('HJE-A', 'HondaJet Elite', 5),
        ('HJE-B', 'HondaJet Elite', 5),
    ]
    for info in flights_aircraft:
        print(info)
        a = models.Aircraft(*info)
        a.save()


def set_schedules():
    airport_timezones = {
        'NZNE': timezone(timedelta(hours=12)),  # Dairy Flat 1200
        'NZRO': timezone(timedelta(hours=12)),  # Rotorua 1200
        'NZGB': timezone(timedelta(hours=12)),  # Claris 1200    - helps for info testing, django stores utc times
        'NZTL': timezone(timedelta(hours=12)),  # Lake Tekapo 1200
        'NZCI': timezone(timedelta(hours=12, minutes=45)),  # Chatham Islands 1245
        'YMML': timezone(timedelta(hours=10)),  # Australia 1000
    }

    flights_schedules = [
        # tag, orig, dest, dep time, flight time, seats, operating days, price

        # A weekly “prestige” service to Melbourne using the SyberJet aircraft
        ('ZZ100', 'NZNE', 'YMML', time(9, 30), timedelta(hours=3, minutes=30), 6, (4,), 350),
        ('ZZ101', 'YMML', 'NZNE', time(15, 30), timedelta(hours=3, minutes=5), 6, (6,), 350),

        # A shuttle service to Rotorua
        ('ZZ200', 'NZNE', 'NZRO', time(6, 30), timedelta(hours=1), 4, (0, 1, 2, 3, 4), 120),
        ('ZZ201', 'NZRO', 'NZNE', time(7, 45), timedelta(hours=1), 4, (0, 1, 2, 3, 4), 120),
        ('ZZ202', 'NZNE', 'NZRO', time(16, 30), timedelta(hours=1), 4, (0, 1, 2, 3, 4), 120),
        ('ZZ203', 'NZRO', 'NZNE', time(18, 0), timedelta(hours=1), 4, (0, 1, 2, 3, 4), 120),

        # A three times weekly service to Claris airport in Great Barrier Island
        ('ZZ300', 'NZNE', 'NZGB', time(9, 0), timedelta(hours=1, minutes=15), 4, (0, 2, 4), 150),
        ('ZZ301', 'NZGB', 'NZNE', time(9, 0), timedelta(hours=1, minutes=15), 4, (1, 3, 5), 150),

        # A twice weekly service to Tuuta Airport in the Chatham Islands
        ('ZZ400', 'NZNE', 'NZCI', time(12, 0), timedelta(hours=2, minutes=30), 5, (1, 4), 250),
        ('ZZ401', 'NZCI', 'NZNE', time(12, 0), timedelta(hours=2, minutes=15), 5, (2, 5), 250),

        # A weekly service to Lake Tekapo
        ('ZZ500', 'NZNE', 'NZTL', time(12, 0), timedelta(hours=1, minutes=45), 5, (0,), 200),
        ('ZZ501', 'NZTL', 'NZNE', time(12, 0), timedelta(hours=1, minutes=45), 5, (1,), 200),
    ]

    startdate = datetime(2025, 5, 31)
    enddate = startdate + timedelta(days=100) # 3 months

    currentdate = startdate
    while currentdate < enddate: # loop to insert the days
        weekday = currentdate.weekday()

        for flight in flights_schedules:
            flight_no, ori_code, dest_code, dep_time, flight_duration, seats, operating_days, price = flight

            if weekday in operating_days:
                origin_tz = airport_timezones[ori_code]
                dest_tz = airport_timezones[dest_code]

                dep_datetime_local = datetime.combine(currentdate.date(), dep_time, tzinfo=origin_tz)
                arr_datetime_utc = dep_datetime_local.astimezone(timezone.utc) + flight_duration
                arr_datetime_local = arr_datetime_utc.astimezone(dest_tz)

                print(
                    f"{flight_no} | {ori_code} -> {dest_code} | "
                    f"Dep: {dep_datetime_local.strftime('%Y-%m-%d %H:%M %Z')} | "  # testing purposes
                    f"Arr: {arr_datetime_local.strftime('%Y-%m-%d %H:%M %Z')} | "
                    f"Price: ${price}"
                )

                schedule = models.Schedule(
                    flight_no=flight_no,
                    ori=models.Airport.objects.get(code=ori_code),
                    dest=models.Airport.objects.get(code=dest_code),
                    depDate=dep_datetime_local,
                    arrDate=arr_datetime_local,
                    flightTime=flight_duration,
                    seats=seats,
                    price=price
                )
                schedule.save()

        currentdate += timedelta(days=1)


def set_users():
    csv_path = 'randomnames.csv'

    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        count = 0
        for row in reader:
            if count >= 100: # made it the first 100 users
                break
            _, _, first_name, last_name, _, email_address = row

            user = models.Users(
                first_name=first_name,
                last_name=last_name,
                email_address=email_address
            )
            user.save()

            count += 1

set_aircraft()
set_airports()
set_schedules()
set_users()
