"""
User authentication and profile views.

This module contains views for user registration, login, logout,
and profile management.

Views:
    RegisterView: Handle user registration with automatic login.
    login_view: Process user authentication.
    logout_view: Handle user session termination.
    profile_view: Display user profile (requires authentication).
"""

from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.generic import CreateView
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from .forms import UserRegistrationForm, UserLoginForm
from .serializers import RegisterSerializer, LoginSerializer, UserSerializer


class RegisterView(CreateView):
    """
    User registration view using Django's CreateView.

    Handles new user registration by processing the UserRegistrationForm.
    On successful validation, automatically logs in the new user
    and redirects to the home page.

    Inherits:
        CreateView: Django's generic view for create operations.

    Attributes:
        form_class (Form): The form class to use for registration.
        template_name (str): Template for rendering the registration form.

    Success Behavior:
        - Creates new user account
        - Automatically logs in the user
        - Displays success message
        - Redirects to home page

    Error Behavior:
        - Displays error message with form validation errors
        - Re-renders the registration form
    """

    form_class = UserRegistrationForm
    template_name = 'users/register.html'
    
    def form_valid(self, form):
        """
        Process valid registration form submission.

        Creates the user account and automatically logs them in.

        Args:
            form: Valid UserRegistrationForm instance with cleaned data.

        Returns:
            HttpResponseRedirect: Redirect to home page after successful
                                 registration and login.
        """
        user = form.save()
        login(self.request, user)
        messages.success(self.request, 'Registration successful!')
        return redirect('core:home')
    
    def form_invalid(self, form):
        """
        Process invalid registration form submission.

        Re-renders the form with validation error messages.

        Args:
            form: Invalid UserRegistrationForm instance with errors.

        Returns:
            HttpResponse: Re-renders registration template with form errors.
        """
        messages.error(self.request, 'Please correct the errors below.')
        return render(self.request, self.template_name, {'form': form})


def login_view(request):
    """
    User login view for authenticating existing users.

    Processes POST requests with username and password credentials.
    On successful authentication, logs in the user and redirects
    to the requested page (via 'next' parameter) or home page.

    Args:
        request: HttpRequest object containing user credentials.

    Returns:
        HttpResponse: Renders login template with form or redirects
                     on successful authentication.

    Note:
        - Uses Django's authenticate() for credential verification
        - Supports 'next' parameter for redirecting after login
        - All fields are required for authentication to succeed
    """
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                next_url = request.GET.get('next', 'core:home')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()
    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    """
    User logout view that terminates the current session.

    Logs out the user by clearing their session and displays
    a confirmation message before redirecting to home page.

    Args:
        request: HttpRequest object with active user session.

    Returns:
        HttpResponseRedirect: Redirects to home page after logout.
    """
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('core:home')


@login_required
def profile_view(request):
    return render(request, 'users/profile.html')


class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'message': 'User registered successfully.'
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = authenticate(
                username=serializer.validated_data['username'],
                password=serializer.validated_data['password']
            )
            if user is not None:
                refresh = RefreshToken.for_user(user)
                return Response({
                    'user': UserSerializer(user).data,
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                    'message': 'Login successful.'
                }, status=status.HTTP_200_OK)
            return Response({'error': 'Invalid credentials.'}, status=status.HTTP_401_UNAUTHORIZED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProfileAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
