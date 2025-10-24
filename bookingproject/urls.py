"""
URL configuration for bookingproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from appointments.views import home, book_page, api_slots, book_submit, thanks
from django.shortcuts import render

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path("book/", book_page, name="book_page"),
    path("api/slots/", api_slots, name="api_slots"),
    path("book/submit/", book_submit, name="book_submit"),
    path("thanks/", thanks, name="thanks"),
]
