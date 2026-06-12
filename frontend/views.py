from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.db import connection
from django.contrib.auth.hashers import make_password
from django.contrib.auth.hashers import check_password
from django.contrib import messages
import os
from django.conf import settings
from frontend.classical import extract_features
from frontend.quantum import angle_encode, hashing_circuit, swap_test

def home(request):
    return render(request, 'frontend/mainpage.html') # used to go home or main page 

def login_view(request):
    if request.method == 'POST': # post request for details in login page
        email = request.POST['email']
        password = request.POST['password']

        with connection.cursor() as cursor: # checks whether user details contain in db
            cursor.execute("SELECT id, name, password FROM users WHERE email=%s", [email])
            row = cursor.fetchone()

        if row and check_password(password, row[2]):
            request.session['user_id'] = row[0]
            request.session['user_name'] = row[1]
            return redirect('/home') # if there redirects to home page
        else:
            messages.error(request, "Incorrect credentials, try again") # if no, shows error
    return render(request, 'frontend/login.html') # used to go login page

def signup_view(request):
    if request.method == 'POST':
        name = request.POST['name'] # sign in page details to enter (post request)
        email = request.POST['email']
        password = make_password(request.POST['password'])

        with connection.cursor() as cursor: # stores details in db
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (%s,%s,%s)",
                [name, email, password]
            )
        return redirect('/login') # redirect to login page after succesfull signup

    return render(request, 'frontend/signup.html')

def home_page(request):
    if 'user_id' not in request.session: # if user doesnot exist return to login page
        return redirect('/login')
    return render(request, 'frontend/home.html')

def logout_view(request): # logout 
    request.session.flush()
    return redirect('/login') # logouts and redirects to login page

def manage_images(request): # used for adding and deleting imgs
    if 'user_id' not in request.session:
        return redirect('/login')

    user_id = request.session['user_id']

    if request.GET.get('modal'):
        with connection.cursor() as cursor:
            cursor.execute("SELECT imgpath FROM images WHERE user_id=%s", [user_id])
            images = cursor.fetchall()
        return render(request, 'frontend/manage_modal.html', {'images': images})

    if request.method == 'POST':
        file = request.FILES['image']
        filename = file.name

        user_folder = os.path.join(settings.MEDIA_ROOT, "user_images")
        os.makedirs(user_folder, exist_ok=True)

        path = os.path.join(user_folder, filename)

        with open(path, 'wb+') as f:
            for chunk in file.chunks():
                f.write(chunk)

        with connection.cursor() as cursor:
            relative_path = f"user_images/{filename}"
            cursor.execute(
                "INSERT INTO images (user_id, imgname, imgpath) VALUES (%s,%s,%s)",
                [user_id, filename, relative_path]
            )

    with connection.cursor() as cursor: # displayes img in page from db
        cursor.execute("SELECT id, imgname, imgpath FROM images WHERE user_id=%s", [user_id])
        images = cursor.fetchall()

    return render(request, 'frontend/manage.html', {'images': images})

def delete_image(request, img_id): # used to delete img in db and page
    with connection.cursor() as cursor:
        cursor.execute("SELECT imgpath FROM images WHERE id=%s", [img_id]) 
        path = os.path.join(settings.MEDIA_ROOT, cursor.fetchone()[0]) # getting img from db

    if os.path.exists(path):
        os.remove(path)

    with connection.cursor() as cursor: # deleting img from db
        cursor.execute("DELETE FROM images WHERE id=%s", [img_id]) 

    return redirect('/manage')

def similarity_view(request):
    if 'user_id' not in request.session:
        return redirect('/login')
    return render(request, 'frontend/similarity.html')

def compute_similarity(request):
    if request.method == 'POST':
        img1 = request.POST['img1']
        img2 = request.POST['img2']
        user_id = request.session['user_id']

        f1 = extract_features(img1[1:])
        f2 = extract_features(img2[1:])

        c1 = hashing_circuit(angle_encode(f1))
        c2 = hashing_circuit(angle_encode(f2))

        score = swap_test(c1, c2)

        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO similarity_history (user_id, img1, img2, similarity) VALUES (%s,%s,%s,%s)",
                [user_id, img1, img2, score]
            )

        if score > 0.9:
            label = "Highly Similar"
        elif score > 0.7:
            label = "Moderately Similar"
        elif score > 0.5:
            label = "Weakly Similar"
        else:
            label = "Dissimilar"

        return JsonResponse({
            'score': round(score, 4),
            'label': label
        })

