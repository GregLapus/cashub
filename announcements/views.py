from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Announcement
from django import forms


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'content', 'organization', 'audience', 'is_pinned']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'organization': forms.Select(attrs={'class': 'form-control'}),
            'audience': forms.Select(attrs={'class': 'form-control'}),
        }


@login_required
def announcement_list(request):
    announcements = Announcement.objects.filter(is_active=True).select_related('posted_by', 'organization')
    return render(request, 'announcements/list.html', {'announcements': announcements})


@login_required
def post_announcement(request):
    can_post = request.user.is_superuser or request.user.role in ['admin', 'officer']
    if not can_post:
        messages.error(request, 'Only officers or admins can post announcements.')
        return redirect('announcements:list')
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            ann = form.save(commit=False)
            ann.posted_by = request.user
            ann.save()
            messages.success(request, 'Announcement posted.')
            return redirect('announcements:list')
    else:
        form = AnnouncementForm()
    return render(request, 'announcements/post.html', {'form': form})


@login_required
def delete_announcement(request, pk):
    ann = get_object_or_404(Announcement, pk=pk)
    if request.user.is_superuser or request.user.role == 'admin' or ann.posted_by == request.user:
        ann.is_active = False
        ann.save()
        messages.success(request, 'Announcement removed.')
    return redirect('announcements:list')
