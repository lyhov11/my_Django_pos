from django.shortcuts import render, get_object_or_404


def wheeltimer(request):
    return render(request, 'wheeltimer/wheeltimer.html', { })