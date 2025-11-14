# Create your views here.
from django.shortcuts import render, HttpResponse
from django.contrib import messages
from .forms import UserRegistrationForm
from .models import UserRegistrationModel, EncryptionModels
from django.conf import settings
from django.core.files.storage import FileSystemStorage
import cv2
import os
import numpy as np
from PIL import ImageTk, Image


# Create your views here.
def UserRegisterActions(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            print('Data is Valid')
            form.save()
            messages.success(request, 'You have been successfully registered')
            form = UserRegistrationForm()
            return render(request, 'UserRegistrations.html', {'form': form})
        else:
            messages.success(request, 'Email or Mobile Already Existed')
            print("Invalid form")
    else:
        form = UserRegistrationForm()
    return render(request, 'UserRegistrations.html', {'form': form})


def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get('loginid')
        pswd = request.POST.get('pswd')
        print("Login ID = ", loginid, ' Password = ', pswd)
        try:
            check = UserRegistrationModel.objects.get(loginid=loginid, password=pswd)
            status = check.status
            print('Status is = ', status)
            if status == "activated":
                request.session['id'] = check.id
                request.session['loggeduser'] = check.name
                request.session['loginid'] = loginid
                request.session['email'] = check.email
                print("User id At", check.id, status)
                return render(request, 'users/UserHomePage.html', {})
            else:
                messages.success(request, 'Your Account Not at activated')
                return render(request, 'UserLogin.html')
        except Exception as e:
            print('Exception is ', str(e))
            pass
        messages.success(request, 'Invalid Login id and password')
    return render(request, 'UserLogin.html', {})


def UserHome(request):
    return render(request, 'users/UserHomePage.html', {})


def EncryptUserImage(request):
    if request.method == 'POST':
        image_file = request.FILES['file']
        # let's check if it is a csv file
        # if not image_file.name.endswith('.png'):
        #     messages.error(request, 'THIS IS NOT A PNG  FILE')
        fs = FileSystemStorage(location="media/plain_image/")
        filename = fs.save(image_file.name, image_file)
        # detect_filename = fs.save(image_file.name, image_file)
        uploaded_file_url = "/media/plain_image/" + filename  # fs.url(filename)
        encypted_image = "/media/encrypted_image/" + filename
        path = os.path.join(settings.MEDIA_ROOT, 'plain_image', filename)
        enc_path = os.path.join(settings.MEDIA_ROOT, 'encrypted_image', filename)
        image_input = cv2.imread(path, 0)  # 'C:/Users/aakas/Documents/flower.jpg'
        (x1, y) = image_input.shape
        image_input = image_input.astype(float) / 255.0
        # print(image_input)

        mu, sigma = 0, 0.1  # mean and standard deviation
        key = np.random.normal(mu, sigma, (x1, y)) + np.finfo(float).eps
        # print(key)
        image_encrypted = image_input / key
        cv2.imwrite(enc_path, image_encrypted * 255)
        #
        # imge = Image.open('image_encrypted.jpg')
        # imge = ImageTk.PhotoImage(imge)

        loginid = request.session['loginid']
        EncryptionModels.objects.create(loginid=loginid, imageName=filename, encKey=key)
        print(f"Original Image {uploaded_file_url} Encrypted Image {encypted_image} XorKey: {key}")
        return render(request, "users/UploadForm.html", {'path': uploaded_file_url, 'encPath': encypted_image})
    else:
        return render(request, "users/UploadForm.html", {})
    return HttpResponse('working')


def UserViewImages(request):
    loginid = request.session['loginid']
    data = EncryptionModels.objects.filter(loginid=loginid)
    return render(request, "users/holo_images.html", {'data': data})


def DecryptProcess(request):
    id = request.GET.get('uid')
    data = EncryptionModels.objects.get(id=id)
    try:
        # encypted_image = "/media/encrypted_image/" + data.imageName
        encypted_image = os.path.join(settings.MEDIA_ROOT, 'encrypted_image', data.imageName)
        arr = data.encKey
        # arr = np.fromstring(arr)
        # arr = np.fromstring(arr,arr.dtype).reshape(arr.shape)
        arr = np.lib.npyio.format.read_array(arr)
        image_output = encypted_image * arr
        image_output *= 255.0
        cv2.imwrite('image_output.jpg', image_output)
    except:
        pass
    down_path = os.path.join(settings.MEDIA_ROOT, 'plain_image', data.imageName)



    with open(down_path, "rb") as f:
        return HttpResponse(f.read(), content_type="image/jpeg")