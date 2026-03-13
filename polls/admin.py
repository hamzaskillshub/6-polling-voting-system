from django.contrib import admin
from .models import Election, Candidate, Vote

# Inline for candidates under Election
class CandidateInline(admin.TabularInline):
    model = Candidate
    extra = 1
    fields = ("name", "party")
    show_change_link = True

# Election admin with inline
@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):
    list_display = ("title", "start_date", "end_date", "is_active")
    list_filter = ("is_active", "start_date")
    search_fields = ("title",)
    ordering = ("-start_date",)
    
    inlines = [CandidateInline]  # Shows candidates inside election page

# Candidate admin
@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ("name", "party", "election")
    list_filter = ("party", "election")
    search_fields = ("name", "party")

# Vote admin
@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ("voter", "candidate", "election", "voted_at")
    list_filter = ("election", "candidate")
    search_fields = ("voter__username",)