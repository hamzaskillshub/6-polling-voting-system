from django.urls import path
from . import views

app_name = "polls"

urlpatterns = [
    path("", views.election_list, name="election_list"),
    path("election/<int:election_id>/", views.election_detail, name="election_detail"),
    path("election/<int:election_id>/vote/", views.cast_vote, name="cast_vote"),  # new vote URL
    path("election/<int:election_id>/results/", views.election_results, name="election_results"),
    path("login/", views.user_login, name="login"),
    path("register/", views.register, name="register"),
    path("logout/", views.user_logout, name="logout"),
]