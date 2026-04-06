
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Freelancer, Client,Project,Application,ProjectRequest, Review
from django.contrib.auth import authenticate, login as auth_login
from .models import Client
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json
from django.db.models import Avg, Count



def home(request):
    return render(request, 'myapp/index.html')


def login(request):
    return render(request,'myapp/login.html')


@csrf_exempt  
def freelancer(request):
    if request.method == 'POST':
        full_name = request.POST.get('user').strip()
        email = request.POST.get('email').strip()
        password = request.POST.get('Password').strip()
        skills = request.POST.get('skills').strip()
        bio = request.POST.get('bio').strip()
        contact = request.POST.get('contact').strip()
        portfolio = request.POST.get('portfolio').strip()
        profile_pic = request.FILES.get('profile_pic')

        if User.objects.filter(username=email).exists():
            messages.error(request, f"Error: {email} already registered. Please Login!")
            return redirect('freelancer')

        try:
            user = User.objects.create_user(username=email, email=email, password=password)
            user.first_name = full_name 
            user.save()

            Freelancer.objects.create(
                user=user,
                email=email,
                skills=skills,
                bio=bio,
                contact=contact,
                portfolio=portfolio,
                profile_pic=profile_pic
            )
            messages.success(request, "Account created successfully! Login now.")
            return redirect('freelancerlogin')

        except Exception as e:
            if User.objects.filter(username=email).exists():
                User.objects.get(username=email).delete()
            messages.error(request, f"Something went wrong: {e}")
            return redirect('freelancer')

    return render(request, 'myapp/freelancer.html')

@csrf_exempt
def freelancerlogin(request):
    if request.method == "POST":
        email_input = request.POST.get('email')
        password_input = request.POST.get('password')

        try:
            # 1. Email-ai vaithu User object-ai edukkurom
            user_obj = User.objects.get(email=email_input)
            
            # 2. Django username-ai ethirpaarkkum, thirumbavum authenticate seikirom
            user = authenticate(request, username=user_obj.username, password=password_input)

            if user is not None:
                if user.is_active:
                    auth_login(request, user)
                    # Redirect to freelancer dashboard
                    return redirect('dashboardf')
                else:
                    messages.error(request, "Invaild Email")
            else:
                # Password thappaaga irunthaal
                messages.error(request, "Wrong password")

        except User.DoesNotExist:
            # Email database-il illai endraal
            messages.error(request, "Wrong Email ID")
        except Exception as e:
            messages.error(request, "Error: " + str(e))

    return render(request, 'myapp/freelancerlogin.html')


@csrf_exempt
@login_required
def dashboardc(request):
    try:
        client_obj = Client.objects.get(user=request.user)
    except Client.DoesNotExist:
        return redirect('edit_c')
    
    if request.method == 'POST':
        if 'invite_f' in request.POST:
            f_id = request.POST.get('freelancer_id')
            f_profile = Freelancer.objects.get(id=f_id)
            ProjectRequest.objects.create(
                client=request.user,
                freelancer=f_profile.user, # Freelancer user object
                project_title=request.POST.get('title'),
                message=request.POST.get('description'),
                status='Invitation'
            )
        elif 'submit_review' in request.POST:
            p_id = request.POST.get('project_id')
            project = ProjectRequest.objects.get(id=p_id)
            Review.objects.create(
                project=project, client=request.user,
                freelancer=project.freelancer,
                rating=request.POST.get('rating'),
                comment=request.POST.get('comment')
            )
            project.status = 'Completed'
            project.save()
            return redirect('dashboardc')

    # Freelancers with skills and rating
    freelancers = Freelancer.objects.all()
    for f in freelancers:
        avg = Review.objects.filter(freelancer=f.user).aggregate(Avg('rating'))['rating__avg']
        f.avg_rating = round(avg, 1) if avg else "New"

    projects = ProjectRequest.objects.filter(client=request.user).order_by('-id')
    return render(request, 'myapp/dashboardc.html', {
        'client': client_obj, 
        'projects': projects, 
        'freelancers': freelancers
    })

@csrf_exempt
def update_project_status(request, pk):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            status = data.get('status')
            link = data.get('link')

            project = get_object_or_404(ProjectRequest, id=pk)
            project.status = status
            if link:
                project.project_link = link # Freelancer anuppum URL inge save aagum
            project.save()
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'invalid method'}, status=405)


