from django.shortcuts import render, get_object_or_404, redirect
from datetime import datetime
from .models import Airport, Schedule, Users, Booking
import random, string

def home(request):
    return render(request, 'index.html', {})

def search_flights(request):
    airports = Airport.objects.all() # gets all airport objects for the dropdown menus
    schedules = []
    error = None

    origin = request.GET.get('origin') # get request to get the users inputted origin alongside
    destination = request.GET.get('destination') # destination
    start_date = request.GET.get('start_date') # start date
    end_date = request.GET.get('end_date') # end date

    print("Origin code:", origin)           #testing purposes
    print("Destination code:", destination)
    print("Start date:", start_date)
    print("End date:", end_date)

    if origin and destination and start_date and end_date:  # all fields must be inputted
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")  # datetime objects formatted y/m/d
            end = datetime.strptime(end_date, "%Y-%m-%d")

            if start > end:                                   # error if the user inputs end date before start
                error = "Start date must be before end date."
            else:
                schedules = Schedule.objects.filter(   # now we filter all the scheudle objects
                    depDate__date__gte=start,  # ORM so depDate is our model depature, date is ORM lookup gte is >=
                    depDate__date__lte=end, # same here but <= so we are filtering between the dates the user inputted
                    ori__code=origin, # only get the user inputted origin code
                    dest__code=destination, # same here for destination
                ).order_by('depDate')

        except ValueError:  # error handling
            error = "Invalid date format."

 # renders page based on get request, if no errors continue
    return render(request, 'searchflight.html', {
        'airports': airports,
        'schedules': schedules,
        'error': error,
        'search_params': {
            'start_date': start_date,
            'end_date': end_date,
            'origin': origin,
            'destination': destination,
        }
    })

def book_flight(request):
    if request.method == "POST": # form was submitted so post
        flight_num = request.POST.get("selected_flight") # retrieves "selected_flight" value="{{ schedule.sch_id }} which is the sch_id for the flight

        schedule = get_object_or_404(Schedule, pk=flight_num) # fetches the schedule object that matches the flight num else 404

        chars = string.ascii_uppercase + string.digits
        booking_reference = ''.join(random.choices(chars, k=8)) # randomly generated booking reference

        context = {
            "schedule": schedule, # passing through sch and booking references
            "booking_reference": booking_reference,
        }
        return render(request, "confirmbooking.html", context) #renders confirm html

def confirm_booking(request):
    if request.method == "POST":
        email = request.POST.get("email") # grabs the email they inserted
        schedule_id = request.POST.get("schedule_id") # grabs schd id again
        print("schedule_id from POST:", schedule_id) # testing purposes
        booking_reference = request.POST.get("booking_reference") # gets the booking reference

        schedule = get_object_or_404(Schedule, sch_id=schedule_id) # fetches the flight again from db

        if schedule.seats <= 0: # if no avaliable seats return error
            return render(request, 'confirmbooking.html', {
                'schedule': schedule,
                'booking_reference': booking_reference,
                'error': "Sorry, no seats are available on this flight.",
            })

        try: # if the email address they entered doesn't exist within the users database, return error
            customer = Users.objects.get(email_address=email)
        except Users.DoesNotExist:
            return render(request, 'confirmbooking.html', {
                'schedule': schedule,
                'booking_reference': booking_reference,
                'error': "Email not found. Please enter a registered email.",
            })

        Booking.objects.create(  #if not create a booking object table with customer email, flight schd and booking ref
            customer=customer,
            schedule=schedule,
            booking_reference=booking_reference
        )

        schedule.seats -= 1 # remove seat and save sch
        schedule.save()

# renders page
        return render(request, 'bookingsucessfull.html', {
            'booking_reference': booking_reference
        })


def booking_success(request):
    return render(request, 'bookingsucessfull.html')


def cancel_booking(request):
    if request.method == "POST":
        email = request.POST.get("email") # gets the users email they entered
        if 'cancel' in request.POST:
            booking_id = request.POST.get("booking_id") # filters the booking id, grabs the booking id and deletes them
            Booking.objects.filter(id=booking_id).delete()
            return redirect('cancel_booking') # redirect back to same page

        try:
            customer = Users.objects.get(email_address=email) # grabs the object email address, then matches
        except Users.DoesNotExist: # if fail error
            return render(request, 'cancelbooking.html', {'error': "Email not found."})

        bookings = Booking.objects.filter(customer=customer).select_related('schedule', 'schedule__ori', # customer email matches shows all the bookings they have made
                                                                            'schedule__dest')

        return render(request, 'cancelbooking.html', {'bookings': bookings, 'email': email})

    return render(request, 'cancelbooking.html')

