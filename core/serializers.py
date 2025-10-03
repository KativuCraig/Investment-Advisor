from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import CustomUser, OnboardingInfo, Portfolio, InvestmentRecommendation

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ['email', 'full_name', 'password', 'confirm_password']

    def validate_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long.")
        if not any(char.isdigit() for char in value):
            raise serializers.ValidationError("Password must include at least one number.")
        if not any(char.isupper() for char in value):
            raise serializers.ValidationError("Password must include at least one uppercase letter.")
        if not any(char in "!@#$%^&*()_+" for char in value):
            raise serializers.ValidationError("Password must include at least one special character.")
        return value

    def validate(self, data):
        # Check if the passwords match
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({"password": "Passwords do not match."})

        # Check if email already exists
        if CustomUser.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError({"email": "A user with this email already exists."})

        return data

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        return CustomUser.objects.create_user(
            email=validated_data['email'],
            full_name=validated_data['full_name'],
            password=validated_data['password']
        )

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


# Serializer for onboarding info
class OnboardingInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = OnboardingInfo
        fields = ['id', 'name', 'age', 'investment_goals', 'investment_amount', 'risk_tolerance', 'dynamic_answers', 'created_at']
        read_only_fields = ['id', 'created_at']


# Serializer for updating dynamic answers
class DynamicAnswersSerializer(serializers.Serializer):
    onboarding_id = serializers.IntegerField()
    answers = serializers.JSONField()


# Portfolio serializer
class PortfolioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Portfolio
        fields = ['id', 'total_value', 'cash_balance', 'investments', 'performance_data', 'last_updated']


# Investment recommendation serializer
class InvestmentRecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvestmentRecommendation
        fields = ['id', 'recommendation_type', 'asset_name', 'recommended_allocation', 'reasoning', 'created_at']


# Dashboard data serializer
class DashboardDataSerializer(serializers.Serializer):
    client_profile = OnboardingInfoSerializer()
    portfolio = PortfolioSerializer()
    recommendations = InvestmentRecommendationSerializer(many=True)
    performance_chart_data = serializers.JSONField()
    scenario_data = serializers.JSONField()
