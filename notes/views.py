from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CategoryForm, NoteForm
from .models import Category, Note


@login_required
def note_list(request):
    notes = Note.objects.filter(user=request.user)
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')

    if query:
        notes = notes.filter(Q(title__icontains=query) | Q(content__icontains=query))
    if category_id:
        notes = notes.filter(category_id=category_id, category__user=request.user)

    categories = Category.objects.filter(user=request.user)
    paginator = Paginator(notes, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'notes/note_list.html', {
        'notes': page_obj.object_list,
        'page_obj': page_obj,
        'paginator': paginator,
        'total_count': paginator.count,
        'categories': categories,
        'query': query,
        'category_id': category_id,
    })


@login_required
def note_create(request):
    if request.method == 'POST':
        form = NoteForm(request.POST, user=request.user)
        if form.is_valid():
            note = form.save(commit=False)
            note.user = request.user
            note.save()
            messages.success(request, 'Note created successfully.')
            return redirect('note_detail', pk=note.pk)
        messages.error(request, 'Please correct the errors below.')
    else:
        form = NoteForm(user=request.user)

    return render(request, 'notes/note_form.html', {
        'form': form,
        'title': 'Create Note',
    })


@login_required
def note_detail(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    return render(request, 'notes/note_detail.html', {'note': note})


@login_required
def note_edit(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)

    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Note updated successfully.')
            return redirect('note_detail', pk=note.pk)
        messages.error(request, 'Please correct the errors below.')
    else:
        form = NoteForm(instance=note, user=request.user)

    return render(request, 'notes/note_form.html', {
        'form': form,
        'title': 'Edit Note',
        'note': note,
    })


@login_required
def note_delete(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)

    if request.method == 'POST':
        note.delete()
        messages.success(request, 'Note deleted successfully.')
        return redirect('note_list')

    return render(request, 'notes/note_confirm_delete.html', {'note': note})


@login_required
def note_toggle_pin(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)

    if request.method == 'POST':
        note.is_pinned = not note.is_pinned
        note.save(update_fields=['is_pinned', 'updated_at'])
        action = 'pinned' if note.is_pinned else 'unpinned'
        messages.success(request, f'Note {action} successfully.')

    return redirect('note_detail', pk=note.pk)


@login_required
def category_list(request):
    categories = Category.objects.filter(user=request.user)
    return render(request, 'notes/category_list.html', {'categories': categories})


@login_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, user=request.user)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            messages.success(request, 'Category created successfully.')
            return redirect('category_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = CategoryForm(user=request.user)

    return render(request, 'notes/category_form.html', {
        'form': form,
        'title': 'Create Category',
    })


@login_required
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)

    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated successfully.')
            return redirect('category_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = CategoryForm(instance=category, user=request.user)

    return render(request, 'notes/category_form.html', {
        'form': form,
        'title': 'Edit Category',
        'category': category,
    })


@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)

    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully.')
        return redirect('category_list')

    return render(request, 'notes/category_confirm_delete.html', {'category': category})
