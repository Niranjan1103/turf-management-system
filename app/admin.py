from django.contrib import admin
from .models import Turf, TurfOwner, Booking, Payment

@admin.register(Turf)
class TurfAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'price_per_hour')
    
@admin.register(TurfOwner)
class TurfOwnerAdmin(admin.ModelAdmin):
    list_display = ("user", "business_name", "phone", "created_at")

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'turf', 'date', 'start_time', 'end_time', 'status', 'created_at')
    list_filter = ('status', 'date', 'turf')
    search_fields = ('user__username', 'turf__name')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'booking', 'amount', 'payment_method', 'status', 'transaction_id', 'created_at')
    list_filter = ('status', 'payment_method', 'created_at')
    search_fields = ('booking__id', 'transaction_id')


# Admin site branding
admin.site.site_header = "Turf Management Admin"
admin.site.site_title = "TurfAdmin"
admin.site.index_title = "Site Administration"



