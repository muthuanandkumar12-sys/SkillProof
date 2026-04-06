from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator

class Freelancer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    email = models.EmailField()
    profile_pic = models.ImageField(upload_to='profile_pics/', default='default_profile.png', null=True, blank=True)
    skills = models.CharField(max_length=200, default='')
    bio = models.TextField(default='No bio')
    contact = models.CharField(max_length=10)
    portfolio = models.URLField(null=True, blank=True)

    def __str__(self):
        return self.user.username

class Client(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    username = models.CharField(max_length=100) 
    company = models.CharField(max_length=100)
    email = models.EmailField()
    contact = models.CharField(max_length=15)
    profile_pic = models.ImageField(upload_to='client_pics/', default='default_client.png', null=True, blank=True)

    def __str__(self):
        return self.full_name
        
class Project(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    budget = models.DecimalField(max_digits=10, decimal_places=2)
    deadline = models.DateField()
    skills = models.CharField(max_length=200)
    # Freelancer select pannum pothu ithu update aagum
    selected_freelancer = models.ForeignKey(Freelancer, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Application(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='applications')
    freelancer = models.ForeignKey(Freelancer, on_delete=models.CASCADE)
    applied_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='Pending') # Pending, Accepted, Rejected

    def __str__(self):
        return f"{self.freelancer.user.username} applied for {self.project.title}"

class ProjectRequest(models.Model):
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_requests')
    freelancer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_requests')
    project_title = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, default='Invitation') 
    project_link = models.URLField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.client.username} to {self.freelancer.username}"

class Review(models.Model):
    project = models.OneToOneField(ProjectRequest, on_delete=models.CASCADE)
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_reviews')
    freelancer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_reviews')
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.rating} Stars for {self.freelancer.username}"


