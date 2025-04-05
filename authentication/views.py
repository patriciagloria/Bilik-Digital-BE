from django.contrib.auth import authenticate
from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from authentication.permissions import IsAdmin
from .models import CustomUser
from .serializers import CustomUserSerializer
from django.contrib.auth import get_user_model

# Create your views here.

class CustomTokenObtainPairView(TokenObtainPairView):
    def get_token(self, user):
        token = super().get_token(user)
        # Add the user_id to the token payload
        token['user_id'] = user.user_id 
        return token

class RegisterView(generics.CreateAPIView):
    """Register a new user"""
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        email = request.data.get("email")
        if CustomUser.objects.filter(email=email).exists():
            return Response({"error": "Email already registered"}, status=status.HTTP_400_BAD_REQUEST)
        
        return super().create(request, *args, **kwargs)

class LoginView(APIView):
    """Authenticate user and return JWT token"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        # Check if email and password are provided
        if not email or not password:
            return Response({"error": "Email and password are required"}, status=status.HTTP_400_BAD_REQUEST)

        # Authenticate user using Django's built-in authenticate method
        user = authenticate(request, username=email, password=password)
        if user is None:
            return Response({"error": "Incorrect email or password"}, status=status.HTTP_401_UNAUTHORIZED)

        # Generate JWT token if credentials are correct
        refresh = RefreshToken.for_user(user)
        return Response({
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }, status=status.HTTP_200_OK)

class UserProfileView(APIView):
    """Retrieve user profile (must be authenticated)"""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = CustomUserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

class UserListView(generics.ListAPIView):
    """List all users (only Admins can access)"""
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    permission_classes = [IsAdmin]

class LogoutView(APIView):
    """Blacklist refresh token for logout"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh_token")
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"message": "Logout successful"}, status=status.HTTP_205_RESET_CONTENT)
        except Exception as e:
            return Response({"error": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)
