from django.urls import path
from.import views

urlpatterns =[
    path("",views.home,name='home'),
    path('login/',views.login,name='login'),
    path('freelancer/',views.freelancer,name='freelancer'),
    path('client/',views.client,name='client'),
    path('freelancerlogin/',views.freelancerlogin,name='freelancerlogin'),
    path('otp/',views.otp,name='otp'),
    path('reset/',views.reset,name='reset'),
    path('clientlogin/',views.clientlogin,name='clientlogin'),
    path('dashboardf/',views.dashboardf,name='dashboardf'),
    path('edit_f/',views.edit_f,name='edit_f'),
    path('edit_c',views.edit_c,name='edit_c'),
    path('dashboardc/',views.dashboardc,name='dashboardc'),
    path('explore/',views.explore,name='explore'),
    path('update-project-status/<int:id>/', views.update_project_status, name='update_project_status'),
]