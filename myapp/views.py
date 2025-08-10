from django.shortcuts import render, redirect
from urllib.parse import urlencode
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from myapp.models import Folder, File


def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.warning(request, "User already exists. Please log in.")
            return redirect('login')

        User.objects.create_user(username=username, password=password1)
        messages.success(request, "Registration successful! Please log in.")
        return redirect('login')

    return render(request, 'register.html')

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            messages.success(request, "Login successful!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid credentials or user not registered.")
            return redirect('login')

    return render(request, 'login.html')

@login_required
def dashboard(request):
    user_id = 1
    folders = Folder.objects.filter(parent=None,owner_id=user_id)
    return render(request,'dashboard.html',{"folders":folders})
    
def logout_view(request):
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect('login')

def get_folders(request, folder_id):
    user_id = 1
    print(request.path)
    if request.method == 'POST':
        folder_name = request.POST.get('folder_name', None)
        create_folder(
            folder_name=folder_name, 
            parent_folder_id=folder_id, 
            owner_id=user_id
        )
    parent_folders = Folder.objects.filter(id=folder_id)
    folders = Folder.objects.filter(parent_id=folder_id)
    files = File.objects.filter(folder_id=folder_id)
    return render(request, 'dashboard.html', {"folders": folders, 'files': files,"folder_id":folder_id,'path':parent_folders.first()})

def create_folder(folder_name, parent_folder_id, owner_id):
    print("==========================")
    print(folder_name)
    if not folder_name:
        return
    
  
    try:
        parent = Folder.objects.get(id=parent_folder_id) if parent_folder_id else None
    except (Folder.DoesNotExist, ValueError):
        parent = None
    
    Folder.objects.create(
        name=folder_name, 
        owner_id=owner_id, 
        parent=parent
    )

def upload_file(request):
    if request.method == 'POST':
  
        file_name = request.POST.get('file_name',None)   
        folder_id = request.POST.get('folder_id') 
        file = request.FILES.get('file')
        user_id = 1
        print(file_name)
        print(folder_id)
        if file_name:
            file = File(folder_id=folder_id,owner_id=user_id,file=file,name=file_name)
            file.save()
            return redirect('/')   

    return redirect('/')