@csrf_exempt
@login_required
def dashboardf(request):
    freelancer_obj = get_object_or_404(Freelancer, user=request.user)
    

    invitations = ProjectRequest.objects.filter(freelancer=request.user, status='Invitation').order_by('-id')
 
    current_projects = ProjectRequest.objects.filter(freelancer=request.user, status='Accepted').order_by('-id')
    
    finished_projects = ProjectRequest.objects.filter(freelancer=request.user, status__in=['Submitted', 'Completed']).order_by('-id')

    reviews = Review.objects.filter(freelancer=request.user).order_by('-created_at')
    avg_rating_val = reviews.aggregate(Avg('rating'))['rating__avg']
    avg_rating = round(avg_rating_val, 1) if avg_rating_val else 0.0

    return render(request, 'myapp/dashboardf.html', {
        'freelancer': freelancer_obj,
        'invitations': invitations,
        'current_projects': current_projects,
        'finished_projects': finished_projects,
        'avg_rating': avg_rating
    })



@csrf_exempt
def client(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        company = request.POST.get('company', '').strip()
        contact = request.POST.get('contact', '').strip()
        profile_pic = request.FILES.get('profile_pic')

       
        if User.objects.filter(username=email).exists():
            messages.error(request, "Email already registered")
            return redirect('client')

        try:
            
            new_user = User.objects.create_user(username=email, email=email, password=password)
            
            
            Client.objects.create(
                user=new_user, 
                full_name=name, 
                username=email,
                email=email,
                company=company, 
                contact=contact,
                profile_pic=profile_pic 
            )

            messages.success(request, "Account created successfully. Please Login!")
            return redirect('clientlogin')

        except Exception as e:
            # Error vantha create panna user-ai delete panniduvom
            if User.objects.filter(username=email).exists():
                User.objects.get(username=email).delete()
            messages.error(request, f"Something went wrong: {e}")
            return redirect('client')

    return render(request, 'myapp/client.html')

@csrf_exempt
def clientlogin(request):
    if request.method == 'POST':
        email_input = request.POST.get('email').strip()
        password_input = request.POST.get('password').strip()

        user = authenticate(request, username=email_input, password=password_input)

        if user is not None:
            
            if hasattr(user, 'client'):
                auth_login(request, user)
                return redirect('dashboardc')
            else:
                messages.error(request, "This account is registered as a Freelancer. Use Freelancer Login.")
        else:
            messages.error(request, "Invalid Email or Password")
            return redirect('clientlogin')

    return render(request, 'myapp/clientlogin.html')

@login_required
def edit_c(request):
    client, created = Client.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        
        new_pic = request.FILES.get('profile_pic')
        if new_pic:
            client.profile_pic = new_pic

       
        name = request.POST.get('user')
        email = request.POST.get('email')
        
        request.user.first_name = name
        request.user.email = email
        request.user.save()

        client.full_name = name
        client.email = email
        client.contact = request.POST.get('contact')
        client.company = request.POST.get('Company') 
        client.save()
        
        messages.success(request, "Profile updated!")
        return redirect('dashboardc')

    return render(request, 'myapp/edit_c.html', {'client': client})

@login_required
def edit_f(request):
    freelancer, created = Freelancer.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        request.user.first_name = request.POST.get('user')
        request.user.save()

        freelancer.contact = request.POST.get('contact')
        freelancer.skills = request.POST.get('skills')
        freelancer.bio = request.POST.get('bio')
        freelancer.portfolio = request.POST.get('portfolio')
        
        if request.FILES.get('profile_pic'):
            freelancer.profile_pic = request.FILES.get('profile_pic')

        freelancer.save()
        return redirect('dashboardf')

    return render(request, 'myapp/edit_f.html', {'freelancer': freelancer})



def otp(request):
    return render(request, 'myapp/otp.html')


def reset(request):
    if request.method == 'POST':
        return redirect('login')
    return render(request, 'myapp/reset.html')


def select_freelancer(request, project_id, freelancer_id):
    project = Project.objects.get(id=project_id)
    freelancer = Freelancer.objects.get(id=freelancer_id)
    
    project.selected_freelancer = freelancer
    project.save() 
    
    return redirect('dashboardc')

def explore(request):
   
    top_list = Freelancer.objects.annotate(
        avg_rating=Avg('user__received_reviews__rating'),
        project_count=Count('user__received_requests')
    ).order_by('-avg_rating', '-project_count')[:10]

    
    top_1 = top_list[0] if len(top_list) >= 1 else None
    top_2 = top_list[1] if len(top_list) >= 2 else None
    top_3 = top_list[2] if len(top_list) >= 3 else None

    other_freelancers = top_list[3:] if len(top_list) > 3 else []

    context = {
        'top_1': top_1,
        'top_2': top_2,
        'top_3': top_3,
        'other_freelancers': other_freelancers,
        'total_count': len(top_list)
    }
    return render(request, 'myapp/explore.html', context)

@csrf_exempt     
@login_required
def update_project_status(request, id):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            new_status = data.get('status')
            
            project_req = ProjectRequest.objects.get(id=id)
            project_req.status = new_status
            project_req.save()
            
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'invalid request'}, status=400)