def history_view(request):
    if 'user_id' not in request.session:
        return redirect('/login')

    user_id = request.session['user_id']

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT img1, img2, similarity, created_at
            FROM similarity_history
            WHERE user_id = %s
            ORDER BY created_at DESC
        """, [user_id])
        history = cursor.fetchall()

    return render(request, 'frontend/history.html', {'history': history})

def similarity_folder(request):
    return render(request, "frontend/similarityfolder.html")

def new_manage(request):
    return render(request, "frontend/newmanage.html")

import os
from django.conf import settings
from django.core.files.storage import FileSystemStorage

def upload_folder_images(request):

    if request.method == "POST":

        folder_name = request.POST.get("folder_name")
        images = request.FILES.getlist("images")

        folder_path = os.path.join(settings.MEDIA_ROOT, "folders", folder_name)
        os.makedirs(folder_path, exist_ok=True)

        preview = ""

        for i, img in enumerate(images):

            path = os.path.join(folder_path, img.name)

            with open(path, "wb+") as f:
                for chunk in img.chunks():
                    f.write(chunk)

            if i == 0:
                preview = f"/media/folders/{folder_name}/{img.name}"

        return JsonResponse({"preview": preview})

    return JsonResponse({"error": "Invalid request"}, status=400)
    
import os

def compare_with_folder(query_image, folder_path):

    results = []

    for img in os.listdir(folder_path):

        img_path = os.path.join(folder_path, img)

        score = compute_similarity(query_image, img_path)

        if score > 0.6:

            results.append({
                "image": img,
                "score": score
            })

    return results

import os
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.conf import settings

from .models import SimilarityHistory


from django.views.decorators.csrf import csrf_exempt
import os
import json
from django.http import JsonResponse
from django.conf import settings

from frontend.classical import extract_features
from frontend.quantum import angle_encode, hashing_circuit, swap_test


@csrf_exempt
def detect_similarity_folder(request):
    if request.method == "POST":
        data = json.loads(request.body)
        query_image = data.get("query")
        folder_name = data.get("folder")

        # FIX: Ensure we strip any leading slashes or media prefixes 
        # so os.path.join doesn't treat it as an absolute path.
        query_image = query_image.replace("/media/", "").replace("media/", "")
        query_image = query_image.lstrip('/') # Remove leading slashes
        
        # build correct filesystem path
        # If query_image is "user_images/file.png", this becomes 
        # "C:/My Projects/quantum_image_similarity/media/user_images/file.png"
        query_path = os.path.normpath(os.path.join(settings.MEDIA_ROOT, query_image))

        folder_path = os.path.join(settings.MEDIA_ROOT, "folders", folder_name)

        if not os.path.exists(query_path):
            return JsonResponse({"status": "error", "message": f"File not found at {query_path}"}, status=404)

        results = []

        # extract query features
        query_features = extract_features(query_path)

        if os.path.exists(folder_path):
            for img in os.listdir(folder_path):
                folder_img_path = os.path.join(folder_path, img)
                img_url = f"/media/folders/{folder_name}/{img}"

                folder_features = extract_features(folder_img_path)

                q1 = hashing_circuit(angle_encode(query_features))
                q2 = hashing_circuit(angle_encode(folder_features))

                score = swap_test(q1, q2)

                results.append({
                    "image": img_url,
                    "score": float(score)
                })

        request.session["similarity_results"] = results
        # Store with leading slash for the frontend <img> tags
        request.session["query_image"] = "/media/" + query_image.lstrip('/')

        return JsonResponse({"status": "success"})

    return JsonResponse({"error": "Invalid request"})


def history(request):

    data = SimilarityHistory.objects.all().order_by("-date")

    return render(request, "history.html", {"data": data})

def newresult(request):
    return render(request, "frontend/newresult.html")

def get_similarity_results(request):

    results = request.session.get("similarity_results", [])
    query_image = request.session.get("query_image", "")

    return JsonResponse({
        "query": query_image,
        "results": results
    })