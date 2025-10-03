from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

class CustomUserManager(BaseUserManager):
	def create_user(self, email, full_name, password=None, **extra_fields):
		if not email:
			raise ValueError("The Email field must be set")
		email = self.normalize_email(email)
		user = self.model(email=email, full_name=full_name, **extra_fields)
		user.set_password(password)
		user.save(using=self._db)
		return user

	def create_superuser(self, email, full_name, password=None, **extra_fields):
		extra_fields.setdefault('is_staff', True)
		extra_fields.setdefault('is_superuser', True)

		if extra_fields.get('is_staff') is not True:
			raise ValueError('Superuser must have is_staff=True.')
		if extra_fields.get('is_superuser') is not True:
			raise ValueError('Superuser must have is_superuser=True.')

		return self.create_user(email, full_name, password, **extra_fields)


class CustomUser(AbstractBaseUser, PermissionsMixin):
	email = models.EmailField(unique=True)
	full_name = models.CharField(max_length=255)
	is_active = models.BooleanField(default=True)
	is_staff = models.BooleanField(default=False)

	objects = CustomUserManager()

	USERNAME_FIELD = 'email'
	REQUIRED_FIELDS = ['full_name']

	def __str__(self):
		return self.email


# OnboardingInfo model for digital onboarding and dynamic questionnaire
class OnboardingInfo(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='onboarding_info', null=True, blank=True)
    name = models.CharField(max_length=255)
    age = models.PositiveIntegerField()
    income = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, help_text="Annual income in USD")
    savings = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, help_text="Current savings in USD")
    investment_amount = models.DecimalField(max_digits=15, decimal_places=2, help_text="Amount willing to invest in USD", null=True)
    investment_goals = models.TextField(help_text="Primary investment goal")
    investment_experience = models.CharField(max_length=50, help_text="Investment experience level", null=True, blank=True)
    risk_tolerance = models.CharField(
        max_length=10,
        choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')],
        help_text="Risk tolerance level"
    )
    dynamic_answers = models.JSONField(default=dict, help_text="Answers to dynamic questions")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.risk_tolerance} risk)"


# Portfolio model for tracking client investments and performance
class Portfolio(models.Model):
	onboarding_info = models.OneToOneField(OnboardingInfo, on_delete=models.CASCADE, related_name='portfolio')
	total_value = models.DecimalField(max_digits=15, decimal_places=2, default=0.00)
	cash_balance = models.DecimalField(max_digits=15, decimal_places=2, default=0.00)
	investments = models.JSONField(default=dict)  # Store investment allocations
	performance_data = models.JSONField(default=dict)  # Store historical performance
	last_updated = models.DateTimeField(auto_now=True)

	def __str__(self):
		return f"Portfolio for {self.onboarding_info.name}"


# Investment recommendations model
class InvestmentRecommendation(models.Model):
	onboarding_info = models.ForeignKey(OnboardingInfo, on_delete=models.CASCADE, related_name='recommendations')
	recommendation_type = models.CharField(max_length=50)  # 'stock', 'bond', 'commodity', etc.
	asset_name = models.CharField(max_length=255)
	recommended_allocation = models.DecimalField(max_digits=5, decimal_places=2)  # Percentage
	reasoning = models.TextField()
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return f"{self.asset_name} - {self.recommended_allocation}% for {self.onboarding_info.name}"
