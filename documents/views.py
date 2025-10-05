from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from .models import Document, Folder
from django.views.decorators.http import require_POST
from django.http import JsonResponse

@login_required
def home(request):
    return folder_view(request, None)

@login_required
def folder_view(request, folder_id):
    current_folder = None
    if folder_id:
        current_folder = Folder.objects.get(id=folder_id, user=request.user)
        documents = Document.objects.filter(user=request.user, folder=current_folder)
        folders = Folder.objects.filter(user=request.user, parent=current_folder)
    else:
        documents = Document.objects.filter(user=request.user, folder=None)
        folders = Folder.objects.filter(user=request.user, parent=None)

    all_folders = Folder.objects.filter(user=request.user)

    breadcrumbs = []
    temp_folder = current_folder
    while temp_folder:
        breadcrumbs.insert(0, temp_folder)
        temp_folder = temp_folder.parent

    context = {
        'documents': documents,
        'folders': folders,
        'all_folders': all_folders,
        'current_folder': current_folder,
        'breadcrumbs': breadcrumbs
    }
    return render(request, 'documents/home.html', context)

@login_required
def upload_document(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        tags = request.POST.get('tags', '')
        folder_id = request.POST.get('folder')

        if folder_id:
            folder = Folder.objects.get(id=folder_id, user=request.user)
        else:
            folder, _ = Folder.objects.get_or_create(name='Important documents', user=request.user, parent=None)

        from .models import DocumentVersion
        documents = []
        for file in request.FILES.getlist('document'):
            # Check for existing document with same title/folder/user
            existing = Document.objects.filter(user=request.user, title=title, folder=folder).first()
            if existing:
                # Move current file to DocumentVersion
                latest_version = existing.versions.aggregate(models.Max('version'))['version__max'] or 1
                DocumentVersion.objects.create(
                    document=existing,
                    file=existing.document,
                    version=latest_version,
                )
                # Update the existing document with new file and metadata
                existing.document = file
                existing.filename = file.name
                existing.description = description
                existing.uploaded_at = models.DateTimeField(auto_now=True)
                existing.save()
                doc = existing
            else:
                doc = Document.objects.create(
                    user=request.user,
                    title=title,
                    description=description,
                    document=file,
                    filename=file.name,
                    folder=folder
                )
            if tags:
                doc.tags.add(*[tag.strip() for tag in tags.split(',')])
            doc.save()

            documents.append({
                'title': doc.title,
                'description': doc.description,
                'filename': doc.filename,
                'url': doc.document.url,
                'user': doc.user.username,
                'uploaded_at': doc.uploaded_at.strftime('%Y-%m-%d %H:%M'),
                'tags': [tag.name for tag in doc.tags.all()]
            })
        return JsonResponse({'documents': documents})
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def create_folder(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        parent_folder_id = request.POST.get('parent_folder')

        parent_folder = None
        parent_folder = None
    if parent_folder_id:
        parent_folder = Folder.objects.get(id=parent_folder_id, user=request.user)

    Folder.objects.create(name=name, parent=parent_folder, user=request.user)
    return JsonResponse({'status': 'ok'})


@require_POST
@login_required
def toggle_document_star(request):
    doc_id = request.POST.get('doc_id')
    try:
        doc = Document.objects.get(id=doc_id, user=request.user)
        doc.starred = not doc.starred
        doc.save()
        return JsonResponse({'success': True, 'starred': doc.starred})
    except Document.DoesNotExist:
        return JsonResponse({'success': False}, status=404)

@require_POST
@login_required
def toggle_folder_star(request):
    folder_id = request.POST.get('folder_id')
    try:
        folder = Folder.objects.get(id=folder_id, user=request.user)
        folder.starred = not folder.starred
        folder.save()
        return JsonResponse({'success': True, 'starred': folder.starred})
    except Folder.DoesNotExist:
        return JsonResponse({'success': False}, status=404)

def logout_view(request):
    logout(request)
    return redirect('login')
