
from rest_framework import serializers
from colleges.models import College
from django.contrib.auth import get_user_model
from .services import send_email_otp




# verify email 

from django.contrib.auth.hashers import check_password
from django.utils import timezone
from .models import EmailOTP


User = get_user_model()


class StudentRegistrationSerializer(serializers.ModelSerializer):
    #  to orverside the default django ModelSerilizer passwordd

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password',
        ]

    def validate_email(self, value):

        # Fix 1: split(), not spilt()
        domain = value.split('@')[-1].lower()

        # Fix 2: use .first() to get one College object
        college = College.objects.filter(
            email_domain=domain,
            is_active=True,
        ).first()

        if not college:
            raise serializers.ValidationError(
                'Please use a valid college email address.'
            )

        # Store the actual College object
        self.college = college

        return value.lower()

    def create(self, validated_data):

        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            role="STUDENT",
            college=self.college,
            is_email_verified=False,
        )
        send_email_otp(user)

        return user




# class StudentRegistrationSerializer(serializers.ModelSerializer):
    
#     password = serializers.CharField(
#         write_only = True,
#         min_length = 8
#     )
    
    
#     class Meta:
#         model = User
#         field = [
#             'username',
#             'email',
#             'password',
#         ]
        
#         def validate_email(self,value):
            
#             domain = value.split('@')[-1].lower()
            
#             college = College.objects.filter(
#                 email_domain = domain,
#                 is_active = True,
#             ).first()
            
#             if not college:
#                 raise serializers.ValidationError(
#                     'the given email address is not valid to any clg domain'
#                 )

#             self.college = college
            
#             return value.lower()
        
        
#         def create(self,validated_data):
            
#             user = User.objects.create_user(
#                 name = validated_data['username'],
#                 email = validated_data['email'],
#                 password= validated_data['password'],
#                 role = 'STUDENT',
#                 college = self.college,
#                 is_email_verified = False,
#             )
            
#             return user




class VerifyOTPSerializer(serializers.Serializer):

    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6, min_length=6)

    def validate(self, data):

        user = User.objects.filter(
            email=data['email'],
            role="STUDENT"
        ).first()

        if not user:
            raise serializers.ValidationError(
                "Student account not found."
            )

        if user.is_email_verified:
            raise serializers.ValidationError(
                "Email is already verified."
            )

        otp_record = EmailOTP.objects.filter(
            user=user,
            is_used=False
        ).order_by('-created_at').first()

        if not otp_record:
            raise serializers.ValidationError(
                "OTP not found. Please request a new one."
            )

        if otp_record.expires_at < timezone.now():
            raise serializers.ValidationError(
                "OTP has expired. Please request a new one."
            )

        if not check_password(data['otp'], otp_record.otp_hash):
            raise serializers.ValidationError(
                "Invalid OTP."
            )

        data['user'] = user
        data['otp_record'] = otp_record

        return data

    def create(self, validated_data):

        user = validated_data['user']
        otp_record = validated_data['otp_record']

        user.is_email_verified = True
        user.save(update_fields=['is_email_verified'])

        otp_record.is_used = True
        otp_record.save(update_fields=['is_used'])

        return user


class StudentProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = User

        fields = [
            'username',
            'email',
            'role',
            'college',
            'roll_number',
            'branch',
            'cgpa',
            'backlogs',
        ]

        read_only_fields = fields