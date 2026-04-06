from django.contrib import admin
from .models import Client, Freelancer

# Freelancer-a register pannikalam
admin.site.register(Freelancer)

# Client-ukku customization oda register pannuvom
class ClientAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "company", "contact")

admin.site.register(Client, ClientAdmin)