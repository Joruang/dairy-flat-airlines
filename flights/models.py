from django.db import models

class Airport(models.Model):
    code = models.CharField(max_length=4, primary_key=True)
    name = models.CharField(max_length=55)
    region = models.CharField(max_length=55)

    def __str__(self):
        return f"{self.code} - {self.name}"

class Aircraft(models.Model):
    id = models.CharField(max_length=55, primary_key=True)
    name = models.CharField(max_length=55)
    capacity = models.PositiveIntegerField()

    def __str__(self):
        return self.name

class Schedule(models.Model):
    sch_id = models.AutoField(primary_key=True)
    flight_no = models.CharField(max_length=10)
    ori = models.ForeignKey('Airport', on_delete=models.CASCADE, related_name='departures')
    dest = models.ForeignKey('Airport', on_delete=models.CASCADE, related_name='arrivals')
    depDate = models.DateTimeField()
    arrDate = models.DateTimeField()
    flightTime = models.DurationField()
    seats = models.PositiveIntegerField()
    price = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.flight_no}: {self.ori.code} -> {self.dest.code}"

class Users(models.Model):
    id = models.AutoField(primary_key=True)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    email_address = models.EmailField(max_length=100)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class Booking(models.Model):
    customer = models.ForeignKey(Users, on_delete=models.CASCADE)
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE)
    booking_reference = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return f"{self.booking_reference} - {self.customer}"