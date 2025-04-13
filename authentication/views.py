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
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework_simplejwt.authentication import JWTAuthentication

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
    parser_classes = [MultiPartParser, FormParser]  # Add both parsers

    def create(self, request, *args, **kwargs):
        # Get email and KTP file from request
        email = request.data.get('email')
        ktp_file = request.FILES.get('ktp')

        print("Received data:", request.data)  # Debug all incoming data
        print("Received files:", request.FILES)  # Debug uploaded files

        # Check for existing email
        if CustomUser.objects.filter(email=email).exists():
            return Response({"error": "Email already registered"}, status=status.HTTP_400_BAD_REQUEST)

        # Validate KTP file
        if not ktp_file:
            return Response({"error": "KTP image is required"}, status=status.HTTP_400_BAD_REQUEST)
            
        if not ktp_file.content_type.startswith('image/'):
            return Response({"error": "Only image files are allowed"}, status=status.HTTP_400_BAD_REQUEST)

        # Process registration
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            print("Serializer errors:", serializer.errors)  # Add this line
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        serializer.is_valid(raise_exception=True)
        
        # Save user with KTP file
        user = serializer.save(ktp=ktp_file)

        # Generate tokens
        refresh = RefreshToken.for_user(user)
        return Response({
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": CustomUserSerializer(user).data
        }, status=status.HTTP_201_CREATED)

class UserProfileView(APIView):
    """Retrieve user profile (must be authenticated)"""
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [JWTAuthentication]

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
