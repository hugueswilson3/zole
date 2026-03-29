"""
URL configuration for backend project.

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
from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.conf.urls.i18n import i18n_patterns
from django.conf import settings
from django.conf.urls.static import static

from .view import AminaDialloView, Casting_TalentView, JohnMensahView, Location_ScoutingView, Safety_SecurityView, SamuelNjorogeView, ServiceProductionView, Techinical_CrewView, about, ContactFormView as contact, contactbase, equipe, film_fixingView, index, logistic_gear, portfolio, service, service_permit, service_production, service_scouting, service_scouting

urlpatterns = [
    path('i18n/', include('django.conf.urls.i18n')),
    path('rosetta/', include('rosetta.urls')),
    path('production', include('produition.urls')), 
]
# Servir les fichiers media directement par Django (nécessaire car Nginx a été supprimé)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
urlpatterns += i18n_patterns(
    path('admin/', admin.site.urls),
    path('', index.as_view(), name='dashboard'),
    path('services/', service.as_view(), name='services'),
    path('about/', about.as_view(), name='about'),
    path('portfolio/', portfolio.as_view(), name='portfolio'),
    path('contact/', contact.as_view(), name='contact'),
    path('contactebase/', contactbase.as_view(), name='contactbase'),
    path('equipe/', equipe.as_view(), name='equipe'),
    path('service_production/', service_production.as_view(), name='service_production'),
    path('service_permit/', service_permit.as_view(), name='service_permit'),
    path('service_scouting/', service_scouting.as_view(), name='service_scouting'),
    path('service/', ServiceProductionView.as_view(), name='service'),
    path('service_film_fixingView/', film_fixingView.as_view(), name='service_film_fixingView'),
    path('service_casting_talentView/', Casting_TalentView.as_view(), name='service_casting_talent'),
    path('service_technical_crew/', Techinical_CrewView.as_view(), name='service_technical_crew'),
    path('service_safety_security/', Safety_SecurityView.as_view(), name='service_safety_security'),
    path('service_logistic_gear/', logistic_gear.as_view(), name='service_logistic_gear'),
    path('service_location_scouting/', Location_ScoutingView.as_view(), name='service_location_scouting'),
    path("team/john-mensah/", JohnMensahView.as_view(), name="john_mensah"),
    path("team/amina-diallo/", AminaDialloView.as_view(), name="amina_diallo"),
    path("team/samuel-njoroge/", SamuelNjorogeView.as_view(), name="samuel_njoroge"),


    # path(' ', include('allauth.urls')),
    # path('produiction', include('produition.urls')), 
    )