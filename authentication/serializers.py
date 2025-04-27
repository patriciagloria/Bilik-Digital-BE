from rest_framework import serializers
from .models import CustomUser, Role
from rest_framework.validators import UniqueValidator
import re

class CustomUserSerializer(serializers.ModelSerializer):
    role = serializers.SlugRelatedField(slug_field="role_name", queryset=Role.objects.all())
    ktp = serializers.ImageField(write_only=True)

    email = serializers.EmailField(
        validators=[UniqueValidator(queryset=CustomUser.objects.all(), message="Email sudah digunakan.")]
    )
    nik = serializers.CharField(
        write_only=True,
        validators=[UniqueValidator(queryset=CustomUser.objects.all(), message="NIK sudah terdaftar.")]
    )
    username = serializers.CharField(
        validators=[UniqueValidator(queryset=CustomUser.objects.all(), message="Username sudah digunakan.")]
    )

    class Meta:
        model = CustomUser
        fields = ('user_id', 'username', 'nama_lengkap', 'email', 'password', 'nik', 'ktp', 'address', 'provinsi', 'kota_asal', 'role', 'is_approved')
        extra_kwargs = {'password': {'write_only': True}}

    def validate_username(self, value):
        """ Ensure username follows the regex rule """
        if not re.match(r'^[a-zA-Z0-9_]{3,30}$', value):
            raise serializers.ValidationError("Username can only contain letters, numbers, and underscores, and must be 3-30 characters long.")
        return value

    def validate_nik(self, value):
        """ Ensure NIK is exactly 16 digits """
        if not re.match(r'^\d{16}$', value):
            raise serializers.ValidationError("NIK must be exactly 16 digits.")
        return value

    def validate_password(self, value):
        """ Ensure password meets complexity requirements """
        if not re.match(r'^(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$', value):
            raise serializers.ValidationError("Password must be at least 8 characters, include one uppercase, one number, and one special character.")
        return value

    def validate_nama_lengkap(self, value):
        """ Ensure full name contains only letters and spaces, min 3 characters """
        if not re.match(r'^[A-Za-z\s]{3,255}$', value):
            raise serializers.ValidationError("Nama lengkap harus hanya mengandung huruf dan spasi, minimal 3 karakter.")
        return value

    def validate_email(self, value):
        """ Ensure email follows correct format """
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', value):
            raise serializers.ValidationError("Format email tidak valid.")
        return value

    def create(self, validated_data):
        # Extract KTP file
        ktp_file = validated_data.pop('ktp', None)
        
        # Create user instance
        user = CustomUser.objects.create_user(
            **validated_data,
            ktp=ktp_file  # Save KTP file with user
        )
        return user
    
    # def create(self, validated_data):
    #     role = validated_data.pop('role')
    #     user = CustomUser.objects.create(role=role, **validated_data)
    #     user.set_password(validated_data['password'])
    #     user.save()
    #     return user