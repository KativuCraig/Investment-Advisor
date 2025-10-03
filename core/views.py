from .ai_utils import generate_business_advice
from .ai_utils import generate_business_advice
from .ai_utils import generate_investment_advice
import re
from decimal import Decimal
from .ai_utils import generate_investment_advice
from rest_framework.views import APIView
# AI workflow imports
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status
import tempfile
import os
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from django.http import HttpResponse
from django.db import models
from .serializers import RegisterSerializer
from .models import CustomUser, OnboardingInfo, Portfolio, InvestmentRecommendation
from .serializers import OnboardingInfoSerializer, DynamicAnswersSerializer, PortfolioSerializer, DashboardDataSerializer
import json
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


































# Business advice endpoint
class BusinessAdviceView(APIView):
	def get(self, request):
		advice = generate_business_advice()
		if advice:
			return Response({"advice": advice}, status=status.HTTP_200_OK)
		else:
			return Response({"error": "Could not generate business advice."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# AskAdviceView: User asks for advice, only business-related allowed
class AskAdviceView(APIView):
	def post(self, request):
		question = request.data.get('question', '').strip()
		onboarding_id = request.data.get('onboarding_id', None)
		
		if not question:
			return Response({'error': 'No question provided.'}, status=status.HTTP_400_BAD_REQUEST)

		# Simple business-topic check (can be improved)
		business_keywords = [
			'business', 'company', 'startup', 'entrepreneur', 'market', 'industry', 'investment', 'profit', 'commerce', 'trade', 'sales', 'customer', 'finance', 'economy', 'product', 'service', 'strategy', 'management', 'marketing', 'growth', 'expansion', 'capital', 'revenue', 'cost', 'competition', 'supply', 'demand', 'employee', 'job', 'work', 'job market', 'SME', 'enterprise', 'Zimbabwe', 'Zim', 'Money'
		]
		pattern = re.compile(r'(' + '|'.join(re.escape(k) for k in business_keywords) + r')', re.IGNORECASE)
		if not pattern.search(question):
			return Response({'message': 'I can only offer business advice.'}, status=status.HTTP_200_OK)

		# Try to get user profile for personalized advice
		if onboarding_id:
			try:
				onboarding = OnboardingInfo.objects.get(id=onboarding_id)
				user_profile = {
					'name': onboarding.name,
					'age': onboarding.age,
					'income': float(onboarding.income) if onboarding.income else None,
					'savings': float(onboarding.savings) if onboarding.savings else None,
					'investment_amount': float(onboarding.investment_amount) if onboarding.investment_amount else None,
					'investment_experience': onboarding.investment_experience,
					'investment_goals': onboarding.investment_goals,
					'risk_tolerance': onboarding.risk_tolerance,
					'dynamic_answers': onboarding.dynamic_answers
				}
				
				# Generate personalized business advice
				from .ai_utils import generate_personalized_business_advice
				advice = generate_personalized_business_advice(question, user_profile)
				
				if advice:
					return Response({
						'advice': advice,
						'personalized': True,
						'user_profile': f"{onboarding.name} ({onboarding.risk_tolerance} risk tolerance)"
					}, status=status.HTTP_200_OK)
				else:
					return Response({'error': 'Could not generate personalized advice.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
					
			except OnboardingInfo.DoesNotExist:
				# Fall back to generic advice if profile not found
				pass

		# Generate generic business advice if no profile provided or found
		from .ai_utils import generate_custom_business_advice
		advice = generate_custom_business_advice(question)
		if advice:
			return Response({
				'advice': advice,
				'personalized': False,
				'note': 'For personalized advice, include your onboarding_id in the request.'
			}, status=status.HTTP_200_OK)
		else:
			return Response({'error': 'Could not generate business advice.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)





# Investment advice endpoint
class InvestmentAdviceView(APIView):
	def get(self, request):
		advice = generate_investment_advice()
		if advice:
			return Response({"advice": advice}, status=status.HTTP_200_OK)
		else:
			return Response({"error": "Could not generate investment advice."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




# Custom TokenObtainPairSerializer to add custom fields to the JWT token
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
	@classmethod
	def get_token(cls, user):
		token = super().get_token(user)
		token['full_name'] = user.full_name
		token['email'] = user.email
		return token

# Custom TokenObtainPairView to use the CustomTokenObtainPairSerializer
class CustomTokenObtainPairView(TokenObtainPairView):
	serializer_class = CustomTokenObtainPairSerializer

# RegisterView to handle user registration
class RegisterView(APIView):
	permission_classes = [AllowAny]

	def post(self, request):
		serializer = RegisterSerializer(data=request.data)
		if serializer.is_valid():
			user = serializer.save()
			refresh = RefreshToken.for_user(user)
			access_token = str(refresh.access_token)
			refresh_token = str(refresh)
			return Response({
				"message": "User registered successfully.",
				"access_token": access_token,
				"refresh_token": refresh_token
			}, status=status.HTTP_201_CREATED)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# UserDetailView to show user details (protected by IsAuthenticated)
class UserDetailView(APIView):
	permission_classes = [IsAuthenticated]

	def get(self, request):
		user = request.user
		data = {
			'email': user.email,
			'full_name': user.full_name
		}
		return Response(data, status=status.HTTP_200_OK)


# UserOnboardingStatusView to check if user has completed onboarding
class UserOnboardingStatusView(APIView):
	permission_classes = [IsAuthenticated]

	def get(self, request):
		user = request.user
		
		try:
			# Check if user has completed onboarding by looking for their onboarding record
			onboarding = OnboardingInfo.objects.filter(user=user).first()
			
			if not onboarding:
				return Response({
					'has_completed_onboarding': False,
					'has_completed_dynamic_questions': False,
					'onboarding_id': None,
					'message': 'No onboarding record found. Please complete the onboarding survey.',
					'user_email': user.email,
					'onboarding_url': '/onboarding/',
					'next_step': 'complete_onboarding'
				}, status=status.HTTP_200_OK)
			
			# Check if basic onboarding info is complete
			has_basic_info = bool(
				onboarding.name and 
				onboarding.age and 
				onboarding.investment_goals and 
				onboarding.risk_tolerance
			)
			
			# Check if dynamic questions have been answered
			has_dynamic_answers = bool(
				onboarding.dynamic_answers and 
				len(onboarding.dynamic_answers) > 0 and
				# Ensure there are actual answers, not just empty values
				any(value is not None and value != "" for value in onboarding.dynamic_answers.values())
			)
			
			# Full onboarding is complete only if both basic info and dynamic questions are done
			is_fully_complete = has_basic_info and has_dynamic_answers
			
			if is_fully_complete:
				return Response({
					'has_completed_onboarding': True,
					'has_completed_dynamic_questions': True,
					'onboarding_id': onboarding.id,
					'onboarding_date': onboarding.created_at.strftime('%Y-%m-%d %H:%M:%S'),
					'risk_tolerance': onboarding.risk_tolerance,
					'user_email': user.email,
					'profile_name': onboarding.name,
					'dashboard_url': f'/dashboard/{onboarding.id}/',
					'message': 'Onboarding completed successfully!',
					'next_step': 'go_to_dashboard'
				}, status=status.HTTP_200_OK)
			elif has_basic_info and not has_dynamic_answers:
				return Response({
					'has_completed_onboarding': False,
					'has_completed_dynamic_questions': False,
					'onboarding_id': onboarding.id,
					'message': 'Basic onboarding completed. Please complete the dynamic questionnaire.',
					'user_email': user.email,
					'profile_name': onboarding.name,
					'dynamic_questions_url': '/dynamic-questions/',
					'next_step': 'complete_dynamic_questions'
				}, status=status.HTTP_200_OK)
			else:
				return Response({
					'has_completed_onboarding': False,
					'has_completed_dynamic_questions': False,
					'onboarding_id': onboarding.id,
					'message': 'Onboarding incomplete. Please complete all steps.',
					'user_email': user.email,
					'onboarding_url': '/onboarding/',
					'next_step': 'complete_onboarding'
				}, status=status.HTTP_200_OK)
			
		except Exception as e:
			return Response({
				'has_completed_onboarding': False,
				'has_completed_dynamic_questions': False,
				'error': str(e),
				'user_email': user.email,
				'message': 'Error checking onboarding status'
			}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# UserOnboardingDataView: Get onboarding data for a specific user by user ID
class UserOnboardingDataView(APIView):
	permission_classes = [IsAuthenticated]

	def get(self, request, onboarding_id):
		"""Get onboarding data for a specific onboarding record by onboarding ID"""
		try:
			# Get the onboarding record by ID
			onboarding = OnboardingInfo.objects.get(id=onboarding_id)
			
			# Return the financial data and other onboarding info
			return Response({
				'user_info': {
					'user_id': onboarding.user.id if onboarding.user else None,
					'email': onboarding.user.email if onboarding.user else None,
					'full_name': onboarding.user.full_name if onboarding.user else None
				},
				'financial_data': {
					'savings': float(onboarding.savings) if onboarding.savings else None,
					'income': float(onboarding.income) if onboarding.income else None,
					'investment_amount': float(onboarding.investment_amount) if onboarding.investment_amount else None
				},
				'onboarding_data': {
					'id': onboarding.id,
					'name': onboarding.name,
					'age': onboarding.age,
					'investment_experience': onboarding.investment_experience,
					'risk_tolerance': onboarding.risk_tolerance,
					'investment_goals': onboarding.investment_goals,
					'created_at': onboarding.created_at.strftime('%Y-%m-%d %H:%M:%S'),
					'has_completed_dynamic_questions': bool(onboarding.dynamic_answers and len(onboarding.dynamic_answers) > 0)
				}
			}, status=status.HTTP_200_OK)
			
		except OnboardingInfo.DoesNotExist:
			return Response({
				'error': f'Onboarding record with ID {onboarding_id} not found'
			}, status=status.HTTP_404_NOT_FOUND)
		except Exception as e:
			return Response({
				'error': f'Error retrieving onboarding data: {str(e)}'
			}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# OnboardingView: Handles initial onboarding form submission
class OnboardingView(APIView):
	permission_classes = [IsAuthenticated]

	def post(self, request):
		user = request.user
		
		# Check if user already has an onboarding record
		existing_onboarding = OnboardingInfo.objects.filter(user=user).first()
		if existing_onboarding:
			# Check if dynamic questions have been completed
			has_completed_dynamic = bool(
				existing_onboarding.dynamic_answers and 
				len(existing_onboarding.dynamic_answers) > 0 and
				any(value is not None and value != "" for value in existing_onboarding.dynamic_answers.values())
			)
			
			# Check if basic onboarding is complete
			has_basic_info = bool(
				existing_onboarding.name and 
				existing_onboarding.age and 
				existing_onboarding.investment_goals and 
				existing_onboarding.risk_tolerance
			)
			
			is_fully_complete = has_basic_info and has_completed_dynamic
			
			return Response({
				'error': 'User has already completed onboarding',
				'onboarding_id': existing_onboarding.id,
				'has_completed_onboarding': is_fully_complete,
				'has_completed_dynamic_questions': has_completed_dynamic,
				'has_basic_info': has_basic_info,
				'message': 'You have already started the onboarding process. Use PUT/PATCH to update your information.',
				'update_url': '/api/onboarding/',
				'dashboard_url': f'/api/dashboard/{existing_onboarding.id}/' if is_fully_complete else None,
				'next_step': 'go_to_dashboard' if is_fully_complete else 'complete_dynamic_questions'
			}, status=status.HTTP_409_CONFLICT)  # Changed to 409 Conflict instead of 400
		
		# Validate and save basic onboarding info
		serializer = OnboardingInfoSerializer(data=request.data)
		if not serializer.is_valid():
			return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

		# Get risk tolerance to determine dynamic questions
		risk_tolerance = request.data.get('risk_tolerance', '').lower()
		
		# Define dynamic questions based on risk tolerance
		dynamic_questions = self.get_dynamic_questions(risk_tolerance)

		# Save onboarding info and link to user
		onboarding = serializer.save(user=user)

		return Response({
			'onboarding_id': onboarding.id,
			'message': 'Basic information saved successfully. Please answer these additional questions:',
			'dynamic_questions': dynamic_questions
		}, status=status.HTTP_201_CREATED)

	def get_dynamic_questions(self, risk_tolerance):
		"""Generate dynamic questions based on risk tolerance"""
		if risk_tolerance == 'high':
			return [
				{
					'id': 'comfortable_with_loss',
					'question': 'Are you comfortable with potential loss of capital for higher returns?',
					'type': 'boolean'
				},
				{
					'id': 'emerging_markets',
					'question': 'Would you consider investing in emerging markets or startups?',
					'type': 'boolean'
				},
				{
					'id': 'volatility_tolerance',
					'question': 'How much portfolio volatility can you tolerate? (1-10 scale)',
					'type': 'number'
				}
			]
		elif risk_tolerance == 'low':
			return [
				{
					'id': 'stable_returns',
					'question': 'Do you prefer stable, guaranteed returns over potentially higher growth?',
					'type': 'boolean'
				},
				{
					'id': 'government_bonds',
					'question': 'Are you interested in government bonds or fixed deposits?',
					'type': 'boolean'
				},
				{
					'id': 'capital_preservation',
					'question': 'Is capital preservation your top priority?',
					'type': 'boolean'
				}
			]
		else:  # medium risk
			return [
				{
					'id': 'balanced_portfolio',
					'question': 'Would you like a balanced mix of growth and stability?',
					'type': 'boolean'
				},
				{
					'id': 'moderate_risk',
					'question': 'Are you open to moderate risk for potentially higher returns?',
					'type': 'boolean'
				},
				{
					'id': 'diversification',
					'question': 'Do you want to diversify across multiple asset classes?',
					'type': 'boolean'
				}
			]

	def put(self, request):
		"""Update existing onboarding information"""
		user = request.user
		
		try:
			# Get the user's existing onboarding record
			onboarding = OnboardingInfo.objects.get(user=user)
		except OnboardingInfo.DoesNotExist:
			return Response({
				'error': 'No onboarding record found. Please complete onboarding first.'
			}, status=status.HTTP_404_NOT_FOUND)
		
		# Validate and update onboarding info
		serializer = OnboardingInfoSerializer(onboarding, data=request.data, partial=False)
		if not serializer.is_valid():
			return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

		# Get risk tolerance to determine if dynamic questions changed
		old_risk_tolerance = onboarding.risk_tolerance
		new_risk_tolerance = request.data.get('risk_tolerance', '').lower()
		
		# Save updated onboarding info
		updated_onboarding = serializer.save()

		# If risk tolerance changed, reset dynamic answers and provide new questions
		if old_risk_tolerance != new_risk_tolerance:
			updated_onboarding.dynamic_answers = {}
			updated_onboarding.save()
			
			dynamic_questions = self.get_dynamic_questions(new_risk_tolerance)
			return Response({
				'onboarding_id': updated_onboarding.id,
				'message': 'Onboarding information updated successfully. Risk tolerance changed - please answer these new questions:',
				'dynamic_questions': dynamic_questions,
				'risk_tolerance_changed': True
			}, status=status.HTTP_200_OK)
		
		return Response({
			'onboarding_id': updated_onboarding.id,
			'message': 'Onboarding information updated successfully.',
			'risk_tolerance_changed': False
		}, status=status.HTTP_200_OK)

	def patch(self, request):
		"""Partially update existing onboarding information"""
		user = request.user
		
		try:
			# Get the user's existing onboarding record
			onboarding = OnboardingInfo.objects.get(user=user)
		except OnboardingInfo.DoesNotExist:
			return Response({
				'error': 'No onboarding record found. Please complete onboarding first.'
			}, status=status.HTTP_404_NOT_FOUND)
		
		# Validate and partially update onboarding info
		serializer = OnboardingInfoSerializer(onboarding, data=request.data, partial=True)
		if not serializer.is_valid():
			return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

		# Check if risk tolerance is being updated
		old_risk_tolerance = onboarding.risk_tolerance
		new_risk_tolerance = request.data.get('risk_tolerance', old_risk_tolerance).lower()
		
		# Save updated onboarding info
		updated_onboarding = serializer.save()

		# If risk tolerance changed, reset dynamic answers and provide new questions
		if old_risk_tolerance != new_risk_tolerance:
			updated_onboarding.dynamic_answers = {}
			updated_onboarding.save()
			
			dynamic_questions = self.get_dynamic_questions(new_risk_tolerance)
			return Response({
				'onboarding_id': updated_onboarding.id,
				'message': 'Onboarding information updated successfully. Risk tolerance changed - please answer these new questions:',
				'dynamic_questions': dynamic_questions,
				'risk_tolerance_changed': True
			}, status=status.HTTP_200_OK)
		
		return Response({
			'onboarding_id': updated_onboarding.id,
			'message': 'Onboarding information updated successfully.',
			'risk_tolerance_changed': False
		}, status=status.HTTP_200_OK)

	def get(self, request):
		"""Get current onboarding information for the authenticated user"""
		user = request.user
		
		try:
			onboarding = OnboardingInfo.objects.get(user=user)
			serializer = OnboardingInfoSerializer(onboarding)
			return Response({
				'onboarding_data': serializer.data,
				'has_completed_dynamic_questions': bool(onboarding.dynamic_answers)
			}, status=status.HTTP_200_OK)
		except OnboardingInfo.DoesNotExist:
			return Response({
				'error': 'No onboarding record found.',
				'has_onboarding': False
			}, status=status.HTTP_404_NOT_FOUND)


# DynamicQuestionsView: Handles submission of dynamic questionnaire answers
class DynamicQuestionsView(APIView):
	permission_classes = [IsAuthenticated]

	def post(self, request):
		user = request.user
		serializer = DynamicAnswersSerializer(data=request.data)
		if not serializer.is_valid():
			return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

		onboarding_id = serializer.validated_data['onboarding_id']
		answers = serializer.validated_data['answers']

		try:
			# Find the onboarding record and verify it belongs to the authenticated user
			onboarding = OnboardingInfo.objects.get(id=onboarding_id, user=user)
			
			# Update dynamic answers
			onboarding.dynamic_answers = answers
			onboarding.save()

			return Response({
				'message': 'Dynamic questionnaire completed successfully!',
				'onboarding_id': onboarding.id,
				'profile_summary': self.generate_profile_summary(onboarding)
			}, status=status.HTTP_200_OK)

		except OnboardingInfo.DoesNotExist:
			return Response(
				{'error': 'Onboarding record not found or does not belong to the current user.'}, 
				status=status.HTTP_404_NOT_FOUND
			)

	def generate_profile_summary(self, onboarding):
		"""Generate a summary of the user's investment profile"""
		return {
			'name': onboarding.name,
			'age': onboarding.age,
			'income': float(onboarding.income) if onboarding.income else None,
			'savings': float(onboarding.savings) if onboarding.savings else None,
			'investment_amount': float(onboarding.investment_amount) if onboarding.investment_amount else None,
			'investment_experience': onboarding.investment_experience,
			'risk_profile': onboarding.risk_tolerance.capitalize(),
			'investment_goals': onboarding.investment_goals,
			'profile_created': onboarding.created_at.strftime('%Y-%m-%d %H:%M'),
			'questionnaire_completed': True
		}


# ClientDashboardView: Complete dashboard data for frontend
class ClientDashboardView(APIView):
	permission_classes = [AllowAny]

	def get(self, request, onboarding_id):
		try:
			onboarding = OnboardingInfo.objects.get(id=onboarding_id)
		except OnboardingInfo.DoesNotExist:
			return Response({'error': 'Client profile not found.'}, status=status.HTTP_404_NOT_FOUND)

		# Get or create portfolio
		investment_amount = onboarding.investment_amount or Decimal('100000')
		
		try:
			portfolio, created = Portfolio.objects.get_or_create(
				onboarding_info=onboarding,
				defaults={
					'total_value': investment_amount,  # Use investment amount or default
					'cash_balance': investment_amount * Decimal('0.2'),  # 20% cash balance
					'investments': {},
					'performance_data': {}
				}
			)
			
			# If portfolio exists but has old data structure, update it
			if not created and (portfolio.total_value is None or portfolio.cash_balance is None):
				portfolio.total_value = investment_amount
				portfolio.cash_balance = investment_amount * Decimal('0.2')
				portfolio.save()
				
		except Exception as e:
			# Log the error and create default portfolio
			print(f"Portfolio creation error: {e}")
			portfolio = Portfolio.objects.create(
				onboarding_info=onboarding,
				total_value=investment_amount,
				cash_balance=investment_amount * Decimal('0.2'),
				investments={},
				performance_data={}
			)

		# Generate investment recommendations if none exist
		recommendations = InvestmentRecommendation.objects.filter(onboarding_info=onboarding)
		if not recommendations.exists():
			self.generate_recommendations_for_client(onboarding)
			recommendations = InvestmentRecommendation.objects.filter(onboarding_info=onboarding)

		# Generate performance chart data
		from .ai_utils import generate_performance_data
		performance_chart_data = generate_performance_data(onboarding.risk_tolerance)

		# Update portfolio performance data
		portfolio.performance_data = {'monthly_data': performance_chart_data}
		portfolio.save()

		# Prepare scenario simulation data
		scenario_data = self.get_scenario_data(float(portfolio.total_value))

		# Prepare dashboard data
		dashboard_data = {
			'client_profile': OnboardingInfoSerializer(onboarding).data,
			'portfolio': PortfolioSerializer(portfolio).data,
			'recommendations': [
				{
					'id': rec.id,
					'recommendation_type': rec.recommendation_type,
					'asset_name': rec.asset_name,
					'recommended_allocation': float(rec.recommended_allocation),
					'reasoning': rec.reasoning,
					'created_at': rec.created_at
				} for rec in recommendations
			],
			'performance_chart_data': performance_chart_data,
			'scenario_data': scenario_data
		}

		return Response(dashboard_data, status=status.HTTP_200_OK)

	def generate_recommendations_for_client(self, onboarding):
		"""Generate investment recommendations for the client"""
		user_profile = {
			'name': onboarding.name,
			'age': onboarding.age,
			'income': float(onboarding.income) if onboarding.income else None,
			'savings': float(onboarding.savings) if onboarding.savings else None,
			'investment_amount': float(onboarding.investment_amount) if onboarding.investment_amount else None,
			'investment_experience': onboarding.investment_experience,
			'investment_goals': onboarding.investment_goals,
			'risk_tolerance': onboarding.risk_tolerance,
			'dynamic_answers': onboarding.dynamic_answers
		}

		from .ai_utils import generate_investment_recommendations
		recommendations_json = generate_investment_recommendations(user_profile)
		
		if recommendations_json:
			try:
				# Parse AI response and create recommendation objects
				recommendations_data = json.loads(recommendations_json)
				
				for rec_data in recommendations_data:
					InvestmentRecommendation.objects.create(
						onboarding_info=onboarding,
						recommendation_type=rec_data.get('type', 'stock'),
						asset_name=rec_data.get('asset_name', 'Unknown Asset'),
						recommended_allocation=rec_data.get('allocation', 0),
						reasoning=rec_data.get('reasoning', 'No reasoning provided')
					)
			except json.JSONDecodeError:
				# Fallback recommendations if AI response is not valid JSON
				self.create_fallback_recommendations(onboarding)

	def create_fallback_recommendations(self, onboarding):
		"""Create fallback recommendations based on risk tolerance"""
		if onboarding.risk_tolerance == 'high':
			recommendations = [
				{'type': 'stock', 'asset_name': 'ZSE Mining Index', 'allocation': 40, 'reasoning': 'High growth potential in mining sector'},
				{'type': 'stock', 'asset_name': 'Technology Stocks', 'allocation': 30, 'reasoning': 'Innovation and digital transformation'},
				{'type': 'commodity', 'asset_name': 'Gold ETF', 'allocation': 20, 'reasoning': 'Inflation hedge and safe haven'},
				{'type': 'bond', 'asset_name': 'Corporate Bonds', 'allocation': 10, 'reasoning': 'Portfolio stability'}
			]
		elif onboarding.risk_tolerance == 'low':
			recommendations = [
				{'type': 'bond', 'asset_name': 'Government Bonds', 'allocation': 50, 'reasoning': 'Stable, guaranteed returns'},
				{'type': 'bond', 'asset_name': 'Treasury Bills', 'allocation': 30, 'reasoning': 'Short-term liquidity and safety'},
				{'type': 'stock', 'asset_name': 'Blue Chip Stocks', 'allocation': 15, 'reasoning': 'Established companies with dividends'},
				{'type': 'cash', 'asset_name': 'Money Market', 'allocation': 5, 'reasoning': 'Emergency fund and flexibility'}
			]
		else:  # medium risk
			recommendations = [
				{'type': 'stock', 'asset_name': 'ZSE Top 10 Index', 'allocation': 35, 'reasoning': 'Diversified exposure to top companies'},
				{'type': 'bond', 'asset_name': 'Corporate Bonds', 'allocation': 25, 'reasoning': 'Steady income stream'},
				{'type': 'commodity', 'asset_name': 'Gold and Platinum', 'allocation': 20, 'reasoning': 'Inflation protection'},
				{'type': 'property', 'asset_name': 'Real Estate Investment', 'allocation': 15, 'reasoning': 'Property appreciation and rental income'},
				{'type': 'cash', 'asset_name': 'High-Yield Savings', 'allocation': 5, 'reasoning': 'Liquidity buffer'}
			]

		for rec in recommendations:
			InvestmentRecommendation.objects.create(
				onboarding_info=onboarding,
				recommendation_type=rec['type'],
				asset_name=rec['asset_name'],
				recommended_allocation=rec['allocation'],
				reasoning=rec['reasoning']
			)

	def get_scenario_data(self, current_value):
		"""Generate scenario simulation data"""
		from .ai_utils import simulate_market_scenarios
		
		scenarios = {
			'market_crash_10': simulate_market_scenarios(current_value, 'market_crash', -10),
			'market_crash_20': simulate_market_scenarios(current_value, 'market_crash', -20),
			'market_boom_15': simulate_market_scenarios(current_value, 'market_boom', 15),
			'inflation_spike_5': simulate_market_scenarios(current_value, 'inflation_spike', 5),
		}
		
		return scenarios


# ScenarioSimulationView: Interactive scenario simulation
class ScenarioSimulationView(APIView):
	permission_classes = [AllowAny]

	def post(self, request):
		onboarding_id = request.data.get('onboarding_id')
		scenario_type = request.data.get('scenario_type', 'market_crash')
		impact_percentage = request.data.get('impact_percentage', -10)

		try:
			onboarding = OnboardingInfo.objects.get(id=onboarding_id)
			portfolio = Portfolio.objects.get(onboarding_info=onboarding)
		except (OnboardingInfo.DoesNotExist, Portfolio.DoesNotExist):
			return Response({'error': 'Client or portfolio not found.'}, status=status.HTTP_404_NOT_FOUND)

		from .ai_utils import simulate_market_scenarios
		scenario_result = simulate_market_scenarios(
			float(portfolio.total_value), 
			scenario_type, 
			impact_percentage
		)

		# Add additional context
		scenario_result.update({
			'current_value': float(portfolio.total_value),
			'value_change': scenario_result['new_value'] - float(portfolio.total_value),
			'percentage_change': impact_percentage,
			'client_name': onboarding.name,
			'risk_tolerance': onboarding.risk_tolerance
		})

		return Response({
			'scenario_result': scenario_result,
			'recommendations': self.get_scenario_recommendations(scenario_type, onboarding.risk_tolerance)
		}, status=status.HTTP_200_OK)

	def get_scenario_recommendations(self, scenario_type, risk_tolerance):
		"""Get recommendations based on scenario and risk tolerance"""
		recommendations = {
			'market_crash': {
				'high': ['Consider buying the dip in quality stocks', 'Maintain long-term perspective', 'Review and rebalance portfolio'],
				'medium': ['Hold current positions', 'Consider defensive assets', 'Maintain emergency fund'],
				'low': ['Focus on capital preservation', 'Consider more bonds', 'Avoid panic selling']
			},
			'market_boom': {
				'high': ['Consider taking some profits', 'Look for new opportunities', 'Maintain diversification'],
				'medium': ['Rebalance to target allocations', 'Consider profit-taking', 'Stay disciplined'],
				'low': ['Consider increasing equity exposure slightly', 'Maintain current strategy', 'Review goals']
			},
			'inflation_spike': {
				'high': ['Increase commodity exposure', 'Consider real estate', 'Look at inflation-protected securities'],
				'medium': ['Add inflation hedges', 'Review fixed income allocation', 'Consider commodities'],
				'low': ['Focus on inflation-protected bonds', 'Maintain cash reserves', 'Consider minimal commodity exposure']
			}
		}
		
		return recommendations.get(scenario_type, {}).get(risk_tolerance, ['Consult with financial advisor'])


# GenerateReportView: Generate PDF investment report
class GenerateReportView(APIView):
	permission_classes = [AllowAny]

	def get(self, request, onboarding_id):
		try:
			onboarding = OnboardingInfo.objects.get(id=onboarding_id)
			portfolio = Portfolio.objects.get(onboarding_info=onboarding)
		except OnboardingInfo.DoesNotExist:
			return Response({'error': 'Client profile not found.'}, status=status.HTTP_404_NOT_FOUND)
		except Portfolio.DoesNotExist:
			return Response({'error': 'Portfolio not found.'}, status=status.HTTP_404_NOT_FOUND)

		# Get recommendations
		recommendations = InvestmentRecommendation.objects.filter(onboarding_info=onboarding)
		
		# Prepare data for PDF generation
		client_profile = {
			'name': onboarding.name,
			'age': onboarding.age,
			'risk_tolerance': onboarding.risk_tolerance,
			'investment_goals': onboarding.investment_goals,
			'created_at': onboarding.created_at.strftime('%Y-%m-%d')
		}
		
		portfolio_data = {
			'total_value': str(portfolio.total_value),
			'cash_balance': str(portfolio.cash_balance),
			'last_updated': portfolio.last_updated.strftime('%Y-%m-%d %H:%M:%S')
		}
		
		recommendations_data = [
			{
				'asset_name': rec.asset_name,
				'recommendation_type': rec.recommendation_type,
				'recommended_allocation': float(rec.recommended_allocation),
				'reasoning': rec.reasoning
			}
			for rec in recommendations
		]
		
		# Get performance data
		performance_data = portfolio.performance_data.get('monthly_data', []) if portfolio.performance_data else []
		
		# Generate PDF
		from .ai_utils import generate_investment_report_pdf
		pdf_data = generate_investment_report_pdf(
			client_profile, 
			portfolio_data, 
			recommendations_data, 
			performance_data
		)
		
		# Return PDF response
		response = HttpResponse(pdf_data, content_type='application/pdf')
		response['Content-Disposition'] = f'attachment; filename="investment_report_{onboarding.name.replace(" ", "_")}_{onboarding_id}.pdf"'
		return response

	def post(self, request):
		"""Generate custom report with specific parameters"""
		onboarding_id = request.data.get('onboarding_id')
		include_sections = request.data.get('include_sections', ['profile', 'portfolio', 'recommendations', 'returns', 'risk'])
		
		if not onboarding_id:
			return Response({'error': 'onboarding_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
		
		try:
			onboarding = OnboardingInfo.objects.get(id=onboarding_id)
			portfolio = Portfolio.objects.get(onboarding_info=onboarding)
		except OnboardingInfo.DoesNotExist:
			return Response({'error': 'Client profile not found.'}, status=status.HTTP_404_NOT_FOUND)
		except Portfolio.DoesNotExist:
			return Response({'error': 'Portfolio not found.'}, status=status.HTTP_404_NOT_FOUND)

		# Get recommendations
		recommendations = InvestmentRecommendation.objects.filter(onboarding_info=onboarding)
		
		# Prepare data
		client_profile = {
			'name': onboarding.name,
			'age': onboarding.age,
			'risk_tolerance': onboarding.risk_tolerance,
			'investment_goals': onboarding.investment_goals,
			'created_at': onboarding.created_at.strftime('%Y-%m-%d')
		}
		
		portfolio_data = {
			'total_value': str(portfolio.total_value),
			'cash_balance': str(portfolio.cash_balance),
			'last_updated': portfolio.last_updated.strftime('%Y-%m-%d %H:%M:%S')
		}
		
		recommendations_data = [
			{
				'asset_name': rec.asset_name,
				'recommendation_type': rec.recommendation_type,
				'recommended_allocation': float(rec.recommended_allocation),
				'reasoning': rec.reasoning
			}
			for rec in recommendations
		]
		
		performance_data = portfolio.performance_data.get('monthly_data', []) if portfolio.performance_data else []
		
		# Generate custom PDF (you could modify the PDF generation to respect include_sections)
		from .ai_utils import generate_investment_report_pdf
		pdf_data = generate_investment_report_pdf(
			client_profile, 
			portfolio_data, 
			recommendations_data, 
			performance_data
		)
		
		# Return PDF response
		response = HttpResponse(pdf_data, content_type='application/pdf')
		response['Content-Disposition'] = f'attachment; filename="custom_report_{onboarding.name.replace(" ", "_")}_{onboarding_id}.pdf"'
		return response


# ReportSummaryView: Get report summary without generating PDF
class ReportSummaryView(APIView):
	permission_classes = [AllowAny]

	def get(self, request, onboarding_id):
		try:
			onboarding = OnboardingInfo.objects.get(id=onboarding_id)
			portfolio = Portfolio.objects.get(onboarding_info=onboarding)
		except OnboardingInfo.DoesNotExist:
			return Response({'error': 'Client profile not found.'}, status=status.HTTP_404_NOT_FOUND)
		except Portfolio.DoesNotExist:
			return Response({'error': 'Portfolio not found.'}, status=status.HTTP_404_NOT_FOUND)

		recommendations = InvestmentRecommendation.objects.filter(onboarding_info=onboarding)
		performance_data = portfolio.performance_data.get('monthly_data', []) if portfolio.performance_data else []
		
		# Calculate expected returns
		expected_returns = self.calculate_expected_returns(performance_data)
		
		summary = {
			'client_info': {
				'name': onboarding.name,
				'age': onboarding.age,
				'risk_tolerance': onboarding.risk_tolerance,
				'investment_goals': onboarding.investment_goals
			},
			'portfolio_summary': {
				'total_value': float(portfolio.total_value),
				'cash_balance': float(portfolio.cash_balance),
				'invested_amount': float(portfolio.total_value) - float(portfolio.cash_balance),
				'number_of_recommendations': recommendations.count()
			},
			'expected_returns': expected_returns,
			'report_available': True,
			'last_updated': portfolio.last_updated.strftime('%Y-%m-%d %H:%M:%S')
		}
		
		return Response(summary, status=status.HTTP_200_OK)

	def calculate_expected_returns(self, performance_data):
		"""Calculate expected returns from performance data"""
		if not performance_data:
			return {
				'annualized_return': 'N/A',
				'total_return': 'N/A',
				'projections': {
					'1_year': 'N/A',
					'3_year': 'N/A',
					'5_year': 'N/A'
				}
			}
		
		latest_value = performance_data[-1]['value']
		initial_value = performance_data[0]['value']
		total_return = ((latest_value - initial_value) / initial_value) * 100
		
		monthly_returns = [data['return_pct'] for data in performance_data if data['return_pct'] != 0]
		avg_monthly_return = sum(monthly_returns) / len(monthly_returns) if monthly_returns else 0
		annualized_return = avg_monthly_return * 12
		
		return {
			'annualized_return': f"{annualized_return:.2f}%",
			'total_return': f"{total_return:.2f}%",
			'projections': {
				'1_year': f"${latest_value * (1 + annualized_return/100):,.2f}",
				'3_year': f"${latest_value * ((1 + annualized_return/100) ** 3):,.2f}",
				'5_year': f"${latest_value * ((1 + annualized_return/100) ** 5):,.2f}"
			}
		}


# MarketDataView: Live market data for frontend animations and displays
class MarketDataView(APIView):
	permission_classes = [AllowAny]

	def get(self, request):
		"""Get formatted market data for frontend display with animation support"""
		try:
			# Load market data from JSON file
			import json
			import os
			from datetime import datetime, timedelta
			import random
			
			# Get the path to the market data JSON file
			base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
			json_file_path = os.path.join(base_dir, 'core', 'dataset', 'market_data.json')
			
			with open(json_file_path, 'r') as file:
				raw_data = json.load(file)
			
			# Get query parameters for filtering
			symbol_filter = request.GET.get('symbol', None)
			limit = int(request.GET.get('limit', 10))  # Default limit for top movers
			include_historical = request.GET.get('historical', 'false').lower() == 'true'
			
			# Process the data for frontend consumption
			latest_date = raw_data[-1]['date'] if raw_data else None
			latest_stocks = raw_data[-1]['stocks'] if raw_data else []
			
			# Calculate price changes and trends
			processed_stocks = []
			for stock in latest_stocks:
				# Find previous price for change calculation
				previous_price = None
				if len(raw_data) > 1:
					prev_stocks = raw_data[-2]['stocks']
					for prev_stock in prev_stocks:
						if prev_stock['symbol'] == stock['symbol']:
							previous_price = prev_stock['price']
							break
				
				# Calculate changes
				price_change = stock['price'] - previous_price if previous_price else 0
				price_change_percent = (price_change / previous_price * 100) if previous_price else 0
				
				# Determine trend and color for animations
				trend = 'up' if price_change > 0 else 'down' if price_change < 0 else 'neutral'
				color = '#00C851' if trend == 'up' else '#FF4444' if trend == 'down' else '#6c757d'
				
				# Add company name if it exists in first entry
				company_name = stock.get('company_name', '')
				if not company_name:
					# Find company name from first complete entry
					for entry in raw_data:
						for s in entry['stocks']:
							if s['symbol'] == stock['symbol'] and 'company_name' in s:
								company_name = s['company_name']
								break
						if company_name:
							break
				
				processed_stock = {
					'symbol': stock['symbol'],
					'company_name': company_name,
					'current_price': round(stock['price'], 2),
					'previous_price': round(previous_price, 2) if previous_price else None,
					'price_change': round(price_change, 2),
					'price_change_percent': round(price_change_percent, 2),
					'volume': stock['volume'],
					'market_cap': round(stock['price'] * stock['volume'] / 1000, 2),  # Simplified market cap
					'trend': trend,
					'color': color,
					'is_active': stock['volume'] > 0,
					'formatted_price': f"${stock['price']:,.2f}",
					'formatted_volume': f"{stock['volume']:,}",
					'formatted_change': f"{'+' if price_change > 0 else ''}{price_change:.2f}",
					'formatted_change_percent': f"{'+' if price_change_percent > 0 else ''}{price_change_percent:.2f}%"
				}
				
				processed_stocks.append(processed_stock)
			
			# Filter by symbol if requested
			if symbol_filter:
				processed_stocks = [s for s in processed_stocks if s['symbol'].upper() == symbol_filter.upper()]
			
			# Sort by various criteria for different views
			top_gainers = sorted([s for s in processed_stocks if s['price_change'] > 0], 
								key=lambda x: x['price_change_percent'], reverse=True)[:limit]
			top_losers = sorted([s for s in processed_stocks if s['price_change'] < 0], 
							   key=lambda x: x['price_change_percent'])[:limit]
			most_active = sorted(processed_stocks, key=lambda x: x['volume'], reverse=True)[:limit]
			largest_by_cap = sorted(processed_stocks, key=lambda x: x['market_cap'], reverse=True)[:limit]
			
			# Market summary statistics
			total_stocks = len(processed_stocks)
			advancing = len([s for s in processed_stocks if s['price_change'] > 0])
			declining = len([s for s in processed_stocks if s['price_change'] < 0])
			unchanged = total_stocks - advancing - declining
			
			# Calculate market index (simplified)
			market_index = sum(s['current_price'] * s['volume'] for s in processed_stocks) / sum(s['volume'] for s in processed_stocks if s['volume'] > 0)
			
			response_data = {
				'market_summary': {
					'last_updated': latest_date,
					'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
					'total_stocks': total_stocks,
					'advancing': advancing,
					'declining': declining,
					'unchanged': unchanged,
					'market_index': round(market_index, 2),
					'market_status': 'open',  # You can make this dynamic
					'next_update': (datetime.now() + timedelta(minutes=5)).strftime('%H:%M:%S')
				},
				'all_stocks': processed_stocks,
				'top_gainers': top_gainers,
				'top_losers': top_losers,
				'most_active': most_active,
				'largest_by_cap': largest_by_cap,
				'animation_config': {
					'update_interval': 5000,  # milliseconds
					'price_flash_duration': 1000,
					'trend_colors': {
						'up': '#00C851',
						'down': '#FF4444', 
						'neutral': '#6c757d'
					},
					'volume_threshold_high': 100000,
					'volume_threshold_medium': 50000
				}
			}
			
			# Include historical data if requested
			if include_historical:
				historical_data = []
				for entry in raw_data:
					historical_data.append({
						'date': entry['date'],
						'stocks_count': len(entry['stocks']),
						'average_price': sum(s['price'] for s in entry['stocks']) / len(entry['stocks']),
						'total_volume': sum(s['volume'] for s in entry['stocks'])
					})
				response_data['historical_summary'] = historical_data
			
			return Response(response_data, status=status.HTTP_200_OK)
			
		except FileNotFoundError:
			return Response({
				'error': 'Market data file not found',
				'message': 'The market data JSON file could not be located.'
			}, status=status.HTTP_404_NOT_FOUND)
		except json.JSONDecodeError:
			return Response({
				'error': 'Invalid market data format',
				'message': 'The market data file contains invalid JSON.'
			}, status=status.HTTP_400_BAD_REQUEST)
		except Exception as e:
			return Response({
				'error': 'Error processing market data',
				'message': str(e)
			}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
