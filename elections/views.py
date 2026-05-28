from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Election, ElectionPosition, Candidate, Vote
from accounts.models import AuditLog


@login_required
def election_list(request):
    elections = Election.objects.select_related('organization').order_by('-created_at')
    return render(request, 'elections/list.html', {'elections': elections})


@login_required
def election_detail(request, pk):
    election = get_object_or_404(Election, pk=pk)
    positions = election.positions.prefetch_related('candidates__user', 'candidates__votes').all()
    # Check what the user has already voted for
    user_votes = {v.position_id: v.candidate_id for v in Vote.objects.filter(election=election, voter=request.user)}
    now = timezone.now()
    is_active = election.status == 'ongoing' and election.start_date <= now <= election.end_date
    return render(request, 'elections/detail.html', {
        'election': election, 'positions': positions,
        'user_votes': user_votes, 'is_active': is_active,
    })


@login_required
def cast_vote(request, election_pk, position_pk):
    election = get_object_or_404(Election, pk=election_pk)
    position = get_object_or_404(ElectionPosition, pk=position_pk, election=election)
    now = timezone.now()
    if not (election.status == 'ongoing' and election.start_date <= now <= election.end_date):
        messages.error(request, 'Voting is not currently active.')
        return redirect('elections:detail', pk=election_pk)
    if Vote.objects.filter(election=election, position=position, voter=request.user).exists():
        messages.warning(request, 'You have already voted for this position.')
        return redirect('elections:detail', pk=election_pk)
    if request.method == 'POST':
        candidate_id = request.POST.get('candidate_id')
        candidate = get_object_or_404(Candidate, pk=candidate_id, position=position)
        Vote.objects.create(election=election, position=position, candidate=candidate, voter=request.user)
        AuditLog.objects.create(user=request.user, action='vote_cast',
            description=f'Voted in election: {election.title}, position: {position.name}')
        messages.success(request, f'Your vote for {position.name} has been recorded.')
    return redirect('elections:detail', pk=election_pk)


@login_required
def results(request, pk):
    election = get_object_or_404(Election, pk=pk)
    if election.status != 'closed' and not (request.user.is_superuser or request.user.role == 'admin'):
        messages.error(request, 'Results are only visible after the election closes.')
        return redirect('elections:list')
    positions = election.positions.prefetch_related('candidates__votes', 'candidates__user').all()
    return render(request, 'elections/results.html', {'election': election, 'positions': positions})
