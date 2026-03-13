from urllib import request

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Election, Candidate, Vote
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User


def election_list(request):

    elections = Election.objects.filter(is_active=True)

    context = {
        "elections": elections
    }

    return render(request, "elections/election_list.html", context)


@login_required(login_url='polls:login')
def election_detail(request, election_id):
    
    
    election = get_object_or_404(Election, id=election_id)

    # Check if the user has already voted in this election
    has_voted = False
    if request.user.is_authenticated:
        has_voted = Vote.objects.filter(election=election, voter=request.user).exists()

    # Process vote submission
    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "You must login to vote.")
            return redirect('polls:login')

        if has_voted:
            messages.warning(request, "You have already voted in this election!")
            return redirect('elections:election_detail', election_id=election.id)

        candidate_id = request.POST.get("candidate")
        if candidate_id:
            candidate = get_object_or_404(Candidate, id=candidate_id, election=election)
            Vote.objects.create(election=election, candidate=candidate, voter=request.user)
            messages.success(request, f"Your vote for {candidate.name} has been recorded!")
            return redirect('polls:election_results', election_id=election.id)
        else:
            messages.error(request, "Please select a candidate before submitting.")

    context = {
        "election": election,
        "has_voted": has_voted
    }
    return render(request, "elections/election_detail.html", context)

def register(request):
    # If user already logged in, redirect to login page with info
    if request.user.is_authenticated:
        messages.info(request, "You are already logged in.")
        return redirect("polls:login")

    if request.method == "POST":
        username = request.POST.get("username").strip()
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        # Passwords must match
        if password != confirm_password:
            return render(request, "auth/register.html", {
                "error": "Passwords do not match."
            })

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            return render(request, "auth/register.html", {
                "error": "Username already exists. Please choose a different one."
            })

        # Safe user creation
        user = User.objects.create_user(username=username, password=password)

        # Login the new user
        login(request, user)

        messages.success(request, f"Welcome, {username}! Your account has been created.")
        return redirect("polls:election_list")

    return render(request, "auth/register.html")


def user_login(request):

    if request.method == "POST":

        username = request.POST.get("username")

        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect("polls:election_list")

        else:

            return render(request, "auth/login.html", {
                "error": "Invalid credentials"
            })

    return render(request, "auth/login.html")

def user_logout(request):

    logout(request)

    return redirect("polls:election_list")


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Election, Candidate, Vote

@login_required
def cast_vote(request, election_id):
    election = get_object_or_404(Election, id=election_id)

    if not election.is_active:
        messages.error(request, "This election is not active.")
        return redirect("polls:election_list")

    # Use voter, not user
    existing_vote = Vote.objects.filter(voter=request.user, election=election).first()
    if existing_vote:
        messages.warning(request, f"You have already voted for {existing_vote.candidate.name}!")
        return redirect("polls:election_results", election_id=election.id)

    if request.method == "POST":
        candidate_id = request.POST.get("candidate")
        candidate = get_object_or_404(Candidate, id=candidate_id, election=election)

        Vote.objects.create(voter=request.user, election=election, candidate=candidate)
        messages.success(request, f"Your vote for {candidate.name} has been counted!")
        return redirect("polls:election_results", election_id=election.id)

    return redirect("polls:election_detail", election_id=election.id)


from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Election, Vote

@login_required
def election_results(request, election_id):

    election = get_object_or_404(Election, id=election_id)

    candidates = election.candidates.all()

    total_votes = Vote.objects.filter(election=election).count()

    results = []

    for candidate in candidates:

        vote_count = Vote.objects.filter(
            election=election,
            candidate=candidate
        ).count()

        percent = 0
        if total_votes > 0:
            percent = round((vote_count / total_votes) * 100)

        results.append({
            "candidate": candidate,
            "votes": vote_count,
            "percent": percent
        })

    winner = None
    if results:
        winner = max(results, key=lambda r: r["votes"])["candidate"]

    context = {
        "election": election,
        "results": results,
        "total_votes": total_votes,
        "winner": winner
    }

    return render(request, "elections/election_results.html", context)